from dataclasses import dataclass
from urllib.parse import urlparse


INDIA_TERMS = (
    "india",
    "bangalore",
    "bengaluru",
    "gurgaon",
    "gurugram",
    "noida",
    "delhi",
    "ncr",
    "hyderabad",
    "pune",
    "mumbai",
    "chennai",
)

GLOBAL_REMOTE_TERMS = (
    "worldwide",
    "anywhere",
    "global remote",
    "remote - global",
    "remote global",
    "work from anywhere",
    "fully remote",
    "remote from india",
)

VISA_TERMS = (
    "visa sponsorship",
    "sponsor visa",
    "sponsorship available",
    "work visa",
    "employer-sponsored work authorization",
    "work authorization sponsorship",
    "immigration support",
)

RELOCATION_TERMS = (
    "relocation support",
    "relocation assistance",
    "relocation package",
    "will relocate",
)

BLOCKED_REGION_TERMS = (
    "usa only",
    "us only",
    "u.s. only",
    "canada only",
    "americas only",
    "europe only",
    "latam only",
    "eu only",
)

DIRECT_SOURCE_PRIORITY = {
    "greenhouse": 1,
    "lever": 1,
    "ashby": 1,
    "smartrecruiters": 1,
    "company_career_pages": 1,
    "workday": 1,
    "workable": 1,
    "icims": 1,
    "jobvite": 1,
    "successfactors": 1,
    "oracle_recruiting": 1,
    "taleo": 1,
    "bamboohr": 1,
    "teamtailor": 1,
    "rippling": 1,
    "jazzhr": 1,
    "recruitee": 1,
    "breezyhr": 1,
    "pinpoint": 1,
    "comeet": 1,
    "linkedin": 2,
    "naukri": 2,
    "foundit": 2,
    "indeed": 2,
    "glassdoor": 2,
    "wellfound": 2,
    "instahyre": 2,
    "hirist": 2,
    "cutshort": 2,
    "timesjobs": 2,
    "google_jobs": 2,
}


@dataclass(frozen=True)
class EligibilityMetadata:
    work_mode: str
    visa_support: bool
    relocation_support: bool
    international_hiring: bool
    remote_from_india: bool
    eligible: bool
    eligibility_status: str


def build_eligibility(location: str | None, description: str) -> EligibilityMetadata:
    location_text = (location or "").lower()
    haystack = f"{location or ''} {description}".lower()
    india = any(term in location_text for term in INDIA_TERMS)
    visa = any(term in haystack for term in VISA_TERMS)
    relocation = any(term in haystack for term in RELOCATION_TERMS)
    blocked_region = any(term in haystack for term in BLOCKED_REGION_TERMS)
    global_remote = any(term in haystack for term in GLOBAL_REMOTE_TERMS) and not blocked_region
    remote_from_india = (india and "remote" in location_text) or "remote from india" in haystack
    international_hiring = global_remote or visa or relocation
    eligible = india or remote_from_india or international_hiring

    if not eligible:
        status = "Not eligible due to work authorization requirements."
    elif india:
        status = "Eligible: India role."
    elif remote_from_india or global_remote:
        status = "Eligible: remote/global remote appears supported."
    elif visa and relocation:
        status = "Eligible: visa sponsorship and relocation support mentioned."
    elif visa:
        status = "Eligible: visa sponsorship mentioned."
    else:
        status = "Eligible: relocation support mentioned."

    return EligibilityMetadata(
        work_mode=detect_work_mode(location, description),
        visa_support=visa,
        relocation_support=relocation,
        international_hiring=international_hiring,
        remote_from_india=remote_from_india,
        eligible=eligible,
        eligibility_status=status,
    )


def detect_work_mode(location: str | None, description: str) -> str:
    haystack = f"{location or ''} {description}".lower()
    if "hybrid" in haystack:
        return "Hybrid"
    if "remote" in haystack or "work from anywhere" in haystack:
        return "Remote"
    return "On-site"


def source_priority(source: str) -> int:
    return DIRECT_SOURCE_PRIORITY.get(source, 3)


def career_page_from_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return url
    return f"{parsed.scheme}://{parsed.netloc}"


def duplicate_key(company: str, role: str, location: str | None) -> str:
    value = " ".join([company, role, location or ""])
    return " ".join(value.lower().replace("-", " ").split())
