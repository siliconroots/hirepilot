import httpx
from bs4 import BeautifulSoup

from app.schemas.dto import JobCreate, SearchRequest
from app.services.job_sources.base import JobSource, build_external_id
from app.services.job_sources.eligibility import build_eligibility, career_page_from_url, duplicate_key, source_priority
from app.services.job_sources.public_feeds import clean_html, is_relevant


class GreenhouseSource(JobSource):
    name = "greenhouse"
    boards = {
        "datadog": "Datadog",
        "stripe": "Stripe",
        "postman": "Postman",
        "rubrik": "Rubrik",
        "cloudflare": "Cloudflare",
        "phonepe": "PhonePe",
        "figma": "Figma",
        "airbnb": "Airbnb",
        "discord": "Discord",
        "databricks": "Databricks",
        "mongodb": "MongoDB",
        "zapier": "Zapier",
    }

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            for board, company in self.boards.items():
                response = await client.get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs", params={"content": "true"})
                if response.status_code != 200:
                    continue
                for item in response.json().get("jobs", []):
                    role = item.get("title") or "Unknown role"
                    location = (item.get("location") or {}).get("name") or "Not listed"
                    url = item.get("absolute_url")
                    if not url:
                        continue
                    description = clean_html(item.get("content") or "")
                    eligibility = build_eligibility(location, description)
                    if not is_relevant(role, description, request) or not eligibility.eligible:
                        continue
                    jobs.append(JobCreate(
                        source=self.name,
                        external_id=str(item.get("id") or build_external_id(self.name, company, role, url)),
                        company=company,
                        role=role,
                        location=location,
                        url=url,
                        description=description,
                        official_apply_url=url,
                        official_career_page=career_page_from_url(url),
                        source_priority=source_priority(self.name),
                        ats_platform="Greenhouse",
                        work_mode=eligibility.work_mode,
                        visa_support=eligibility.visa_support,
                        relocation_support=eligibility.relocation_support,
                        international_hiring=eligibility.international_hiring,
                        remote_from_india=eligibility.remote_from_india,
                        eligibility_status=eligibility.eligibility_status,
                        duplicate_key=duplicate_key(company, role, location),
                    ))
        return jobs


class LeverSource(JobSource):
    name = "lever"
    companies = {
        "meesho": "Meesho",
        "cred": "CRED",
    }

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            for slug, company in self.companies.items():
                response = await client.get(f"https://api.lever.co/v0/postings/{slug}", params={"mode": "json"})
                if response.status_code != 200:
                    continue
                for item in response.json():
                    role = item.get("text") or "Unknown role"
                    categories = item.get("categories") or {}
                    location = categories.get("location") or "Not listed"
                    url = item.get("hostedUrl")
                    if not url:
                        continue
                    description = clean_html(" ".join([
                        item.get("descriptionPlain") or item.get("description") or "",
                        item.get("additionalPlain") or item.get("additional") or "",
                    ]))
                    eligibility = build_eligibility(location, description)
                    if not is_relevant(role, description, request) or not eligibility.eligible:
                        continue
                    jobs.append(JobCreate(
                        source=self.name,
                        external_id=str(item.get("id") or build_external_id(self.name, company, role, url)),
                        company=company,
                        role=role,
                        location=location,
                        url=url,
                        description=description,
                        official_apply_url=url,
                        official_career_page=career_page_from_url(url),
                        source_priority=source_priority(self.name),
                        ats_platform="Lever",
                        work_mode=eligibility.work_mode,
                        visa_support=eligibility.visa_support,
                        relocation_support=eligibility.relocation_support,
                        international_hiring=eligibility.international_hiring,
                        remote_from_india=eligibility.remote_from_india,
                        eligibility_status=eligibility.eligibility_status,
                        duplicate_key=duplicate_key(company, role, location),
                    ))
        return jobs


class AshbySource(JobSource):
    name = "ashby"
    companies = {
        "openai": "OpenAI",
        "confluent": "Confluent",
        "snowflake": "Snowflake",
    }

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            for slug, company in self.companies.items():
                response = await client.get(f"https://jobs.ashbyhq.com/{slug}")
                if response.status_code != 200:
                    continue
                soup = BeautifulSoup(response.text, "html.parser")
                page_text = clean_html(response.text)
                for link in soup.find_all("a", href=True):
                    role = link.get_text(" ", strip=True)
                    href = str(link["href"])
                    if not role or "/jobs/" not in href:
                        continue
                    url = href if href.startswith("http") else f"https://jobs.ashbyhq.com{href}"
                    location = infer_location(role, page_text)
                    description = page_text[:12000]
                    eligibility = build_eligibility(location, description)
                    if not is_relevant(role, description, request) or not eligibility.eligible:
                        continue
                    jobs.append(JobCreate(
                        source=self.name,
                        external_id=build_external_id(self.name, company, role, url),
                        company=company,
                        role=role,
                        location=location,
                        url=url,
                        description=description,
                        official_apply_url=url,
                        official_career_page=career_page_from_url(url),
                        source_priority=source_priority(self.name),
                        ats_platform="Ashby",
                        work_mode=eligibility.work_mode,
                        visa_support=eligibility.visa_support,
                        relocation_support=eligibility.relocation_support,
                        international_hiring=eligibility.international_hiring,
                        remote_from_india=eligibility.remote_from_india,
                        eligibility_status=eligibility.eligibility_status,
                        duplicate_key=duplicate_key(company, role, location),
                    ))
        return jobs


class SmartRecruitersSource(JobSource):
    name = "smartrecruiters"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        return []


class CompanyCareerPageSource(JobSource):
    name = "company_career_pages"

    def __init__(self, career_urls: list[str] | None = None) -> None:
        self.career_urls = career_urls or []

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            for url in self.career_urls:
                try:
                    response = await client.get(url)
                    if response.status_code != 200:
                        continue
                except Exception:
                    continue
                soup = BeautifulSoup(response.text, "html.parser")
                page_text = soup.get_text(" ", strip=True)
                for keyword in request.keywords:
                    if keyword.lower() in page_text.lower():
                        company = url.split("//")[-1].split("/")[0].replace("careers.", "").replace("www.", "")
                        jobs.append(JobCreate(
                            source=self.name,
                            external_id=build_external_id(self.name, company, keyword, url),
                            company=company,
                            role=keyword,
                            location="Remote / India",
                            url=url,
                            description=page_text[:12000],
                            official_apply_url=url,
                            official_career_page=career_page_from_url(url),
                            source_priority=source_priority(self.name),
                            work_mode="Remote",
                            remote_from_india=True,
                            eligibility_status="Eligible: India role.",
                            duplicate_key=duplicate_key(company, keyword, "Remote / India"),
                        ))
                        break
        return jobs


def infer_location(role: str, page_text: str) -> str:
    haystack = f"{role} {page_text}".lower()
    for location in ("Bengaluru", "Bangalore", "Gurgaon", "Gurugram", "Noida", "Delhi NCR", "Hyderabad", "Pune", "Mumbai", "Chennai", "India"):
        if location.lower() in haystack:
            return location
    if "remote" in haystack and "india" in haystack:
        return "Remote India"
    if "worldwide" in haystack or "global remote" in haystack:
        return "Global Remote"
    return "Not listed"
