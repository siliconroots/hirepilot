import html
import re

import httpx
from bs4 import BeautifulSoup

from app.schemas.dto import JobCreate, SearchRequest
from app.services.job_sources.base import JobSource, build_external_id
from app.services.job_sources.eligibility import build_eligibility, career_page_from_url, duplicate_key, source_priority


class RemotiveSource(JobSource):
    name = "remotive"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            for keyword in request.keywords:
                response = await client.get("https://remotive.com/api/remote-jobs", params={"search": keyword})
                response.raise_for_status()
                for item in response.json().get("jobs", [])[:50]:
                    role = item.get("title") or keyword
                    company = item.get("company_name") or "Unknown"
                    url = item.get("url")
                    if not url:
                        continue
                    description = clean_html(item.get("description") or "")
                    location = item.get("candidate_required_location") or "Remote"
                    eligibility = build_eligibility(location, description)
                    if not is_relevant(role, description, request) or not eligibility.eligible:
                        continue
                    jobs.append(JobCreate(
                        source=self.name,
                        external_id=str(item.get("id") or build_external_id(self.name, company, role, url)),
                        company=company,
                        role=role,
                        location=location,
                        salary_min_lpa=None,
                        salary_max_lpa=None,
                        url=url,
                        description=description,
                        official_apply_url=url,
                        official_career_page=career_page_from_url(url),
                        source_priority=source_priority(self.name),
                        work_mode=eligibility.work_mode,
                        visa_support=eligibility.visa_support,
                        relocation_support=eligibility.relocation_support,
                        international_hiring=eligibility.international_hiring,
                        remote_from_india=eligibility.remote_from_india,
                        eligibility_status=eligibility.eligibility_status,
                        duplicate_key=duplicate_key(company, role, location),
                    ))
        return jobs


class ArbeitnowSource(JobSource):
    name = "arbeitnow"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            response = await client.get("https://www.arbeitnow.com/api/job-board-api")
            response.raise_for_status()
            for item in response.json().get("data", [])[:150]:
                role = item.get("title") or "Unknown role"
                company = item.get("company_name") or "Unknown"
                url = item.get("url")
                if not url:
                    continue
                description = clean_html(item.get("description") or "")
                location = item.get("location") or ("Remote" if item.get("remote") else "Not listed")
                eligibility = build_eligibility(location, description)
                if not is_relevant(role, description, request) or not eligibility.eligible:
                    continue
                jobs.append(JobCreate(
                    source=self.name,
                    external_id=str(item.get("slug") or build_external_id(self.name, company, role, url)),
                    company=company,
                    role=role,
                    location=location,
                    salary_min_lpa=None,
                    salary_max_lpa=None,
                    url=url,
                    description=description,
                    official_apply_url=url,
                    official_career_page=career_page_from_url(url),
                    source_priority=source_priority(self.name),
                    work_mode=eligibility.work_mode,
                    visa_support=eligibility.visa_support,
                    relocation_support=eligibility.relocation_support,
                    international_hiring=eligibility.international_hiring,
                    remote_from_india=eligibility.remote_from_india,
                    eligibility_status=eligibility.eligibility_status,
                    duplicate_key=duplicate_key(company, role, location),
                ))
        return jobs


class RemoteOKSource(JobSource):
    name = "remoteok"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True, headers={"User-Agent": "SiliconRootsHirePilot/1.0"}) as client:
            response = await client.get("https://remoteok.com/api")
            response.raise_for_status()
            payload = response.json()
            items = payload[1:] if isinstance(payload, list) else []
            for item in items[:200]:
                role = item.get("position") or item.get("slug") or "Unknown role"
                company = item.get("company") or "Unknown"
                url = item.get("url")
                if not url:
                    continue
                description = clean_html(" ".join([
                    item.get("description") or "",
                    " ".join(item.get("tags") or []),
                ]))
                location = item.get("location") or "Remote"
                eligibility = build_eligibility(location, description)
                if not is_relevant(role, description, request) or not eligibility.eligible:
                    continue
                jobs.append(JobCreate(
                    source=self.name,
                    external_id=str(item.get("id") or build_external_id(self.name, company, role, url)),
                    company=company,
                    role=role,
                    location=location,
                    salary_min_lpa=None,
                    salary_max_lpa=None,
                    url=url,
                    description=description,
                    official_apply_url=url,
                    official_career_page=career_page_from_url(url),
                    source_priority=source_priority(self.name),
                    work_mode=eligibility.work_mode,
                    visa_support=eligibility.visa_support,
                    relocation_support=eligibility.relocation_support,
                    international_hiring=eligibility.international_hiring,
                    remote_from_india=eligibility.remote_from_india,
                    eligibility_status=eligibility.eligibility_status,
                    duplicate_key=duplicate_key(company, role, location),
                ))
        return jobs


def clean_html(value: str) -> str:
    text = BeautifulSoup(html.unescape(value), "html.parser").get_text(" ", strip=True)
    return re.sub(r"\s+", " ", text)[:12000]


def is_relevant(role: str, description: str, request: SearchRequest) -> bool:
    title = role.lower()
    haystack = f"{role} {description}".lower()
    excluded_title_terms = (
        "accountant",
        "recruiter",
        "talent acquisition",
        "customer success",
        "partner solutions architect",
        "product marketing",
        "business development",
        "hr generalist",
        "sales engineer",
        "support engineer",
        "support engineering",
        "technical support",
        "premier support",
        "technical escalations",
        "escalations engineering",
        "solutions architect",
        "solutions architecture",
    )
    if any(term in title for term in excluded_title_terms):
        return False
    requested_terms = [term.lower() for term in request.keywords if term.strip()]
    if requested_terms and any(term in haystack for term in requested_terms):
        return True
    if requested_terms:
        return False
    broad_professional_terms = (
        "developer",
        "designer",
        "product manager",
        "program manager",
        "data scientist",
        "analyst",
        "researcher",
        "writer",
        "architect",
        "consultant",
        "qa",
        "security",
        "machine learning",
    )
    return any(term in title for term in broad_professional_terms)


def is_market_allowed(location: str | None, description: str) -> bool:
    haystack = f"{location or ''} {description}".lower()
    india_terms = (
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
    )
    global_remote_terms = (
        "worldwide",
        "anywhere",
        "global remote",
        "remote - global",
        "remote global",
        "work from anywhere",
        "fully remote",
    )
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

    if any(term in haystack for term in india_terms):
        return True
    if any(term in haystack for term in visa_terms):
        return True
    if any(term in haystack for term in global_remote_terms) and not any(term in haystack for term in blocked_regions):
        return True
    return False
