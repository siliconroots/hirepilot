import re
from dataclasses import dataclass

from app.models.entities import PersonalProfile
from app.schemas.dto import JobCreate
from app.services.profile import PROFILE


@dataclass(frozen=True)
class ScoreResult:
    score: int
    breakdown: dict[str, int | float | list[str] | bool]
    shortlisted: bool
    exceptional_company: bool
    dimensions: dict[str, int]


class MatchScorer:
    SHORTLIST_THRESHOLD = 75

    def __init__(self, profile: PersonalProfile | None = None) -> None:
        self.profile = profile

    def score(self, job: JobCreate) -> ScoreResult:
        haystack = self._normalize(" ".join([job.company, job.role, job.location or "", job.description]))
        role_haystack = self._normalize(job.role)
        matched_terms: list[str] = []

        for term in self._scoring_terms().keys():
            if self._contains_term(haystack, term):
                matched_terms.append(term)

        role_match = self._role_matches_target(job.role)
        title_score = 18 if role_match else 0
        exceptional = any(company.lower() in job.company.lower() for company in self._priority_companies())
        company_bonus = 8 if exceptional else 0
        salary_score = self._salary_score(job.salary_min_lpa, exceptional)
        penalty = self._negative_penalty(role_haystack)
        market_allowed = self._market_allowed(job.location or "", haystack)

        dimensions = self._dimensions(job, haystack, matched_terms, exceptional, penalty)
        base_score = round(sum(dimensions.values()) / len(dimensions))
        score = max(0, base_score + min(title_score, 12) - penalty // 2)
        shortlisted = (
            score >= self.SHORTLIST_THRESHOLD
            and self._salary_allowed(job.salary_min_lpa, exceptional)
            and market_allowed
            and (role_match or score >= 80)
        )
        return ScoreResult(
            score=score,
            shortlisted=shortlisted,
            exceptional_company=exceptional,
            dimensions=dimensions,
            breakdown={
                "matched_terms": matched_terms,
                "title_score": title_score,
                "role_match": role_match,
                "company_bonus": company_bonus,
                "salary_score": salary_score,
                "penalty": penalty,
                "salary_allowed": self._salary_allowed(job.salary_min_lpa, exceptional),
                "market_allowed": market_allowed,
            },
        )

    def _dimensions(
        self,
        job: JobCreate,
        haystack: str,
        matched_terms: list[str],
        exceptional: bool,
        penalty: int,
    ) -> dict[str, int]:
        technical = min(100, 45 + len(matched_terms) * 5)
        salary = max(35, min(100, 70 + self._salary_score(job.salary_min_lpa, exceptional) * 3))
        location = self._location_match(job.location or "", haystack)
        career_growth = 92 if exceptional else min(90, 62 + (12 if "senior" in haystack else 0) + (12 if "platform" in haystack else 0))
        technology = min(100, 45 + len(matched_terms) * 6)
        reputation = 95 if exceptional else 68
        work_life = 76 if any(term in haystack for term in ("remote", "hybrid", "distributed")) else 64
        remote = self._remote_match(job.location or "", haystack)
        learning = min(96, 65 + sum(5 for term in ("architecture", "platform", "scale", "automation", "observability") if term in haystack))
        return {
            "technical_match": max(0, technical - penalty // 3),
            "salary_match": salary,
            "location_match": location,
            "career_growth": career_growth,
            "technology_match": technology,
            "company_reputation": reputation,
            "work_life_balance": work_life,
            "remote_score": remote,
            "learning_opportunity": learning,
        }

    def _location_match(self, location: str, haystack: str) -> int:
        lower = location.lower()
        if self._india_match(lower):
            return 96 if "remote" in lower else 90
        if self._visa_or_relocation_match(haystack):
            return 86
        if self._global_remote_match(haystack):
            return 84
        if "hybrid" in lower:
            return 72
        if "remote" in lower:
            return 68
        return 62

    def _remote_match(self, location: str, haystack: str) -> int:
        lower = location.lower()
        if self._india_match(lower) and "remote" in lower:
            return 96
        if self._global_remote_match(haystack):
            return 92
        if self._visa_or_relocation_match(haystack):
            return 84
        if "remote" in haystack:
            return 70
        if "hybrid" in haystack:
            return 76
        return 60

    def _salary_score(self, salary_min_lpa: float | None, exceptional: bool) -> int:
        target = int((self.profile.expected_ctc_lpa if self.profile else None) or PROFILE.salary_target_lpa)
        ideal = int((self.profile.target_ctc_lpa if self.profile else None) or PROFILE.salary_ideal_lpa)
        stretch = max(ideal + 10, PROFILE.salary_stretch_lpa)
        if salary_min_lpa is None:
            return 4 if exceptional else 0
        if salary_min_lpa >= stretch:
            return 12
        if salary_min_lpa >= ideal:
            return 9
        if salary_min_lpa >= target:
            return 6
        return 2 if exceptional else -15

    def _salary_allowed(self, salary_min_lpa: float | None, exceptional: bool) -> bool:
        target = int((self.profile.expected_ctc_lpa if self.profile else None) or PROFILE.salary_target_lpa)
        return exceptional or salary_min_lpa is None or salary_min_lpa >= target

    def _negative_penalty(self, role_haystack: str) -> int:
        junior_terms = ("intern", "junior", "fresher", "0-2 years", "1-3 years")
        non_target_terms = (
            "technical support engineer",
            "sales engineer",
            "solutions architect",
            "product manager",
            "marketing manager",
            "customer success",
        )
        penalty = 0
        if any(self._contains_word(role_haystack, term) for term in junior_terms):
            penalty += 25
        if any(term in role_haystack for term in non_target_terms):
            penalty += 30
        return penalty

    def _role_matches_target(self, role: str) -> bool:
        role_normalized = self._normalize(role)
        for title in self._target_titles():
            normalized_title = self._normalize(title)
            if normalized_title and normalized_title in role_normalized:
                return True
        return False

    def _market_allowed(self, location: str, haystack: str) -> bool:
        return self._india_match(location.lower()) or "remote from india" in haystack or self._global_remote_match(haystack) or self._visa_or_relocation_match(haystack)

    def _india_match(self, value: str) -> bool:
        return any(city in value for city in (
            "india",
            "bangalore",
            "bengaluru",
            "gurgaon",
            "gurugram",
            "noida",
            "hyderabad",
            "pune",
            "mumbai",
            "delhi",
            "ncr",
            "chennai",
        ))

    def _global_remote_match(self, haystack: str) -> bool:
        global_terms = (
            "worldwide",
            "anywhere",
            "global remote",
            "remote - global",
            "remote global",
            "work from anywhere",
            "fully remote",
        )
        blocked_regions = (
            "usa only",
            "us only",
            "u.s. only",
            "canada only",
            "americas only",
            "europe only",
            "latam only",
            "eu only",
        )
        return any(term in haystack for term in global_terms) and not any(term in haystack for term in blocked_regions)

    def _visa_or_relocation_match(self, haystack: str) -> bool:
        visa_terms = (
            "visa sponsorship",
            "sponsor visa",
            "sponsorship available",
            "work visa",
            "relocation support",
            "relocation assistance",
            "relocation package",
            "will relocate",
            "immigration support",
        )
        return any(term in haystack for term in visa_terms)

    def _normalize(self, value: str) -> str:
        return re.sub(r"\s+", " ", value.lower()).strip()

    def _contains_term(self, haystack: str, term: str) -> bool:
        normalized = self._normalize(term)
        if re.search(r"[^\w\s]", term):
            return normalized in haystack
        return self._contains_word(haystack, normalized)

    def _contains_word(self, haystack: str, term: str) -> bool:
        return re.search(rf"\b{re.escape(term)}\b", haystack, flags=re.I) is not None

    def _target_titles(self) -> tuple[str, ...]:
        if self.profile and self.profile.target_roles:
            return tuple(self.profile.target_roles)
        return PROFILE.target_titles

    def _priority_companies(self) -> tuple[str, ...]:
        if self.profile and self.profile.preferred_companies:
            return tuple(self.profile.preferred_companies)
        return PROFILE.priority_companies

    def _scoring_terms(self) -> dict[str, int]:
        if not self.profile:
            return PROFILE.scoring_terms
        terms: dict[str, int] = {}
        for term in list(self.profile.skills or []) + list(self.profile.preferred_skills or []) + list(self.profile.target_roles or []):
            normalized = self._normalize(term)
            if normalized:
                terms[normalized] = 9
        return terms or PROFILE.scoring_terms
