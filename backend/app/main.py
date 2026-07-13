from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from sqlalchemy import text

from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import Base, engine
from app.models import entities  # noqa: F401
from app.workers.celery_app import celery_app


settings = get_settings()
configure_logging()

app = FastAPI(title=settings.app_name, version="0.1.0")
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix=settings.api_prefix)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_local_schema()
    try:
        celery_app.send_task("app.workers.tasks.discover_jobs")
    except Exception:
        # Local-first startup should not fail if Redis/Celery is still booting.
        pass


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


def ensure_local_schema() -> None:
    statements = [
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS official_apply_url TEXT",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS official_career_page TEXT",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS source_priority INTEGER DEFAULT 3",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS ats_platform VARCHAR(80)",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS work_mode VARCHAR(80)",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS visa_support BOOLEAN DEFAULT FALSE",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS relocation_support BOOLEAN DEFAULT FALSE",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS international_hiring BOOLEAN DEFAULT FALSE",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS remote_from_india BOOLEAN DEFAULT FALSE",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS eligibility_status VARCHAR(255) DEFAULT 'Eligible for review'",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS application_deadline DATE",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS expected_salary_lpa FLOAT",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS interview_probability INTEGER DEFAULT 0",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS duplicate_key VARCHAR(500)",
        "CREATE INDEX IF NOT EXISTS ix_jobs_duplicate_key ON jobs (duplicate_key)",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS professional_title VARCHAR(255)",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS summary TEXT",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS years_experience FLOAT",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS target_roles JSON DEFAULT '[]'",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS industries JSON DEFAULT '[]'",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS seniority VARCHAR(120)",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS preferred_skills JSON DEFAULT '[]'",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS parsed_profile JSON DEFAULT '{}'",
        "ALTER TABLE personal_profile ADD COLUMN IF NOT EXISTS confirmed BOOLEAN DEFAULT FALSE",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
