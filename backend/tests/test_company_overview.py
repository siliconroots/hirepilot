from app.services.company_overview import CompanyOverviewService


def test_company_overview_builds_review_links() -> None:
    overview = CompanyOverviewService().build("Stripe", job=None)
    sources = {link.source for link in overview.review_links}
    assert "glassdoor" in sources
    assert "ambitionbox" in sources
    assert "levels" in sources
    assert "blind" in sources
    assert overview.salary_insights
    assert overview.employee_experience


def test_company_overview_includes_job_salary() -> None:
    class FakeJob:
        company = "Adobe"
        salary_min_lpa = 18.0
        salary_max_lpa = 24.0
        expected_salary_lpa = 21.0
        salary_match = 88
        company_reputation = 95
        work_life_balance = 72
        work_mode = "Hybrid"
        remote_score = 80

    overview = CompanyOverviewService().build("Adobe", FakeJob())  # type: ignore[arg-type]
    assert overview.job_salary_note is not None
    assert "18" in overview.job_salary_note
    assert "88" in (overview.salary_insights or "")
