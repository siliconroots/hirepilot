import shutil
import uuid
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.core.config import get_settings
from app.models.entities import Application, ApplicationStatus, CareerGraphEdge, CareerGraphNode, GeneratedAsset, Job, Reminder, ResumeDocument
from app.schemas.dto import (
    ApplicationRead,
    ApplicationUpdate,
    AssetRead,
    CompanyIntelligenceRead,
    CompanyOverviewRead,
    DashboardStats,
    InterviewPrepRead,
    JobRead,
    LinkedInAuditRead,
    LinkedInAuditRequest,
    CareerMemoryCreate,
    CareerMemoryRead,
    MorningBriefing,
    ParsedResumeRead,
    PersonalProfileRead,
    PersonalProfileUpdate,
    ProfileConfirmationRequest,
    RecruiterMessageRequest,
    RecruiterMessageSummary,
    ReminderCreate,
    ReminderRead,
    SalaryAnalysisRead,
    SearchRequest,
    SkillGapRead,
    WeeklyReportRead,
)
from app.services.ai_writer import AIWriter
from app.services.application.preparer import ApplicationPreparer
from app.services.application.safety import ApplicationSafetyGate, SubmissionBlockedError
from app.services.intelligence import (
    CareerReportService,
    CompanyIntelligenceService,
    InterviewPreparationService,
    LinkedInOptimizer,
    ResumeIntelligenceService,
    SalaryAnalyzer,
)
from app.services.company_overview import CompanyOverviewService
from app.services.location_catalog import catalog_response
from app.services.location_filters import JobLocationFilters, job_matches_filters, sanitize_cities
from app.services.profile_preferences import enrich_profile_read, merge_location_prefs_into_parsed
from app.services.job_sources.registry import configured_job_sources, source_label
from app.services.personal_os import PersonalCareerOS
from app.services.resume_parser import ResumeParser
from app.workers.tasks import discover_jobs, prepare_application_task

router = APIRouter()


def _application_has_placeholder(db: Session, application: Application | None) -> bool:
    if not application or not application.resume_version_id:
        return False
    resume = db.get(GeneratedAsset, application.resume_version_id)
    return AIWriter.is_placeholder(resume.content if resume else None)


def serialize_job(job: Job, db: Session) -> JobRead:
    read = JobRead.model_validate(job)
    application = job.application
    payload = (application.prepared_payload or {}) if application else {}
    is_manual = payload.get("preparation_source") == "manual"
    has_placeholder = _application_has_placeholder(db, application)
    read.application_status = application.status.value if application else None
    read.application_has_placeholder = has_placeholder
    read.is_application_prepared = bool(
        application
        and application.resume_version_id
        and application.cover_letter_id
        and is_manual
        and not has_placeholder
    )
    read.is_application_preparing = bool(
        application
        and not read.is_application_prepared
        and not has_placeholder
        and payload.get("preparation_status") == "queued"
        and is_manual
    )
    return read


