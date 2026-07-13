from app.services.job_search import default_job_sources

SOURCE_CATALOG: dict[str, dict[str, str]] = {
    "greenhouse": {"label": "Greenhouse", "website": "boards.greenhouse.io", "category": "Company ATS"},
    "lever": {"label": "Lever", "website": "jobs.lever.co", "category": "Company ATS"},
    "ashby": {"label": "Ashby", "website": "jobs.ashbyhq.com", "category": "Company ATS"},
    "smartrecruiters": {"label": "SmartRecruiters", "website": "smartrecruiters.com", "category": "Company ATS"},
    "company_career_pages": {"label": "Career Portals", "website": "Company career pages", "category": "Company sites"},
    "linkedin": {"label": "LinkedIn Jobs", "website": "linkedin.com/jobs", "category": "Job board"},
    "indeed": {"label": "Indeed India", "website": "in.indeed.com", "category": "Job board"},
    "naukri": {"label": "Naukri", "website": "naukri.com", "category": "Job board"},
    "jobicy": {"label": "Jobicy", "website": "jobicy.com", "category": "Remote jobs"},
    "himalayas": {"label": "Himalayas", "website": "himalayas.app", "category": "Remote jobs"},
    "remotive": {"label": "Remotive", "website": "remotive.com", "category": "Remote jobs"},
    "arbeitnow": {"label": "Arbeitnow", "website": "arbeitnow.com", "category": "Remote jobs"},
    "remoteok": {"label": "Remote OK", "website": "remoteok.com", "category": "Remote jobs"},
}


def source_label(source_id: str) -> str:
    return SOURCE_CATALOG.get(source_id, {}).get("label", source_id.replace("_", " ").title())


def configured_job_sources() -> list[dict[str, str]]:
    sources: list[dict[str, str]] = []
    seen: set[str] = set()
    for source in default_job_sources():
        if source.name in seen:
            continue
        seen.add(source.name)
        meta = SOURCE_CATALOG.get(source.name, {})
        sources.append({
            "id": source.name,
            "label": meta.get("label", source.name.replace("_", " ").title()),
            "website": meta.get("website", source.name),
            "category": meta.get("category", "Job source"),
        })
    return sources
