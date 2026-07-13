from playwright.async_api import async_playwright

from app.schemas.dto import JobCreate, SearchRequest
from app.services.job_sources.base import JobSource, build_external_id


class BrowserSearchSource(JobSource):
    """Playwright adapter for dynamic job boards.

    Sites like LinkedIn, Indeed, Naukri, Foundit, Workday, and Google Jobs frequently
    change markup and enforce anti-bot controls. This adapter centralizes browser
    automation while keeping source-specific selectors isolated and replaceable.
    """

    def __init__(self, name: str, search_url_template: str, result_selector: str, title_selector: str) -> None:
        self.name = name
        self.search_url_template = search_url_template
        self.result_selector = result_selector
        self.title_selector = title_selector

    async def search(self, request: SearchRequest) -> list[JobCreate]:
        jobs: list[JobCreate] = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            for keyword in request.keywords:
                url = self.search_url_template.format(keyword=keyword.replace(" ", "+"), location="India")
                await page.goto(url, wait_until="domcontentloaded")
                cards = await page.locator(self.result_selector).all()
                for card in cards[:20]:
                    title = await card.locator(self.title_selector).first.text_content()
                    text = await card.text_content()
                    if not title or not text:
                        continue
                    jobs.append(JobCreate(
                        source=self.name,
                        external_id=build_external_id(self.name, self.name, title.strip(), url),
                        company=self.name,
                        role=title.strip(),
                        location="India / Remote / Hybrid",
                        url=url,
                        description=text.strip(),
                    ))
            await browser.close()
        return jobs