@router.post("/onboarding/resume", response_model=ParsedResumeRead)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)) -> ParsedResumeRead:
    settings = get_settings()
    upload_dir = Path(settings.uploads_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "resume.txt").suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt", ".md", ".markdown"}:
        raise HTTPException(status_code=400, detail="Upload PDF, DOCX, TXT, or Markdown.")
    filename = f"{uuid.uuid4()}{suffix}"
    destination = upload_dir / filename
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    try:
        parsed = ResumeParser().parse_file(destination)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    document = ResumeDocument(
        filename=file.filename or filename,
        file_path=str(destination),
        content_type=file.content_type,
        parsed_text=parsed["text"],
        parsed_profile=parsed["profile"],
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return ParsedResumeRead(
        resume_id=document.id,
        filename=document.filename,
        parsed_text_preview=document.parsed_text[:1200],
        profile=document.parsed_profile,
        graph=parsed["graph"],
    )


@router.post("/onboarding/confirm", response_model=PersonalProfileRead)
def confirm_profile(payload: ProfileConfirmationRequest, db: Session = Depends(get_db)):
    os = PersonalCareerOS(db)
    profile = os.get_or_create_profile()
    resume_text = profile.resume_text
    payload_data = payload.model_dump(mode="json", exclude={"resume_id"})
    parsed_profile = payload_data
    if payload.resume_id:
        document = db.get(ResumeDocument, payload.resume_id)
        if not document:
            raise HTTPException(status_code=404, detail="Resume document not found")
        resume_text = document.parsed_text
        parsed_profile = merge_location_prefs_into_parsed(document.parsed_profile | payload_data, payload_data)
        rebuild_graph(db, document.parsed_profile, ResumeParser().build_graph(document.parsed_profile))
    else:
        parsed_profile = merge_location_prefs_into_parsed(payload_data, payload_data)
    preferred_cities = payload.preferred_cities or payload.preferred_locations or []
    update = PersonalProfileUpdate(
        name=payload.name,
        professional_title=payload.professional_title,
        summary=payload.summary,
        years_experience=payload.years_experience,
        target_roles=payload.target_roles,
        resume_text=resume_text,
        skills=payload.skills,
        preferred_locations=preferred_cities or payload.preferred_locations,
        preferred_companies=payload.preferred_companies,
        preferred_skills=payload.preferred_skills or payload.skills,
        preferred_tech_stack=payload.preferred_skills or payload.skills,
        preferred_work_mode=payload.preferred_work_mode,
        expected_ctc_lpa=payload.expected_ctc_lpa,
        target_ctc_lpa=payload.target_ctc_lpa,
        parsed_profile=parsed_profile,
        confirmed=True,
    )
    profile = PersonalCareerOS(db).update_profile(update)
    try:
        discover_jobs.delay()
    except Exception:
        pass
    return enrich_profile_read(profile)


def rebuild_graph(db: Session, profile: dict, graph: dict[str, list[dict]]) -> None:
    db.query(CareerGraphEdge).delete()
    db.query(CareerGraphNode).delete()
    node_ids: dict[str, UUID] = {}
    for node in graph.get("nodes", []):
        graph_node = CareerGraphNode(
            node_type=node.get("type", "unknown"),
            label=node.get("label", "Unknown"),
            evidence=node.get("evidence", []),
            metadata_json={"profile_name": profile.get("name")},
        )
        db.add(graph_node)
        db.flush()
        node_ids[graph_node.label] = graph_node.id
    owner = CareerGraphNode(node_type="profile", label=profile.get("name") or "HirePilot User", evidence=["Uploaded resume"])
    db.add(owner)
    db.flush()
    for node in graph.get("nodes", []):
        target_id = node_ids.get(node.get("label"))
        if target_id:
            db.add(CareerGraphEdge(source_node_id=owner.id, target_node_id=target_id, relationship=f"has_{node.get('type', 'node')}"))
    db.commit()


@router.get("/assistant/morning", response_model=MorningBriefing)
def morning_briefing(db: Session = Depends(get_db)):
    return PersonalCareerOS(db).morning_briefing()


@router.get("/profile", response_model=PersonalProfileRead)
def get_profile(db: Session = Depends(get_db)):
    return enrich_profile_read(PersonalCareerOS(db).get_or_create_profile())


@router.patch("/profile", response_model=PersonalProfileRead)
def update_profile(payload: PersonalProfileUpdate, db: Session = Depends(get_db)):
    os = PersonalCareerOS(db)
    profile = os.get_or_create_profile()
    data = payload.model_dump(exclude_unset=True)
    location_fields = {
        key: data.pop(key)
        for key in (
            "home_country",
            "preferred_countries",
            "preferred_cities",
            "remote_only",
            "include_global_remote",
            "search_keywords",
            "suggested_search_keywords",
        )
        if key in data
    }
    if location_fields.get("preferred_cities"):
        data["preferred_locations"] = location_fields["preferred_cities"]
    if location_fields:
        data["parsed_profile"] = merge_location_prefs_into_parsed(profile.parsed_profile or {}, location_fields)
    return enrich_profile_read(os.update_profile(PersonalProfileUpdate(**data)))


@router.post("/memory", response_model=CareerMemoryRead)
def add_memory(payload: CareerMemoryCreate, db: Session = Depends(get_db)):
    return PersonalCareerOS(db).add_memory(payload)


@router.post("/assistant/recruiter-message", response_model=RecruiterMessageSummary)
def recruiter_message(payload: RecruiterMessageRequest, db: Session = Depends(get_db)):
    return PersonalCareerOS(db).summarize_recruiter_message(payload)


@router.post("/search")
async def search_jobs(request: SearchRequest = SearchRequest(), db: Session = Depends(get_db)) -> dict[str, int | str]:
    try:
        discover_jobs.delay()
        return {"found": 0, "shortlisted": 0, "status": "queued"}
    except Exception:
        return await JobSearchService(db).run(request)


@router.get("/search/sources")
def list_search_sources(db: Session = Depends(get_db)) -> dict[str, list[dict[str, str | int]]]:
    source_counts = dict(db.execute(select(Job.source, func.count()).group_by(Job.source)).all())
    configured = configured_job_sources()
    return {
        "configured_sources": configured,
        "job_source_stats": [
            {
                **item,
                "job_count": int(source_counts.get(item["id"], 0)),
            }
            for item in configured
        ],
    }


@router.get("/locations/catalog")
def location_catalog() -> dict:
    return catalog_response()


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(
    shortlisted: bool | None = None,
    home_country: str | None = None,
    countries: list[str] = Query(default=[]),
    cities: list[str] = Query(default=[]),
    work_modes: list[str] = Query(default=[]),
    remote_only: bool = False,
    include_global_remote: bool = True,
    apply_location_filters: bool = False,
    db: Session = Depends(get_db),
) -> list[Job]:
    stmt = select(Job).options(joinedload(Job.application)).order_by(Job.match_score.desc(), Job.date_found.desc())
    if shortlisted is not None:
        stmt = stmt.where(Job.is_shortlisted == shortlisted)
    jobs = list(db.scalars(stmt).unique().all())

    if not apply_location_filters and not (countries or cities or home_country or work_modes or remote_only):
        return [serialize_job(job, db) for job in jobs]

    profile = PersonalCareerOS(db).get_or_create_profile()
    prefs = profile.parsed_profile or {}
    filters = JobLocationFilters(
        home_country=home_country or prefs.get("home_country"),
        countries=tuple(countries or prefs.get("preferred_countries") or []),
        cities=sanitize_cities(
            tuple(cities or prefs.get("preferred_cities") or profile.preferred_locations or []),
            tuple(countries or prefs.get("preferred_countries") or []),
        ),
        work_modes=tuple(work_modes or profile.preferred_work_mode or []),
        remote_only=remote_only or bool(prefs.get("remote_only", False)),
        include_global_remote=include_global_remote if countries or cities or home_country else bool(prefs.get("include_global_remote", True)),
    )
    if filters.home_country or filters.countries or filters.cities or filters.work_modes or filters.remote_only:
        jobs = [job for job in jobs if job_matches_filters(job, filters)]
    return [serialize_job(job, db) for job in jobs]


@router.post("/jobs/{job_id}/prepare")
def prepare_application(job_id: UUID, db: Session = Depends(get_db)) -> dict[str, str | ApplicationRead]:
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    application = job.application
    payload = dict(application.prepared_payload or {}) if application else {}
    force = False

    if application and application.resume_version_id and application.cover_letter_id:
        if payload.get("preparation_source") == "manual" and not _application_has_placeholder(db, application):
            return {"status": "ready", "application": ApplicationRead.model_validate(application)}
        force = True

    if payload.get("preparation_status") == "queued" and payload.get("preparation_source") == "manual":
        return {"status": "queued", "job_id": str(job_id)}
    if payload.get("preparation_status") == "failed":
        payload = {}

    application = application or Application(job_id=job.id, status=ApplicationStatus.saved)
    application.prepared_payload = {**payload, "preparation_status": "queued", "preparation_source": "manual"}
    db.add(application)
    db.commit()
    prepare_application_task.delay(str(job_id), force)
    return {"status": "queued", "job_id": str(job_id)}


@router.get("/jobs/{job_id}/application", response_model=ApplicationRead)
def get_job_application(job_id: UUID, db: Session = Depends(get_db)) -> Application:
    job = db.get(Job, job_id)
    if not job or not job.application:
        raise HTTPException(status_code=404, detail="Application not found")
    return job.application


@router.get("/applications", response_model=list[ApplicationRead])
def list_applications(db: Session = Depends(get_db)) -> list[Application]:
    return list(db.scalars(select(Application).order_by(Application.updated_at.desc())).all())


@router.post("/applications/reset-prepared")
def reset_prepared_applications(db: Session = Depends(get_db)) -> dict[str, int]:
    """Clear all prepared application packs so the user can start fresh."""
    db.execute(
        update(Application).values(
            resume_version_id=None,
            cover_letter_id=None,
            prepared_payload={},
            status=ApplicationStatus.saved,
        )
    )
    deleted_assets = db.scalar(select(func.count()).select_from(GeneratedAsset)) or 0
    db.execute(delete(GeneratedAsset))
    deleted_apps = db.scalar(select(func.count()).select_from(Application)) or 0
    db.execute(delete(Application))
    db.commit()
    return {"applications_removed": deleted_apps, "assets_removed": deleted_assets}


@router.patch("/applications/{application_id}", response_model=ApplicationRead)
def update_application(application_id: UUID, payload: ApplicationUpdate, db: Session = Depends(get_db)) -> Application:
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, key, value)
    db.commit()
    db.refresh(application)
    return application


