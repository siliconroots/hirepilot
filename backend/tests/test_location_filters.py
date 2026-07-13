from app.models.entities import Job
from app.services.location_filters import JobLocationFilters, job_matches_filters, sanitize_cities


def test_job_matches_us_remote_filter() -> None:
    job = Job(
        source="linkedin",
        external_id="1",
        company="Acme",
        role="Product Designer",
        location="Remote US",
        url="https://example.com/job",
        description="Remote product designer role for US candidates.",
        work_mode="Remote",
        match_score=80,
        is_shortlisted=True,
    )
    filters = JobLocationFilters(
        home_country="United States",
        countries=("United States",),
        cities=("Remote US",),
        work_modes=("Remote",),
        remote_only=True,
    )
    assert job_matches_filters(job, filters) is True


def test_job_matches_india_city_filter() -> None:
    job = Job(
        source="naukri",
        external_id="2",
        company="PhonePe",
        role="Product Designer",
        location="Bengaluru, India",
        url="https://example.com/job2",
        description="Hybrid product design role in Bengaluru.",
        work_mode="Hybrid",
        match_score=70,
        is_shortlisted=False,
    )
    filters = JobLocationFilters(home_country="India", countries=("India",), cities=("Bengaluru",))
    assert job_matches_filters(job, filters) is True


def test_bangalore_alias_matches_bengaluru_job() -> None:
    job = Job(
        source="linkedin",
        external_id="4",
        company="Adobe",
        role="Product Designer",
        location="Bengaluru East, Karnataka, India",
        url="https://example.com/job4",
        description="On-site product designer role in Bengaluru.",
        work_mode="On-site",
        match_score=92,
        is_shortlisted=True,
    )
    filters = JobLocationFilters(home_country="India", countries=("India",), cities=("Bangalore",))
    assert job_matches_filters(job, filters) is True


def test_sanitize_cities_drops_country_names() -> None:
    assert sanitize_cities(("India", "Gurgaon"), ("India",)) == ("Gurgaon",)


def test_on_site_india_job_not_blocked_by_remote_hybrid_preferences() -> None:
    job = Job(
        source="linkedin",
        external_id="3",
        company="Adobe",
        role="Product Designer",
        location="Bengaluru East, Karnataka, India",
        url="https://example.com/job3",
        description="On-site product designer role in Bengaluru.",
        work_mode="On-site",
        match_score=92,
        is_shortlisted=True,
    )
    filters = JobLocationFilters(
        home_country="India",
        countries=("India",),
        cities=("India",),
        work_modes=("Remote", "Hybrid"),
        remote_only=False,
    )
    assert job_matches_filters(job, filters) is True
