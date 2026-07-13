import enum
import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class ApplicationStatus(str, enum.Enum):
    wishlist = "wishlist"
    saved = "saved"
    shortlisted = "shortlisted"
    prepared = "prepared"
    pending_review = "pending_review"
    approved_to_submit = "approved_to_submit"
    submitted = "submitted"
    hr_round = "hr_round"
    technical_round = "technical_round"
    manager_round = "manager_round"
    interview = "interview"
    rejected = "rejected"
    ghosted = "ghosted"
    offer = "offer"
    joined = "joined"


class AssetType(str, enum.Enum):
    resume = "resume"
    cover_letter = "cover_letter"
    linkedin_connection = "linkedin_connection"
    recruiter_dm = "recruiter_dm"
    referral_request = "referral_request"
    hiring_manager_email = "hiring_manager_email"
    interview_prep = "interview_prep"


class ReminderChannel(str, enum.Enum):
    email = "email"
    slack = "slack"
    discord = "discord"
    telegram = "telegram"
    desktop = "desktop"


class ReminderStatus(str, enum.Enum):
    pending = "pending"
    sent = "sent"
    cancelled = "cancelled"


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_jobs_source_external_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source: Mapped[str] = mapped_column(String(80), index=True)
    external_id: Mapped[str] = mapped_column(String(255), index=True)
    company: Mapped[str] = mapped_column(String(255), index=True)
    role: Mapped[str] = mapped_column(String(255), index=True)
    location: Mapped[str | None] = mapped_column(String(255))
    salary_min_lpa: Mapped[float | None] = mapped_column(Float)
    salary_max_lpa: Mapped[float | None] = mapped_column(Float)
    url: Mapped[str] = mapped_column(Text)
    official_apply_url: Mapped[str | None] = mapped_column(Text)
    official_career_page: Mapped[str | None] = mapped_column(Text)
    source_priority: Mapped[int] = mapped_column(Integer, default=3)
    ats_platform: Mapped[str | None] = mapped_column(String(80))
    work_mode: Mapped[str | None] = mapped_column(String(80))
    visa_support: Mapped[bool] = mapped_column(Boolean, default=False)
    relocation_support: Mapped[bool] = mapped_column(Boolean, default=False)
    international_hiring: Mapped[bool] = mapped_column(Boolean, default=False)
    remote_from_india: Mapped[bool] = mapped_column(Boolean, default=False)
    eligibility_status: Mapped[str] = mapped_column(String(255), default="Eligible for review")
    application_deadline: Mapped[date | None] = mapped_column(Date)
    expected_salary_lpa: Mapped[float | None] = mapped_column(Float)
    interview_probability: Mapped[int] = mapped_column(Integer, default=0)
    duplicate_key: Mapped[str | None] = mapped_column(String(500), index=True)
    description: Mapped[str] = mapped_column(Text)
    match_score: Mapped[int] = mapped_column(Integer, default=0, index=True)
    technical_match: Mapped[int] = mapped_column(Integer, default=0)
    salary_match: Mapped[int] = mapped_column(Integer, default=0)
    location_match: Mapped[int] = mapped_column(Integer, default=0)
    career_growth: Mapped[int] = mapped_column(Integer, default=0)
    technology_match: Mapped[int] = mapped_column(Integer, default=0)
    company_reputation: Mapped[int] = mapped_column(Integer, default=0)
    work_life_balance: Mapped[int] = mapped_column(Integer, default=0)
    remote_score: Mapped[int] = mapped_column(Integer, default=0)
    learning_opportunity: Mapped[int] = mapped_column(Integer, default=0)
    score_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    is_exceptional_company: Mapped[bool] = mapped_column(Boolean, default=False)
    is_shortlisted: Mapped[bool] = mapped_column(Boolean, default=False)
    date_found: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    application: Mapped["Application | None"] = relationship(back_populates="job")


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"), unique=True)
    status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), default=ApplicationStatus.saved)
    resume_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("generated_assets.id"))
    cover_letter_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("generated_assets.id"))
    recruiter_contact: Mapped[str | None] = mapped_column(String(255))
    interview_stage: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    feedback: Mapped[str | None] = mapped_column(Text)
    offer_details: Mapped[dict] = mapped_column(JSON, default=dict)
    follow_up_date: Mapped[date | None] = mapped_column(Date)
    prepared_payload: Mapped[dict] = mapped_column(JSON, default=dict)
    requires_manual_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    job: Mapped[Job] = relationship(back_populates="application")


