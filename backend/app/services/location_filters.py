from dataclasses import dataclass

from app.models.entities import Job
from app.services.location_catalog import GLOBAL_REMOTE_TERMS, LOCATION_CATALOG

CITY_ALIASES: dict[str, tuple[str, ...]] = {
    "bangalore": ("bangalore", "bengaluru"),
    "bengaluru": ("bengaluru", "bangalore"),
    "gurgaon": ("gurgaon", "gurugram"),
    "gurugram": ("gurugram", "gurgaon"),
    "delhi ncr": ("delhi", "ncr", "new delhi", "delhi ncr"),
    "noida": ("noida",),
    "mumbai": ("mumbai", "bombay"),
    "hyderabad": ("hyderabad",),
    "pune": ("pune",),
    "chennai": ("chennai", "madras"),
    "remote india": ("remote india", "remote", "work from home", "wfh"),
    "hybrid india": ("hybrid india", "hybrid"),
}


@dataclass(frozen=True)
class JobLocationFilters:
    home_country: str | None = None
    countries: tuple[str, ...] = ()
    cities: tuple[str, ...] = ()
    work_modes: tuple[str, ...] = ()
    remote_only: bool = False
    include_global_remote: bool = True


def normalize(value: str) -> str:
    return " ".join(value.lower().replace("-", " ").split())


def country_terms(country: str) -> tuple[str, ...]:
    terms = {normalize(country)}
    meta = LOCATION_CATALOG.get(country)
    if meta:
        terms.add(normalize(str(meta["code"])))
    aliases = {
        "united states": ("usa", "u.s.", "us", "united states"),
        "united kingdom": ("uk", "united kingdom", "england"),
        "global remote": ("global remote", "remote global", "worldwide", "work from anywhere"),
    }
    for alias in aliases.get(normalize(country), ()):
        terms.add(alias)
    if normalize(country) == "india":
        terms.update({"india", "bangalore", "bengaluru", "hyderabad", "pune", "mumbai", "chennai", "gurgaon", "gurugram", "noida", "delhi"})
    return tuple(terms)


def sanitize_cities(cities: tuple[str, ...], countries: tuple[str, ...] = ()) -> tuple[str, ...]:
    """Drop country names accidentally stored as cities (e.g. 'India' from resume parsing)."""
    blocked = {normalize(name) for name in LOCATION_CATALOG}
    blocked.update(normalize(country) for country in countries if country)
    return tuple(city for city in cities if city and normalize(city) not in blocked)


def city_terms(city: str) -> tuple[str, ...]:
    normalized = normalize(city)
    aliases = CITY_ALIASES.get(normalized, (normalized,))
    return tuple(dict.fromkeys(aliases))


def job_haystack(job: Job) -> str:
    return normalize(" ".join([
        job.location or "",
        job.description or "",
        job.work_mode or "",
        job.role or "",
        job.company or "",
    ]))


def job_matches_filters(job: Job, filters: JobLocationFilters) -> bool:
    haystack = job_haystack(job)

    if filters.remote_only and not _is_remote_job(job, haystack):
        return False

    country_pool = list(filters.countries)
    if filters.home_country and filters.home_country not in country_pool:
        country_pool.insert(0, filters.home_country)

    if country_pool:
        country_match = any(any(term in haystack for term in country_terms(country)) for country in country_pool)
        global_match = filters.include_global_remote and any(term in haystack for term in GLOBAL_REMOTE_TERMS)
        if not country_match and not global_match:
            return False

    if filters.cities:
        city_match = any(any(term in haystack for term in city_terms(city)) for city in filters.cities)
        global_city = any(normalize(city) in {"remote global", "work from anywhere", "worldwide"} for city in filters.cities)
        if not city_match and not (global_city and any(term in haystack for term in GLOBAL_REMOTE_TERMS)):
            return False

    if filters.work_modes and filters.remote_only:
        if not any(normalize(mode) in haystack for mode in filters.work_modes):
            if not (job.work_mode and normalize(job.work_mode) in {normalize(mode) for mode in filters.work_modes}):
                return False

    return True


def _is_remote_job(job: Job, haystack: str) -> bool:
    if job.work_mode and normalize(job.work_mode) == "remote":
        return True
    return any(term in haystack for term in GLOBAL_REMOTE_TERMS + (" remote", "remote ", "work from home", "wfh"))


def build_search_locations(
    home_country: str | None,
    preferred_countries: list[str],
    preferred_cities: list[str],
    work_modes: list[str],
) -> list[str]:
    locations: list[str] = []
    for city in preferred_cities:
        if city.strip():
            locations.append(city.strip())
    for country in preferred_countries or ([home_country] if home_country else []):
        if country and country not in locations:
            locations.append(country)
        for city in LOCATION_CATALOG.get(country, {}).get("cities", [])[:3]:
            if city not in locations:
                locations.append(str(city))
    if any(normalize(mode) == "remote" for mode in work_modes) and "Remote Global" not in locations:
        locations.append("Remote Global")
    return locations or ["Remote Global"]