@router.post("/applications/{application_id}/submit")
def submit_application(application_id: UUID, db: Session = Depends(get_db)) -> dict[str, str]:
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    try:
        ApplicationSafetyGate().assert_can_submit(application)
    except SubmissionBlockedError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    application.status = ApplicationStatus.submitted
    db.commit()
    return {"status": "submitted", "note": "Submission was explicitly approved and configuration allowed it."}


@router.get("/assets", response_model=list[AssetRead])
def list_assets(job_id: UUID | None = None, db: Session = Depends(get_db)) -> list[GeneratedAsset]:
    stmt = select(GeneratedAsset).order_by(GeneratedAsset.created_at.desc())
    if job_id:
        stmt = stmt.where(GeneratedAsset.job_id == job_id)
    return list(db.scalars(stmt).all())


@router.get("/assets/{asset_id}/download")
def download_asset(asset_id: UUID, db: Session = Depends(get_db)):
    asset = db.get(GeneratedAsset, asset_id)
    if not asset or not asset.file_path:
        raise HTTPException(status_code=404, detail="Download not available for this asset")
    path = Path(asset.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")
    return FileResponse(path, filename=path.name, media_type="application/pdf")


@router.get("/dashboard/stats", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)) -> DashboardStats:
    def count(status: ApplicationStatus) -> int:
        return db.scalar(select(func.count()).select_from(Application).where(Application.status == status)) or 0

    return DashboardStats(
        applied=count(ApplicationStatus.submitted),
        interview=count(ApplicationStatus.interview),
        rejected=count(ApplicationStatus.rejected),
        offer=count(ApplicationStatus.offer),
        wishlist=count(ApplicationStatus.wishlist),
        saved_jobs=db.scalar(select(func.count()).select_from(Job)) or 0,
        average_match_score=float(db.scalar(select(func.coalesce(func.avg(Job.match_score), 0))) or 0),
        jobs_found_today=db.scalar(select(func.count()).select_from(Job)) or 0,
        applications_this_week=db.scalar(select(func.count()).select_from(Application)) or 0,
        interview_ratio=float((count(ApplicationStatus.interview) / max(1, db.scalar(select(func.count()).select_from(Application)) or 1)) * 100),
        salary_pipeline_lpa=float(db.scalar(select(func.coalesce(func.sum(Job.salary_min_lpa), 0))) or 0),
    )