class GeneratedAsset(Base):
    __tablename__ = "generated_assets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("jobs.id"))
    asset_type: Mapped[AssetType] = mapped_column(Enum(AssetType))
    version: Mapped[int] = mapped_column(Integer, default=1)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    file_path: Mapped[str | None] = mapped_column(Text)
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SearchRun(Base):
    __tablename__ = "search_runs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    query: Mapped[dict] = mapped_column(JSON)
    jobs_found: Mapped[int] = mapped_column(Integer, default=0)
    jobs_shortlisted: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)


class CompanyIntelligenceReport(Base):
    __tablename__ = "company_intelligence_reports"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company: Mapped[str] = mapped_column(String(255), index=True)
    job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("jobs.id"))
    overview: Mapped[str] = mapped_column(Text)
    funding: Mapped[str | None] = mapped_column(Text)
    engineering_size: Mapped[str | None] = mapped_column(String(255))
    tech_stack: Mapped[list] = mapped_column(JSON, default=list)
    interview_process: Mapped[str | None] = mapped_column(Text)
    recent_news: Mapped[list] = mapped_column(JSON, default=list)
    glassdoor_rating: Mapped[float | None] = mapped_column(Float)
    blind_summary: Mapped[str | None] = mapped_column(Text)
    engineering_blogs: Mapped[list] = mapped_column(JSON, default=list)
    github: Mapped[str | None] = mapped_column(Text)
    hiring_trends: Mapped[str | None] = mapped_column(Text)
    salary_range: Mapped[str | None] = mapped_column(String(255))
    growth: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    missing_keywords: Mapped[list] = mapped_column(JSON, default=list)
    matched_keywords: Mapped[list] = mapped_column(JSON, default=list)
    improvement_suggestions: Mapped[list] = mapped_column(JSON, default=list)
    ats_score: Mapped[int] = mapped_column(Integer, default=0)
    recruiter_score: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class InterviewPrepPack(Base):
    __tablename__ = "interview_prep_packs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    aws_questions: Mapped[list] = mapped_column(JSON, default=list)
    terraform_questions: Mapped[list] = mapped_column(JSON, default=list)
    linux_questions: Mapped[list] = mapped_column(JSON, default=list)
    kubernetes_questions: Mapped[list] = mapped_column(JSON, default=list)
    cicd_questions: Mapped[list] = mapped_column(JSON, default=list)
    behavioral_questions: Mapped[list] = mapped_column(JSON, default=list)
    leadership_questions: Mapped[list] = mapped_column(JSON, default=list)
    troubleshooting_scenarios: Mapped[list] = mapped_column(JSON, default=list)
    star_answers: Mapped[list] = mapped_column(JSON, default=list)
    mock_interview_plan: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SalaryAnalysis(Base):
    __tablename__ = "salary_analyses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("jobs.id"))
    market_salary_lpa: Mapped[float | None] = mapped_column(Float)
    expected_salary_lpa: Mapped[float | None] = mapped_column(Float)
    negotiation_strategy: Mapped[str] = mapped_column(Text)
    offer_comparison: Mapped[dict] = mapped_column(JSON, default=dict)
    counter_offer: Mapped[str | None] = mapped_column(Text)
    tax_estimation: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class LinkedInProfileAudit(Base):
    __tablename__ = "linkedin_profile_audits"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    profile_url: Mapped[str | None] = mapped_column(Text)
    headline: Mapped[str] = mapped_column(Text)
    about: Mapped[str] = mapped_column(Text)
    experience: Mapped[list] = mapped_column(JSON, default=list)
    skills: Mapped[list] = mapped_column(JSON, default=list)
    featured: Mapped[list] = mapped_column(JSON, default=list)
    posts: Mapped[list] = mapped_column(JSON, default=list)
    banner: Mapped[str | None] = mapped_column(Text)
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Reminder(Base):
    __tablename__ = "reminders"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    application_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("applications.id"))
    title: Mapped[str] = mapped_column(String(255))
    due_at: Mapped[datetime] = mapped_column(DateTime)
    channel: Mapped[ReminderChannel] = mapped_column(Enum(ReminderChannel), default=ReminderChannel.email)
    status: Mapped[ReminderStatus] = mapped_column(Enum(ReminderStatus), default=ReminderStatus.pending)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class WeeklyCareerReport(Base):
    __tablename__ = "weekly_career_reports"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    week_start: Mapped[date] = mapped_column(Date, index=True)
    week_end: Mapped[date] = mapped_column(Date)
    jobs_found: Mapped[int] = mapped_column(Integer, default=0)
    applications_prepared: Mapped[int] = mapped_column(Integer, default=0)
    applications_submitted: Mapped[int] = mapped_column(Integer, default=0)
    interviews: Mapped[int] = mapped_column(Integer, default=0)
    rejected_reasons: Mapped[list] = mapped_column(JSON, default=list)
    trending_skills: Mapped[list] = mapped_column(JSON, default=list)
    resume_feedback: Mapped[list] = mapped_column(JSON, default=list)
    recommended_actions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ResumeDocument(Base):
    __tablename__ = "resume_documents"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(Text)
    content_type: Mapped[str | None] = mapped_column(String(120))
    parsed_text: Mapped[str] = mapped_column(Text)
    parsed_profile: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(80), default="parsed")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PersonalProfile(Base):
    __tablename__ = "personal_profile"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), default="HirePilot User")
    professional_title: Mapped[str | None] = mapped_column(String(255))
    summary: Mapped[str | None] = mapped_column(Text)
    years_experience: Mapped[float | None] = mapped_column(Float)
    target_roles: Mapped[list] = mapped_column(JSON, default=list)
    industries: Mapped[list] = mapped_column(JSON, default=list)
    seniority: Mapped[str | None] = mapped_column(String(120))
    resume_text: Mapped[str] = mapped_column(Text)
    linkedin_profile: Mapped[str | None] = mapped_column(Text)
    github_profile: Mapped[str | None] = mapped_column(Text)
    skills: Mapped[list] = mapped_column(JSON, default=list)
    preferred_locations: Mapped[list] = mapped_column(JSON, default=list)
    preferred_companies: Mapped[list] = mapped_column(JSON, default=list)
    preferred_tech_stack: Mapped[list] = mapped_column(JSON, default=list)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list)
    parsed_profile: Mapped[dict] = mapped_column(JSON, default=dict)
    confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    preferred_work_mode: Mapped[list] = mapped_column(JSON, default=list)
    current_ctc_lpa: Mapped[float | None] = mapped_column(Float)
    expected_ctc_lpa: Mapped[float | None] = mapped_column(Float)
    target_ctc_lpa: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CareerGraphNode(Base):
    __tablename__ = "career_graph_nodes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    node_type: Mapped[str] = mapped_column(String(80), index=True)
    label: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CareerGraphEdge(Base):
    __tablename__ = "career_graph_edges"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source_node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("career_graph_nodes.id"))
    target_node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("career_graph_nodes.id"))
    relationship: Mapped[str] = mapped_column(String(120), index=True)
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CareerMemory(Base):
    __tablename__ = "career_memories"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    memory_type: Mapped[str] = mapped_column(String(80), index=True)
    source: Mapped[str] = mapped_column(String(120))
    content: Mapped[str] = mapped_column(Text)
    importance: Mapped[int] = mapped_column(Integer, default=5)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RecruiterConversation(Base):
    __tablename__ = "recruiter_conversations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    application_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("applications.id"))
    recruiter_name: Mapped[str | None] = mapped_column(String(255))
    company: Mapped[str | None] = mapped_column(String(255))
    channel: Mapped[str] = mapped_column(String(80), default="linkedin")
    transcript: Mapped[str] = mapped_column(Text)
    sentiment: Mapped[str | None] = mapped_column(String(80))
    next_action: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class InterviewHistory(Base):
    __tablename__ = "interview_history"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    application_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("applications.id"))
    company: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(255))
    round_name: Mapped[str] = mapped_column(String(255))
    feedback: Mapped[str | None] = mapped_column(Text)
    questions: Mapped[list] = mapped_column(JSON, default=list)
    outcome: Mapped[str | None] = mapped_column(String(120))
    lessons: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ResumePerformance(Base):
    __tablename__ = "resume_performance"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    resume_asset_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("generated_assets.id"))
    job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("jobs.id"))
    ats_score: Mapped[int] = mapped_column(Integer, default=0)
    recruiter_score: Mapped[int] = mapped_column(Integer, default=0)
    resulted_in_interview: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
