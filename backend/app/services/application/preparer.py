from pathlib import Path
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import Application, ApplicationStatus, AssetType, GeneratedAsset, Job, PersonalProfile
from app.services.ai_writer import AIWriter
from app.services.application.safety import ApplicationSafetyGate
from app.services.resume_renderer import ResumeRenderer


class ApplicationPreparer:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.ai = AIWriter()
        self.renderer = ResumeRenderer()
        self.safety = ApplicationSafetyGate()

    def prepare(self, job_id: UUID, *, source: str = "manual", force: bool = False) -> Application:
        job = self.db.get(Job, job_id)
        if not job:
            raise ValueError("Job not found")

        application = job.application
        payload = (application.prepared_payload or {}) if application else {}
        if (
            application
            and application.resume_version_id
            and application.cover_letter_id
            and not force
            and payload.get("preparation_source") == source
        ):
            return application

        if force and application:
            self._clear_prepared_assets(job)

        base_resume = self._read_base_resume_text()
        resume_markdown, keywords = self.ai.generate_resume_markdown(job, base_resume)
        resume_pdf = self.renderer.markdown_to_pdf(resume_markdown, job.id)
        cover_letter = self.ai.generate_cover_letter(job, base_resume)
        messages = self.ai.generate_recruiter_messages(job, base_resume)

        resume_asset = self._asset(job, AssetType.resume, f"{job.company} - {job.role} Resume", resume_markdown, resume_pdf, keywords)
        cover_asset = self._asset(job, AssetType.cover_letter, f"{job.company} - {job.role} Cover Letter", cover_letter, None, keywords)
        for asset_type, content in messages.items():
            label = {
                "linkedin_connection": "LinkedIn Connection Note",
                "recruiter_dm": "Recruiter DM",
                "referral_request": "Referral Request",
                "hiring_manager_email": "Hiring Manager Email",
            }.get(asset_type, asset_type)
            self._asset(job, AssetType(asset_type), f"{job.company} — {label}", content, None, keywords)

        application = job.application or Application(job_id=job.id)
        application.status = ApplicationStatus.pending_review
        application.resume_version_id = resume_asset.id
        application.cover_letter_id = cover_asset.id
        application.requires_manual_approval = True
        application.prepared_payload = {
            "safety": self.safety.evaluate(application).reason,
            "next_step": "Review generated assets and approve before any submission.",
            "preparation_status": "ready",
            "preparation_source": source,
        }
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def _clear_prepared_assets(self, job: Job) -> None:
        if job.application:
            job.application.resume_version_id = None
            job.application.cover_letter_id = None
            job.application.status = ApplicationStatus.saved
            job.application.prepared_payload = {}
            self.db.flush()
        self.db.execute(delete(GeneratedAsset).where(GeneratedAsset.job_id == job.id))
        self.db.commit()
        self.db.refresh(job)

    def _asset(self, job: Job, asset_type: AssetType, title: str, content: str, file_path: str | None, keywords: list[str]) -> GeneratedAsset:
        asset = GeneratedAsset(job_id=job.id, asset_type=asset_type, title=title, content=content, file_path=file_path, keywords=keywords)
        self.db.add(asset)
        self.db.commit()
        self.db.refresh(asset)
        return asset

    def _read_base_resume_text(self) -> str:
        profile = self.db.scalar(select(PersonalProfile).limit(1))
        if profile and profile.resume_text:
            return profile.resume_text
        path = Path(get_settings().resume_source_path)
        if path.exists() and path.suffix.lower() in {".txt", ".md"}:
            return path.read_text(encoding="utf-8")
        return "No uploaded resume is available yet. Upload and confirm a resume before preparing applications."
