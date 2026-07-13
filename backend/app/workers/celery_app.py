from celery import Celery

from app.core.config import get_settings


settings = get_settings()
celery_app = Celery(
    "hirepilot",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.timezone = "Asia/Kolkata"
celery_app.conf.beat_schedule = {
    "job-discovery-hourly": {"task": "app.workers.tasks.job_discovery_agent", "schedule": 60 * 60, "options": {"queue": "discovery"}},
    "duplicate-detection-hourly": {"task": "app.workers.tasks.duplicate_detection_agent", "schedule": 60 * 60, "options": {"queue": "discovery"}},
    "career-os-morning": {"task": "app.workers.tasks.run_morning_career_os", "schedule": 60 * 60 * 24, "options": {"queue": "career_os"}},
    "resume-intelligence-morning": {"task": "app.workers.tasks.resume_intelligence_agent", "schedule": 60 * 60 * 24, "options": {"queue": "intelligence"}},
    "company-research-morning": {"task": "app.workers.tasks.company_research_agent", "schedule": 60 * 60 * 24, "options": {"queue": "intelligence"}},
    "interview-prep-morning": {"task": "app.workers.tasks.interview_preparation_agent", "schedule": 60 * 60 * 24, "options": {"queue": "intelligence"}},
    "learning-agent-daily": {"task": "app.workers.tasks.learning_agent", "schedule": 60 * 60 * 24, "options": {"queue": "strategy"}},
    "career-strategy-daily": {"task": "app.workers.tasks.career_strategy_agent", "schedule": 60 * 60 * 24, "options": {"queue": "strategy"}},
    "weekly-career-report": {"task": "app.workers.tasks.generate_weekly_report", "schedule": 60 * 60 * 24 * 7, "options": {"queue": "reports"}},
    "weekly-self-improvement": {"task": "app.workers.tasks.self_improvement_agent", "schedule": 60 * 60 * 24 * 7, "options": {"queue": "strategy"}},
    "send-reminders": {"task": "app.workers.tasks.send_due_reminders", "schedule": 60 * 15, "options": {"queue": "notifications"}},
}
