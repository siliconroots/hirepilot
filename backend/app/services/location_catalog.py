LOCATION_CATALOG: dict[str, dict[str, list[str] | str]] = {
    "India": {
        "code": "IN",
        "cities": [
            "Bengaluru", "Bangalore", "Hyderabad", "Pune", "Mumbai", "Chennai",
            "Gurgaon", "Gurugram", "Noida", "Delhi NCR", "Remote India", "Hybrid India",
        ],
    },
    "United States": {
        "code": "US",
        "cities": [
            "San Francisco", "New York", "Seattle", "Austin", "Boston", "Los Angeles",
            "Chicago", "Denver", "Remote US", "Hybrid US",
        ],
    },
    "United Kingdom": {
        "code": "GB",
        "cities": ["London", "Manchester", "Edinburgh", "Remote UK", "Hybrid UK"],
    },
    "Canada": {
        "code": "CA",
        "cities": ["Toronto", "Vancouver", "Montreal", "Remote Canada", "Hybrid Canada"],
    },
    "Germany": {
        "code": "DE",
        "cities": ["Berlin", "Munich", "Hamburg", "Remote Germany", "Hybrid Germany"],
    },
    "Singapore": {
        "code": "SG",
        "cities": ["Singapore", "Remote Singapore"],
    },
    "Australia": {
        "code": "AU",
        "cities": ["Sydney", "Melbourne", "Brisbane", "Remote Australia"],
    },
    "Global Remote": {
        "code": "GLOBAL",
        "cities": ["Remote Global", "Work From Anywhere", "Worldwide"],
    },
}

WORK_MODES = ["Remote", "Hybrid", "On-site"]

GLOBAL_REMOTE_TERMS = (
    "remote global",
    "global remote",
    "worldwide",
    "work from anywhere",
    "anywhere",
    "fully remote",
)


def catalog_response() -> dict:
    return {
        "countries": [
            {
                "name": country,
                "code": meta["code"],
                "cities": meta["cities"],
            }
            for country, meta in LOCATION_CATALOG.items()
        ],
        "work_modes": WORK_MODES,
    }