@router.get("/jobs/{job_id}/company-overview", response_model=CompanyOverviewRead)
def get_company_overview(job_id: UUID, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    overview = CompanyOverviewService().build(job.company, job)
    return CompanyOverviewRead(
        company=overview.company,
        summary=overview.summary,
        employee_experience=overview.employee_experience,
        salary_insights=overview.salary_insights,
        work_life_notes=overview.work_life_notes,
        glassdoor_rating=overview.glassdoor_rating,
        review_links=[
            {"source": link.source, "label": link.label, "url": link.url, "category": link.category}
            for link in overview.review_links
        ],
        job_salary_note=overview.job_salary_note,
        data_sources=overview.data_sources,
    )


@router.post("/jobs/{job_id}/company-intelligence", response_model=CompanyIntelligenceRead)
def company_intelligence(job_id: UUID, db: Session = Depends(get_db)):
    try:
        return CompanyIntelligenceService(db).generate(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/resume-intelligence", response_model=SkillGapRead)
def resume_intelligence(job_id: UUID, db: Session = Depends(get_db)):
    try:
        return ResumeIntelligenceService(db).analyze(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/interview-prep", response_model=InterviewPrepRead)
def interview_prep(job_id: UUID, db: Session = Depends(get_db)):
    try:
        return InterviewPreparationService(db).generate(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/salary-analysis", response_model=SalaryAnalysisRead)
def salary_analysis(job_id: UUID, db: Session = Depends(get_db)):
    return SalaryAnalyzer(db).analyze(job_id)


@router.post("/linkedin/audit", response_model=LinkedInAuditRead)
def linkedin_audit(payload: LinkedInAuditRequest, db: Session = Depends(get_db)):
    return LinkedInOptimizer(db).audit(payload.profile_url, payload.profile_text)


@router.post("/reminders", response_model=ReminderRead)
def create_reminder(payload: ReminderCreate, db: Session = Depends(get_db)):
    reminder = Reminder(**payload.model_dump())
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder


@router.get("/reminders", response_model=list[ReminderRead])
def list_reminders(db: Session = Depends(get_db)):
    return list(db.scalars(select(Reminder).order_by(Reminder.due_at.asc())).all())


@router.post("/reports/weekly", response_model=WeeklyReportRead)
def weekly_report(db: Session = Depends(get_db)):
    return CareerReportService(db).weekly()
