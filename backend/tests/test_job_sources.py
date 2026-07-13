from app.schemas.dto import SearchRequest
from app.services.job_sources.aggregators import LinkedInSource


SAMPLE_LINKEDIN_CARD = """
<li>
  <div class="base-search-card" data-entity-urn="urn:li:jobPosting:4404005812">
    <a class="base-card__full-link" href="https://in.linkedin.com/jobs/view/associate-product-designer-at-aditya-birla-capital-4404005812"></a>
    <div class="base-search-card__info">
      <h3 class="base-search-card__title">Associate Product Designer</h3>
      <h4 class="base-search-card__subtitle">Aditya Birla Capital</h4>
      <span class="job-search-card__location">Maharashtra, India</span>
    </div>
  </div>
</li>
"""


def test_linkedin_source_parses_search_card() -> None:
    source = LinkedInSource()
    parsed = source._parse_card(__import__("bs4").BeautifulSoup(SAMPLE_LINKEDIN_CARD, "html.parser").select_one("div.base-search-card"))
    assert parsed is not None
    assert parsed["role"] == "Associate Product Designer"
    assert parsed["company"] == "Aditya Birla Capital"
    assert parsed["location"] == "Maharashtra, India"
    assert parsed["job_id"] == "4404005812"


def test_default_job_sources_include_linkedin_and_public_feeds() -> None:
    from app.services.job_search import default_job_sources

    names = {source.name for source in default_job_sources()}
    assert "linkedin" in names
    assert "jobicy" in names
    assert "himalayas" in names
    assert "greenhouse" in names
    assert "indeed" in names
    assert "naukri" in names
