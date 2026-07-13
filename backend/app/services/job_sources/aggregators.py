import asyncio
import logging
import re
from urllib.parse import quote_plus

import httpx
from bs4 import BeautifulSoup

from app.schemas.dto import JobCreate, SearchRequest
from app.services.job_sources.base import JobSource, build_external_id
from app.services.job_sources.eligibility import build_eligibility, career_page_from_url, duplicate_key, source_priority
from app.services.job_sources.public_feeds import clean_html, is_relevant

logger = logging.getLogger(__name__)

USER_AGENT = "Mozilla/5.0 (compatible; SiliconRootsHirePilot/1.0; +https://siliconroots.local/hirepilot)"


class LinkedInSource(JobSource):
    name = "linkedin"
    search_url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    detail_url = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        seen_urls: set[str] = set()
        async with httpx.AsyncClient(timeout=30, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            for keyword in request.keywords[:3]:
                location = self._pick_location(request)
                for start in (0, 25):
                    if start:
                        await asyncio.sleep(1.5)
                    batch = await self._fetch_search_page(client, keyword, location, start)
                    if not batch:
                        break
                    descriptions = await self._fetch_descriptions(client, [item["job_id"] for item in batch[:12]])
                    for item in batch:
                        if item["url"] in seen_urls:
                            continue
                        seen_urls.add(item["url"])
                        description = descriptions.get(item["job_id"]) or f"{item['role']} at {item['company']} in {item['location']}."
                        eligibility = build_eligibility(item["location"], description)
                        if not is_relevant(item["role"], description, request) or not eligibility.eligible:
                            continue
                        jobs.append(JobCreate(
                            source=self.name,
                            external_id=item["job_id"],
                            company=item["company"],
                            role=item["role"],
                            location=item["location"],
                            url=item["url"],
                            description=description,
                            official_apply_url=item["url"],
                            official_career_page="https://www.linkedin.com/jobs",
                            source_priority=source_priority(self.name),
                            ats_platform="LinkedIn",
                            work_mode=eligibility.work_mode,
                            visa_support=eligibility.visa_support,
                            relocation_support=eligibility.relocation_support,
                            international_hiring=eligibility.international_hiring,
                            remote_from_india=eligibility.remote_from_india,
                            eligibility_status=eligibility.eligibility_status,
                            duplicate_key=duplicate_key(item["company"], item["role"], item["location"]),
                        ))
        return jobs

    async def _fetch_search_page(
        self,
        client: httpx.AsyncClient,
        keyword: str,
        location: str,
        start: int,
    ) -> list[dict[str, str]]:
        response = await client.get(
            self.search_url,
            params={"keywords": keyword, "location": location, "start": start},
        )
        if response.status_code == 429:
            logger.warning("LinkedIn rate limited for %s; backing off", keyword)
            await asyncio.sleep(3)
            return []
        if response.status_code != 200:
            logger.warning("LinkedIn search failed for %s (%s)", keyword, response.status_code)
            return []
        soup = BeautifulSoup(response.text, "html.parser")
        cards = soup.select("div.base-search-card, li")
        results: list[dict[str, str]] = []
        for card in cards:
            parsed = self._parse_card(card)
            if parsed:
                results.append(parsed)
        return results

    def _parse_card(self, card) -> dict[str, str] | None:
        link = card.select_one("a.base-card__full-link")
        title_el = card.select_one(".base-search-card__title")
        company_el = card.select_one(".base-search-card__subtitle")
        location_el = card.select_one(".job-search-card__location")
        if not link or not title_el:
            return None
        role = title_el.get_text(" ", strip=True)
        company = company_el.get_text(" ", strip=True) if company_el else "Unknown"
        location = location_el.get_text(" ", strip=True) if location_el else "India"
        url = str(link.get("href") or "").split("?")[0]
        if not role or not url:
            return None
        job_id = self._extract_job_id(card, url)
        return {"job_id": job_id, "role": role, "company": company, "location": location, "url": url}

    def _extract_job_id(self, card, url: str) -> str:
        entity = card.get("data-entity-urn") or ""
        match = re.search(r"jobPosting:(\d+)", entity)
        if match:
            return match.group(1)
        match = re.search(r"(\d{6,})", url)
        return match.group(1) if match else build_external_id(self.name, url, url, url)

    async def _fetch_descriptions(self, client: httpx.AsyncClient, job_ids: list[str]) -> dict[str, str]:
        async def fetch_one(job_id: str) -> tuple[str, str]:
            try:
                response = await client.get(self.detail_url.format(job_id=job_id))
                if response.status_code != 200:
                    return job_id, ""
                soup = BeautifulSoup(response.text, "html.parser")
                node = soup.select_one(".show-more-less-html__markup, .description__text, .core-section-container__content")
                return job_id, clean_html(node.get_text(" ", strip=True) if node else "")
            except Exception:
                return job_id, ""

        pairs = await asyncio.gather(*(fetch_one(job_id) for job_id in job_ids if job_id))
        return {job_id: description for job_id, description in pairs if description}

    def _pick_location(self, request: SearchRequest) -> str:
        for location in request.locations:
            if location.strip():
                return location
        return "India"


class JobicySource(JobSource):
    name = "jobicy"
    api_url = "https://jobicy.com/api/v2/remote-jobs"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        tags = self._tags_for_request(request)
        async with httpx.AsyncClient(timeout=30, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            for tag in tags:
                response = await client.get(self.api_url, params={"count": 50, "tag": tag, "geo": "india"})
                if response.status_code != 200:
                    continue
                for item in response.json().get("jobs", []):
                    job = self._to_job(item, request)
                    if job:
                        jobs.append(job)
        return jobs

    def _tags_for_request(self, request: SearchRequest) -> list[str]:
        tags: list[str] = []
        for keyword in request.keywords:
            normalized = keyword.lower()
            if "design" in normalized:
                tags.append("design")
            elif "product" in normalized:
                tags.append("product")
            elif "engineer" in normalized or "developer" in normalized:
                tags.append("dev")
            elif "data" in normalized:
                tags.append("data")
        return list(dict.fromkeys(tags or ["design", "product", "dev"]))

    def _to_job(self, item: dict, request: SearchRequest) -> JobCreate | None:
        role = item.get("jobTitle") or "Unknown role"
        company = item.get("companyName") or "Unknown"
        url = item.get("url")
        if not url:
            return None
        description = clean_html(item.get("jobDescription") or item.get("jobExcerpt") or "")
        location = item.get("jobGeo") or "Remote"
        eligibility = build_eligibility(location, description)
        if not is_relevant(role, description, request) or not eligibility.eligible:
            return None
        return JobCreate(
            source=self.name,
            external_id=str(item.get("id") or build_external_id(self.name, company, role, url)),
            company=company,
            role=role,
            location=location,
            url=url,
            description=description,
            official_apply_url=url,
            official_career_page="https://jobicy.com",
            source_priority=source_priority(self.name),
            ats_platform="Jobicy",
            work_mode=eligibility.work_mode,
            visa_support=eligibility.visa_support,
            relocation_support=eligibility.relocation_support,
            international_hiring=eligibility.international_hiring,
            remote_from_india=eligibility.remote_from_india,
            eligibility_status=eligibility.eligibility_status,
            duplicate_key=duplicate_key(company, role, location),
        )


class HimalayasSource(JobSource):
    name = "himalayas"
    api_url = "https://himalayas.app/jobs/api"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with httpx.AsyncClient(timeout=30, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
            for offset in (0, 50, 100):
                response = await client.get(self.api_url, params={"limit": 50, "offset": offset})
                if response.status_code != 200:
                    break
                payload = response.json()
                batch = payload.get("jobs", [])
                if not batch:
                    break
                for item in batch:
                    job = self._to_job(item, request)
                    if job:
                        jobs.append(job)
                if len(jobs) >= 40:
                    break
        return jobs[:40]

    def _to_job(self, item: dict, request: SearchRequest) -> JobCreate | None:
        role = item.get("title") or "Unknown role"
        company = item.get("companyName") or "Unknown"
        url = item.get("applicationLink")
        if not url:
            return None
        description = clean_html(item.get("description") or item.get("excerpt") or "")
        location = ", ".join(item.get("locationRestrictions") or []) or "Remote"
        eligibility = build_eligibility(location, description)
        if not is_relevant(role, description, request) or not eligibility.eligible:
            return None
        return JobCreate(
            source=self.name,
            external_id=build_external_id(self.name, company, role, url),
            company=company,
            role=role,
            location=location,
            url=url,
            description=description,
            official_apply_url=url,
            official_career_page="https://himalayas.app",
            source_priority=source_priority(self.name),
            ats_platform="Himalayas",
            work_mode=eligibility.work_mode,
            visa_support=eligibility.visa_support,
            relocation_support=eligibility.relocation_support,
            international_hiring=eligibility.international_hiring,
            remote_from_india=eligibility.remote_from_india,
            eligibility_status=eligibility.eligibility_status,
            duplicate_key=duplicate_key(company, role, location),
        )


class IndeedIndiaSource(JobSource):
    name = "indeed"
    search_url = "https://in.indeed.com/jobs?q={keyword}&l={location}"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            logger.warning("Playwright unavailable; skipping Indeed source")
            return jobs

        location = next((item for item in request.locations if item.strip()), "India")
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            page = await browser.new_page(user_agent=USER_AGENT)
            for keyword in request.keywords[:3]:
                url = self.search_url.format(keyword=quote_plus(keyword), location=quote_plus(location))
                try:
                    await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    await page.wait_for_timeout(2500)
                    cards = await page.locator("div.job_seen_beacon, .jobsearch-ResultsList > li, div.cardOutline").all()
                    for card in cards[:20]:
                        parsed = await self._parse_card(card, keyword, url)
                        if not parsed:
                            continue
                        role, company, job_location, job_url, description = parsed
                        eligibility = build_eligibility(job_location, description)
                        if not is_relevant(role, description, request) or not eligibility.eligible:
                            continue
                        jobs.append(JobCreate(
                            source=self.name,
                            external_id=build_external_id(self.name, company, role, job_url),
                            company=company,
                            role=role,
                            location=job_location,
                            url=job_url,
                            description=description,
                            official_apply_url=job_url,
                            official_career_page="https://in.indeed.com",
                            source_priority=source_priority(self.name),
                            ats_platform="Indeed",
                            work_mode=eligibility.work_mode,
                            visa_support=eligibility.visa_support,
                            relocation_support=eligibility.relocation_support,
                            international_hiring=eligibility.international_hiring,
                            remote_from_india=eligibility.remote_from_india,
                            eligibility_status=eligibility.eligibility_status,
                            duplicate_key=duplicate_key(company, role, job_location),
                        ))
                except Exception as exc:
                    logger.warning("Indeed search failed for %s: %s", keyword, exc)
            await browser.close()
        return jobs

    async def _parse_card(self, card, keyword: str, fallback_url: str) -> tuple[str, str, str, str, str] | None:
        title = await self._text(card, "h2.jobTitle span, h2 a span, .jobTitle")
        company = await self._text(card, "[data-testid='company-name'], .companyName, .company")
        location = await self._text(card, "[data-testid='text-location'], .companyLocation")
        link = card.locator("h2.jobTitle a, a.jcs-JobTitle, a[data-jk]").first
        href = await link.get_attribute("href") if await link.count() else None
        job_url = href if href and href.startswith("http") else f"https://in.indeed.com{href or ''}"
        text = (await card.text_content() or "").strip()
        if not title:
            return None
        description = clean_html(text) or f"{title} at {company or 'Unknown'} in {location or 'India'}."
        return title.strip(), (company or "Unknown").strip(), (location or "India").strip(), job_url or fallback_url, description

    async def _text(self, card, selector: str) -> str:
        locator = card.locator(selector).first
        if not await locator.count():
            return ""
        return (await locator.text_content() or "").strip()


class NaukriSource(JobSource):
    name = "naukri"
    search_url = "https://www.naukri.com/{slug}-jobs-in-india"

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            logger.warning("Playwright unavailable; skipping Naukri source")
            return jobs

        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            page = await browser.new_page(user_agent=USER_AGENT)
            for keyword in request.keywords[:3]:
                slug = keyword.lower().replace(" ", "-")
                url = self.search_url.format(slug=slug)
                try:
                    await page.goto(url, wait_until="networkidle", timeout=45000)
                    await page.wait_for_timeout(3000)
                    cards = await page.locator(".srp-jobtuple-wrapper, article.jobTuple, .cust-job-tuple").all()
                    for card in cards[:20]:
                        parsed = await self._parse_card(card, url)
                        if not parsed:
                            continue
                        role, company, location, job_url, description = parsed
                        eligibility = build_eligibility(location, description)
                        if not is_relevant(role, description, request) or not eligibility.eligible:
                            continue
                        jobs.append(JobCreate(
                            source=self.name,
                            external_id=build_external_id(self.name, company, role, job_url),
                            company=company,
                            role=role,
                            location=location,
                            url=job_url,
                            description=description,
                            official_apply_url=job_url,
                            official_career_page="https://www.naukri.com",
                            source_priority=source_priority(self.name),
                            ats_platform="Naukri",
                            work_mode=eligibility.work_mode,
                            visa_support=eligibility.visa_support,
                            relocation_support=eligibility.relocation_support,
                            international_hiring=eligibility.international_hiring,
                            remote_from_india=eligibility.remote_from_india,
                            eligibility_status=eligibility.eligibility_status,
                            duplicate_key=duplicate_key(company, role, location),
                        ))
                except Exception as exc:
                    logger.warning("Naukri search failed for %s: %s", keyword, exc)
            await browser.close()
        return jobs

    async def _parse_card(self, card, fallback_url: str) -> tuple[str, str, str, str, str] | None:
        title = await self._text(card, ".title, a.title, .job-title")
        company = await self._text(card, ".comp-name, .subTitle, .companyInfo")
        location = await self._text(card, ".loc, .location")
        link = card.locator("a.title, a.jobTupleTitle, a").first
        href = await link.get_attribute("href") if await link.count() else None
        job_url = href if href and href.startswith("http") else fallback_url
        text = (await card.text_content() or "").strip()
        if not title:
            return None
        description = clean_html(text) or f"{title} at {company or 'Unknown'} in {location or 'India'}."
        return title.strip(), (company or "Unknown").strip(), (location or "India").strip(), job_url, description

    async def _text(self, card, selector: str) -> str:
        locator = card.locator(selector).first
        if not await locator.count():
            return ""
        return (await locator.text_content() or "").strip()


DEFAULT_CAREER_PAGES = (
    "https://www.linkedin.com/jobs/search/?keywords=product%20designer&location=India",
    "https://wellfound.com/role/l/product-designer/india",
    "https://www.instahyre.com/search-jobs/?keywords=product+designer",
    "https://www.hirist.tech/j/product-designer",
    "https://www.foundit.in/srp/results?query=product+designer&locations=India",
    "https://www.glassdoor.co.in/Job/india-product-designer-jobs-SRCH_IL.0,5_IN115_KO6,22.htm",
)
