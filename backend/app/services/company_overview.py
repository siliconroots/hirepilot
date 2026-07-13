from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import quote

import httpx

from app.models.entities import Job


@dataclass(frozen=True)
class ReviewLink:
    source: str
    label: str
    url: str
    category: str


@dataclass(frozen=True)
class CompanyOverviewData:
    company: str
    summary: str | None
    employee_experience: str | None
    salary_insights: str | None
    work_life_notes: str | None
    glassdoor_rating: float | None
    review_links: list[ReviewLink]
    job_salary_note: str | None
    data_sources: list[str]


class CompanyOverviewService:
    def build(self, company: str, job: Job | None = None) -> CompanyOverviewData:
        clean_company = self._clean_company_name(company)
        wiki_summary, wiki_source = self._fetch_wikipedia_summary(clean_company)
        links = self._review_links(clean_company)
        job_salary = self._job_salary_note(job)
        salary_insights = self._salary_insights(clean_company, job, job_salary, links)
        employee_experience = self._employee_experience(clean_company, wiki_summary, job)
        work_life = self._work_life_notes(job)

        sources: list[str] = []
        if wiki_source:
            sources.append(wiki_source)
        sources.extend(link.label for link in links[:3])

        return CompanyOverviewData(
            company=clean_company,
            summary=wiki_summary,
            employee_experience=employee_experience,
            salary_insights=salary_insights,
            work_life_notes=work_life,
            glassdoor_rating=None,
            review_links=links,
            job_salary_note=job_salary,
            data_sources=sources,
        )

    def _clean_company_name(self, company: str) -> str:
        return re.sub(r"\s+", " ", company.replace("Careers", "").replace("Jobs", "").strip())

    def _company_slug(self, company: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-")

    def _fetch_wikipedia_summary(self, company: str) -> tuple[str | None, str | None]:
        candidates = [
            company,
            company.replace(" Inc.", "").replace(" Inc", ""),
            company.split(",")[0].strip(),
        ]
        seen: set[str] = set()
        with httpx.Client(timeout=8, follow_redirects=True) as client:
            for candidate in candidates:
                title = candidate.replace(" ", "_")
                if title.lower() in seen:
                    continue
                seen.add(title.lower())
                try:
                    response = client.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title)}")
                    if response.status_code != 200:
                        continue
                    payload = response.json()
                    extract = (payload.get("extract") or "").strip()
                    if extract and "may refer to:" not in extract.lower():
                        return extract, "Wikipedia"
                except httpx.HTTPError:
                    continue
        return None, None

    def _review_links(self, company: str) -> list[ReviewLink]:
        encoded = quote(company)
        slug = self._company_slug(company)
        return [
            ReviewLink("glassdoor", "Glassdoor — reviews & ratings", f"https://www.glassdoor.com/Search/results.htm?keyword={encoded}", "reviews"),
            ReviewLink("ambitionbox", "AmbitionBox — India salaries & reviews", f"https://www.ambitionbox.com/search?q={encoded}", "reviews"),
            ReviewLink("levels", "Levels.fyi — compensation bands", f"https://www.levels.fyi/companies/{slug}/salaries", "salary"),
            ReviewLink("blind", "Blind — employee discussions", f"https://www.teamblind.com/search/{encoded}", "culture"),
            ReviewLink("linkedin", "LinkedIn — company page", f"https://www.linkedin.com/search/results/companies/?keywords={encoded}", "culture"),
            ReviewLink("indeed", "Indeed — company reviews", f"https://www.indeed.com/cmp/{slug}/reviews", "reviews"),
        ]

    def _job_salary_note(self, job: Job | None) -> str | None:
        if not job:
            return None
        if job.salary_min_lpa and job.salary_max_lpa:
            return f"{int(job.salary_min_lpa)}–{int(job.salary_max_lpa)} LPA (from job listing)"
        if job.salary_min_lpa:
            return f"{int(job.salary_min_lpa)}+ LPA (from job listing)"
        if job.expected_salary_lpa:
            return f"~{int(job.expected_salary_lpa)} LPA estimated by HirePilot"
        return None

    def _salary_insights(self, company: str, job: Job | None, job_salary: str | None, links: list[ReviewLink]) -> str | None:
        parts: list[str] = []
        if job_salary:
            parts.append(job_salary)
        if job and job.salary_match:
            parts.append(f"Salary fit score for your profile: {job.salary_match}%")
        parts.append(f"Compare {company} pay bands on Levels.fyi and AmbitionBox before negotiating.")
        return " ".join(parts)

    def _employee_experience(self, company: str, wiki_summary: str | None, job: Job | None) -> str | None:
        parts: list[str] = []
        if wiki_summary:
            parts.append(wiki_summary)
        else:
            parts.append(f"{company} — open Glassdoor or AmbitionBox for employee review scores and interview experience.")
        if job and job.company_reputation:
            parts.append(f"HirePilot company reputation signal: {job.company_reputation}/100 based on employer tier and role quality.")
        parts.append("Employee sentiment varies by team — read recent reviews on the linked sites before deciding.")
        return " ".join(parts)

    def _work_life_notes(self, job: Job | None) -> str | None:
        if not job:
            return "Check Glassdoor work-life balance scores and Blind threads for team-specific culture signals."
        notes: list[str] = []
        if job.work_life_balance:
            notes.append(f"Work-life balance signal from listing analysis: {job.work_life_balance}/100")
        if job.work_mode:
            notes.append(f"Work mode for this role: {job.work_mode}")
        if job.remote_score >= 85:
            notes.append("Strong remote/hybrid flexibility signal for this listing.")
        notes.append("Verify culture on Glassdoor, AmbitionBox, and Blind — not filtered, shown for your research.")
        return " ".join(notes)
