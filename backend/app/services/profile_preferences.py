from app.models.entities import PersonalProfile
from app.schemas.dto import PersonalProfileRead


def profile_location_prefs(profile: PersonalProfile) -> dict:
    parsed = profile.parsed_profile or {}
    fallback_keywords = list(parsed.get("search_keywords") or profile.target_roles or profile.skills or [])[:8]
    return {
        "home_country": parsed.get("home_country"),
        "preferred_countries": parsed.get("preferred_countries") or [],
        "preferred_cities": parsed.get("preferred_cities") or profile.preferred_locations or [],
        "remote_only": bool(parsed.get("remote_only", False)),
        "include_global_remote": bool(parsed.get("include_global_remote", True)),
        "search_keywords": parsed.get("search_keywords") or fallback_keywords,
        "suggested_search_keywords": parsed.get("suggested_search_keywords") or fallback_keywords,
    }


def enrich_profile_read(profile: PersonalProfile) -> PersonalProfileRead:
    prefs = profile_location_prefs(profile)
    return PersonalProfileRead.model_validate(profile).model_copy(update=prefs)


def merge_location_prefs_into_parsed(parsed_profile: dict, payload: dict) -> dict:
    merged = dict(parsed_profile)
    for key in (
        "home_country",
        "preferred_countries",
        "preferred_cities",
        "remote_only",
        "include_global_remote",
        "search_keywords",
        "suggested_search_keywords",
    ):
        if key in payload and payload[key] is not None:
            merged[key] = payload[key]
    if payload.get("preferred_cities"):
        merged["preferred_cities"] = payload["preferred_cities"]
    return merged
