from datetime import datetime
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Job, PersonalProfile, SearchRun
from app.schemas.dto import JobCreate, SearchRequest
from app.services.job_sources.aggregators import (
    DEFAULT_CAREER_PAGES,
    HimalayasSource,
    IndeedIndiaSource,
    JobicySource,
    LinkedInSource,
    NaukriSource,
)
from app.services.job_sources.ats import AshbySource, CompanyCareerPageSource, GreenhouseSource, LeverSource, SmartRecruitersSource
from app.services.job_sources.base import JobSource
from app.services.job_sources.public_feeds import ArbeitnowSource, RemoteOKSource, RemotiveSource
from app.services.scoring import MatchScorer

logger = logging.getLogger(__name__)


def default_job_sources() -> list[JobSource]:
    return [
        GreenhouseSource(),
        LeverSource(),
        AshbySource(),
        SmartRecruitersSource(),
        CompanyCareerPageSource(career_urls=list(DEFAULT_CAREER_PAGES)),
        LinkedInSource(),
        JobicySource(),
        HimalayasSource(),
        RemotiveSource(),
        ArbeitnowSource(),
        RemoteOKSource(),
        IndeedIndiaSource(),
        NaukriSource(),
    ]


class JobSearchService:
    def __init__(self, db: Session, sources: list[JobSource] | None = None) -> None:
        self.db = db
        self.scorer = MatchScorer()
        self.sources = sources or default_job_sources()

    async def run(self, request: SearchRequest) -> dict[str, int]:
        request = self.with_profile_defaults(request)
        run = SearchRun(query=request.model_dump())
        self.db.add(run)
        self.db.commit()

        found = 0
        shortlisted = 0
        for source in self.sources:
            try:
                candidates = await source.search(request)
            except Exception as exc:
                logger.warning("Job source %s failed: %s", getattr(source, "name", source.__class__.__name__), exc)
                continue
            for candidate in candidates:
                found += 1
                job, created = self.upsert_job(candidate)
                if created and job.is_shortlisted:
                    shortlisted += 1

        run.jobs_found = found
        run.jobs_shortlisted = shortlisted
        run.finished_at = datetime.utcnow()
        self.db.commit()
        return {"found": found, "shortlisted": shortlisted}

    def upsert_job(self, candidate: JobCreate) -> tuple[Job, bool]:
        existing = self.db.scalar(
            select(Job).where(Job.source == candidate.source, Job.external_id == candidate.external_id)
        )
        if not existing and candidate.duplicate_key:
            existing = self.db.scalar(select(Job).where(Job.duplicate_key == candidate.duplicate_key))
        if existing:
            self.update_existing_job(existing, candidate)
            return existing, False

        score = self.scorer.score(candidate)
        job = Job(
            source=candidate.source,
            external_id=candidate.external_id,
            company=candidate.company,
            role=candidate.role,
            location=candidate.location,
            salary_min_lpa=candidate.salary_min_lpa,
            salary_max_lpa=candidate.salary_max_lpa,
            url=str(candidate.url),
            official_apply_url=candidate.official_apply_url or str(candidate.url),
            official_career_page=candidate.official_career_page,
            source_priority=candidate.source_priority,
            ats_platform=candidate.ats_platform,
            work_mode=candidate.work_mode,
            visa_support=candidate.visa_support,
            relocation_support=candidate.relocation_support,
            international_hiring=candidate.international_hiring,
            remote_from_india=candidate.remote_from_india,
            eligibility_status=candidate.eligibility_status,
            application_deadline=candidate.application_deadline,
            expected_salary_lpa=candidate.expected_salary_lpa or self.estimate_salary_lpa(candidate, score.exceptional_company),
            interview_probability=candidate.interview_probability or self.estimate_interview_probability(score.score),
            duplicate_key=candidate.duplicate_key,
            description=candidate.description,
            match_score=score.score,
            technical_match=score.dimensions["technical_match"],
            salary_match=score.dimensions["salary_match"],
            location_match=score.dimensions["location_match"],
            career_growth=score.dimensions["career_growth"],
            technology_match=score.dimensions["technology_match"],
            company_reputation=score.dimensions["company_reputation"],
            work_life_balance=score.dimensions["work_life_balance"],
            remote_score=score.dimensions["remote_score"],
            learning_opportunity=score.dimensions["learning_opportunity"],
            score_breakdown=score.breakdown,
            is_exceptional_company=score.exceptional_company,
            is_shortlisted=score.shortlisted,
        )
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job, True

    def with_profile_defaults(self, request: SearchRequest) -> SearchRequest:
        profile = self.db.scalar(select(PersonalProfile).limit(1))
        if not profile:
            return request
        self.scorer = MatchScorer(profile)
        prefs = profile.parsed_profile or {}
        keywords = request.keywords or (prefs.get("search_keywords") or list(profile.target_roles or []) or list(profile.skills or [])[:5])
        from app.services.location_filters import build_search_locations

        locations = request.locations or build_search_locations(
            request.home_country or prefs.get("home_country"),
            request.preferred_countries or prefs.get("preferred_countries") or [],
            request.preferred_cities or prefs.get("preferred_cities") or profile.preferred_locations or [],
            request.work_modes or profile.preferred_work_mode or [],
        )
        salary = request.min_salary_lpa or int(profile.expected_ctc_lpa or 0)
        return request.model_copy(update={
            "keywords": keywords,
            "locations": locations,
            "min_salary_lpa": salary,
            "home_country": request.home_country or prefs.get("home_country"),
            "preferred_countries": request.preferred_countries or prefs.get("preferred_countries") or [],
            "preferred_cities": request.preferred_cities or prefs.get("preferred_cities") or profile.preferred_locations or [],
            "work_modes": request.work_modes or profile.preferred_work_mode or [],
            "remote_only": request.remote_only or bool(prefs.get("remote_only", False)),
            "include_global_remote": request.include_global_remote if request.preferred_countries else bool(prefs.get("include_global_remote", True)),
        })

    def update_existing_job(self, job: Job, candidate: JobCreate) -> None:
        score = self.scorer.score(candidate)
        better_source = candidate.source_priority < (job.source_priority or 3)
        if better_source:
            job.source = candidate.source
            job.external_id = candidate.external_id
            job.url = str(candidate.url)
            job.official_apply_url = candidate.official_apply_url or str(candidate.url)
            job.official_career_page = candidate.official_career_page
            job.source_priority = candidate.source_priority
            job.ats_platform = candidate.ats_platform
        job.description = candidate.description or job.description
        job.location = candidate.location or job.location
        job.work_mode = candidate.work_mode or job.work_mode
        job.visa_support = candidate.visa_support
        job.relocation_support = candidate.relocation_support
        job.international_hiring = candidate.international_hiring
        job.remote_from_india = candidate.remote_from_india
        job.eligibility_status = candidate.eligibility_status
        job.expected_salary_lpa = candidate.expected_salary_lpa or self.estimate_salary_lpa(candidate, score.exceptional_company)
        job.interview_probability = candidate.interview_probability or self.estimate_interview_probability(score.score)
        job.match_score = score.score
        job.technical_match = score.dimensions["technical_match"]
        job.salary_match = score.dimensions["salary_match"]
        job.location_match = score.dimensions["location_match"]
        job.career_growth = score.dimensions["career_growth"]
        job.technology_match = score.dimensions["technology_match"]
        job.company_reputation = score.dimensions["company_reputation"]
        job.work_life_balance = score.dimensions["work_life_balance"]
        job.remote_score = score.dimensions["remote_score"]
        job.learning_opportunity = score.dimensions["learning_opportunity"]
        job.score_breakdown = score.breakdown
        job.is_exceptional_company = score.exceptional_company
        job.is_shortlisted = score.shortlisted
        job.updated_at = datetime.utcnow()
        self.db.commit()

    def estimate_salary_lpa(self, candidate: JobCreate, exceptional_company: bool) -> float:
        if candidate.salary_min_lpa:
            return candidate.salary_min_lpa
        haystack = f"{candidate.company} {candidate.role} {candidate.location or ''} {candidate.description}".lower()
        if exceptional_company:
            return 45.0
        if "principal" in haystack or "staff" in haystack:
            return 45.0
        if "senior" in haystack or "sre" in haystack or "platform" in haystack:
            return 40.0
        return 35.0

    def estimate_interview_probability(self, score: int) -> int:
        return max(35, min(92, score - 2))
