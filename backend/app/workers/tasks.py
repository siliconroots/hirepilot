import asyncio
from datetime import datetime
from uuid import UUID

from sqlalchemy import select

from app.db.session import SessionLocal
from app.services.application.preparer import ApplicationPreparer
from app.models.entities import CareerMemory, Job, Reminder, ReminderStatus
from app.schemas.dto import SearchRequest
from app.services.intelligence import CareerReportService
from app.services.job_search import JobSearchService
from app.services.personal_os import PersonalCareerOS
from app.services.agents import (
    CareerMemoryAgent,
    CareerStrategyAgent,
    CompanyResearchAgent,
    DuplicateDetectionAgent,
    InterviewPreparationAgent,
    JobDiscoveryAgent,
    LearningAgent,
    RecruiterAgent,
    ResumeIntelligenceAgent,
)
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.prepare_application_task", queue="intelligence")
def prepare_application_task(job_id: str, force: bool = False) -> dict[str, str]:
    db = SessionLocal()
    try:
        application = ApplicationPreparer(db).prepare(UUID(job_id), source="manual", force=force)
        return {"status": "ready", "application_id": str(application.id)}
    except Exception as exc:
        job = db.get(Job, UUID(job_id))
        if job and job.application:
            payload = dict(job.application.prepared_payload or {})
            payload["preparation_status"] = "failed"
            payload["preparation_error"] = str(exc)
            job.application.prepared_payload = payload
            db.commit()
        raise
    finally:
        db.close()


@celery_app.task
def discover_jobs() -> dict[str, int]:
    db = SessionLocal()
    try:
        return asyncio.run(JobSearchService(db).run(SearchRequest()))
    finally:
        db.close()


@celery_app.task
def job_discovery_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = JobDiscoveryAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def duplicate_detection_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = DuplicateDetectionAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def resume_intelligence_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = ResumeIntelligenceAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def company_research_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = CompanyResearchAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def recruiter_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = RecruiterAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def interview_preparation_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = InterviewPreparationAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def career_memory_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = CareerMemoryAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def learning_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = LearningAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def career_strategy_agent() -> dict[str, str | int]:
    db = SessionLocal()
    try:
        result = CareerStrategyAgent(db).run()
        return result.__dict__
    finally:
        db.close()


@celery_app.task
def run_morning_career_os() -> dict[str, int | str]:
    db = SessionLocal()
    try:
        search_result = asyncio.run(JobSearchService(db).run(SearchRequest()))
        briefing = PersonalCareerOS(db).morning_briefing(prepare_assets=True)
        DuplicateDetectionAgent(db).run()
        ResumeIntelligenceAgent(db).run()
        CompanyResearchAgent(db).run()
        RecruiterAgent(db).run()
        InterviewPreparationAgent(db).run()
        CareerMemoryAgent(db).run()
        LearningAgent(db).run()
        CareerStrategyAgent(db).run()
        return {
            "found": search_result["found"],
            "shortlisted": search_result["shortlisted"],
            "recommended": briefing.recommended_job.company if briefing.recommended_job else "none",
        }
    finally:
        db.close()


@celery_app.task
def self_improvement_agent() -> str:
    db = SessionLocal()
    try:
        memory = CareerMemory(
            memory_type="self_improvement",
            source="Self Improvement Agent",
            content="Weekly review: reduce user effort by preparing stronger evidence, prioritizing high-fit roles, and improving recruiter follow-up timing.",
            importance=9,
            metadata_json={"question": "How can HirePilot improve this user's chances?"},
        )
        db.add(memory)
        db.commit()
        return str(memory.id)
    finally:
        db.close()


@celery_app.task
def generate_weekly_report() -> str:
    db = SessionLocal()
    try:
        report = CareerReportService(db).weekly()
        return str(report.id)
    finally:
        db.close()


@celery_app.task
def send_due_reminders() -> int:
    db = SessionLocal()
    try:
        due = list(db.scalars(select(Reminder).where(Reminder.status == ReminderStatus.pending, Reminder.due_at <= datetime.utcnow())).all())
        for reminder in due:
            reminder.status = ReminderStatus.sent
        db.commit()
        return len(due)
    finally:
        db.close()
