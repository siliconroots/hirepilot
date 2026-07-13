from app.schemas.dto import JobCreate
from app.services.scoring import MatchScorer


def test_generic_role_scores_above_shortlist_threshold() -> None:
    job = JobCreate(
        source="test",
        external_id="1",
        company="Adobe",
        role="Senior Product Designer",
        location="Remote India",
        salary_min_lpa=45,
        url="https://example.com/job",
        description="Product design UX research design systems prototyping leadership stakeholder collaboration documentation strategy",
    )

    result = MatchScorer().score(job)

    assert result.score >= 80
    assert result.shortlisted is True
    assert result.dimensions["technical_match"] >= 80
    assert result.dimensions["salary_match"] >= 80
    assert result.dimensions["remote_score"] >= 80


def test_low_salary_non_exceptional_company_is_not_shortlisted() -> None:
    job = JobCreate(
        source="test",
        external_id="2",
        company="Unknown Startup",
        role="Senior Product Designer",
        location="India",
        salary_min_lpa=18,
        url="https://example.com/job2",
        description="Product design UX research design systems collaboration",
    )

    result = MatchScorer().score(job)

    assert result.shortlisted is False


def test_outside_india_without_sponsorship_is_not_shortlisted() -> None:
    job = JobCreate(
        source="test",
        external_id="3",
        company="Strong Platform Company",
        role="Senior Platform Engineer",
        location="Berlin, Germany",
        salary_min_lpa=45,
        url="https://example.com/job3",
        description="AWS Kubernetes Terraform Linux Docker CI/CD Helm platform engineering infrastructure ownership architecture",
    )

    result = MatchScorer().score(job)

    assert result.breakdown["market_allowed"] is False
    assert result.shortlisted is False


def test_outside_india_with_india_boilerplate_is_not_shortlisted() -> None:
    job = JobCreate(
        source="test",
        external_id="5",
        company="Priority Company",
        role="Senior Platform Engineer",
        location="Sydney, Australia",
        salary_min_lpa=50,
        url="https://example.com/job5",
        description="AWS Kubernetes Terraform Linux CI/CD platform engineering. Our company has offices in India and Singapore.",
    )

    result = MatchScorer().score(job)

    assert result.breakdown["market_allowed"] is False
    assert result.shortlisted is False


def test_outside_india_with_visa_sponsorship_can_be_shortlisted() -> None:
    job = JobCreate(
        source="test",
        external_id="4",
        company="Strong Platform Company",
        role="Senior Platform Engineer",
        location="Berlin, Germany",
        salary_min_lpa=45,
        url="https://example.com/job4",
        description="AWS Kubernetes Terraform Linux Docker CI/CD Helm platform engineering infrastructure ownership architecture with visa sponsorship and relocation support",
    )

    result = MatchScorer().score(job)

    assert result.breakdown["market_allowed"] is True
    assert result.dimensions["location_match"] >= 80


def test_design_role_is_not_penalized_for_internet_or_collaboration_mentions() -> None:
    job = JobCreate(
        source="test",
        external_id="6",
        company="Stripe",
        role="Product Designer, Global",
        location="Remote Global",
        url="https://example.com/job6",
        description=(
            "Our mission is to increase the GDP of the internet. "
            "Designers work directly with engineers, product managers, data scientists, and marketers. "
            "Design systems prototyping usability testing product designer figma sketch."
        ),
    )

    result = MatchScorer().score(job)

    assert result.breakdown["penalty"] == 0
    assert result.breakdown["role_match"] is True
    assert result.score >= 75
    assert result.shortlisted is True
