from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models.entities import ApplicationStatus, ReminderChannel


class SearchRequest(BaseModel):
    locations: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    min_salary_lpa: int = 0
    shortlist_threshold: int = 80
    home_country: str | None = None
    preferred_countries: list[str] = Field(default_factory=list)
    preferred_cities: list[str] = Field(default_factory=list)
    work_modes: list[str] = Field(default_factory=list)
    remote_only: bool = False
    include_global_remote: bool = True


class JobCreate(BaseModel):
    source: str
    external_id: str
    company: str
    role: str
    location: str | None = None
    salary_min_lpa: float | None = None
    salary_max_lpa: float | None = None
    url: HttpUrl
    description: str
    official_apply_url: str | None = None
    official_career_page: str | None = None
    source_priority: int = 3
    ats_platform: str | None = None
    work_mode: str | None = None
    visa_support: bool = False
    relocation_support: bool = False
    international_hiring: bool = False
    remote_from_india: bool = False
    eligibility_status: str = "Eligible for review"
    application_deadline: date | None = None
    expected_salary_lpa: float | None = None
    interview_probability: int = 0
    duplicate_key: str | None = None


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source: str
    company: str
    role: str
    location: str | None
    salary_min_lpa: float | None
    salary_max_lpa: float | None
    url: str
    official_apply_url: str | None
    official_career_page: str | None
    source_priority: int
    ats_platform: str | None
    work_mode: str | None
    visa_support: bool
    relocation_support: bool
    international_hiring: bool
    remote_from_india: bool
    eligibility_status: str
    application_deadline: date | None
    expected_salary_lpa: float | None
    interview_probability: int
    match_score: int
    technical_match: int
    salary_match: int
    location_match: int
    career_growth: int
    technology_match: int
    company_reputation: int
    work_life_balance: int
    remote_score: int
    learning_opportunity: int
    is_shortlisted: bool
    date_found: datetime
    application_status: str | None = None
    is_application_prepared: bool = False
    is_application_preparing: bool = False
    application_has_placeholder: bool = False


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    status: ApplicationStatus
    recruiter_contact: str | None
    interview_stage: str | None
    notes: str | None
    feedback: str | None
    offer_details: dict
    follow_up_date: date | None
    prepared_payload: dict = Field(default_factory=dict)


class ApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    recruiter_contact: str | None = None
    interview_stage: str | None = None
    notes: str | None = None
    feedback: str | None = None
    offer_details: dict | None = None
    follow_up_date: date | None = None


class AssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    asset_type: str
    title: str
    content: str
    file_path: str | None
    keywords: list[str]
    created_at: datetime


class DashboardStats(BaseModel):
    applied: int
    interview: int
    rejected: int
    offer: int
    wishlist: int
    saved_jobs: int
    average_match_score: float
    jobs_found_today: int = 0
    applications_this_week: int = 0
    interview_ratio: float = 0
    salary_pipeline_lpa: float = 0


class CompanyReviewLink(BaseModel):
    source: str
    label: str
    url: str
    category: str


class CompanyOverviewRead(BaseModel):
    company: str
    summary: str | None = None
    employee_experience: str | None = None
    salary_insights: str | None = None
    work_life_notes: str | None = None
    glassdoor_rating: float | None = None
    review_links: list[CompanyReviewLink] = Field(default_factory=list)
    job_salary_note: str | None = None
    data_sources: list[str] = Field(default_factory=list)


class CompanyIntelligenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company: str
    overview: str
    funding: str | None
    engineering_size: str | None
    tech_stack: list[str]
    interview_process: str | None
    recent_news: list[str]
    glassdoor_rating: float | None
    blind_summary: str | None
    engineering_blogs: list[str]
    github: str | None
    hiring_trends: str | None
    salary_range: str | None
    growth: str | None


class SkillGapRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    missing_keywords: list[str]
    matched_keywords: list[str]
    improvement_suggestions: list[str]
    ats_score: int
    recruiter_score: int


class InterviewPrepRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    aws_questions: list[str]
    terraform_questions: list[str]
    linux_questions: list[str]
    kubernetes_questions: list[str]
    cicd_questions: list[str]
    behavioral_questions: list[str]
    leadership_questions: list[str]
    troubleshooting_scenarios: list[str]
    star_answers: list[str]
    mock_interview_plan: str


class SalaryAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    market_salary_lpa: float | None
    expected_salary_lpa: float | None
    negotiation_strategy: str
    offer_comparison: dict
    counter_offer: str | None
    tax_estimation: dict


class LinkedInAuditRequest(BaseModel):
    profile_url: str | None = None
    profile_text: str = ""


class LinkedInAuditRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    profile_url: str | None
    headline: str
    about: str
    experience: list[str]
    skills: list[str]
    featured: list[str]
    posts: list[str]
    banner: str | None
    keywords: list[str]


class ReminderCreate(BaseModel):
    application_id: UUID | None = None
    title: str
    due_at: datetime
    channel: ReminderChannel = ReminderChannel.email
    payload: dict = Field(default_factory=dict)


class ReminderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID | None
    title: str
    due_at: datetime
    channel: ReminderChannel
    status: str
    payload: dict


class WeeklyReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    week_start: date
    week_end: date
    jobs_found: int
    applications_prepared: int
    applications_submitted: int
    interviews: int
    rejected_reasons: list[str]
    trending_skills: list[str]
    resume_feedback: list[str]
    recommended_actions: list[str]


class ParsedResumeRead(BaseModel):
    resume_id: UUID
    filename: str
    parsed_text_preview: str
    profile: dict
    graph: dict[str, list[dict]]


class ProfileConfirmationRequest(BaseModel):
    resume_id: UUID | None = None
    name: str
    professional_title: str | None = None
    summary: str | None = None
    years_experience: float | None = None
    target_roles: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    preferred_locations: list[str] = Field(default_factory=list)
    preferred_companies: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    preferred_work_mode: list[str] = Field(default_factory=list)
    expected_ctc_lpa: float | None = None
    target_ctc_lpa: float | None = None
    home_country: str | None = None
    preferred_countries: list[str] = Field(default_factory=list)
    preferred_cities: list[str] = Field(default_factory=list)
    remote_only: bool = False
    include_global_remote: bool = True
    search_keywords: list[str] = Field(default_factory=list)
    suggested_search_keywords: list[str] = Field(default_factory=list)


class PersonalProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    professional_title: str | None
    summary: str | None
    years_experience: float | None
    target_roles: list[str]
    industries: list[str]
    seniority: str | None
    resume_text: str
    linkedin_profile: str | None
    github_profile: str | None
    skills: list[str]
    preferred_locations: list[str]
    preferred_companies: list[str]
    preferred_tech_stack: list[str]
    preferred_skills: list[str]
    parsed_profile: dict
    confirmed: bool
    preferred_work_mode: list[str]
    current_ctc_lpa: float | None
    expected_ctc_lpa: float | None
    target_ctc_lpa: float | None
    home_country: str | None = None
    preferred_countries: list[str] = Field(default_factory=list)
    preferred_cities: list[str] = Field(default_factory=list)
    remote_only: bool = False
    include_global_remote: bool = True
    search_keywords: list[str] = Field(default_factory=list)
    suggested_search_keywords: list[str] = Field(default_factory=list)


class PersonalProfileUpdate(BaseModel):
    name: str | None = None
    professional_title: str | None = None
    summary: str | None = None
    years_experience: float | None = None
    target_roles: list[str] | None = None
    industries: list[str] | None = None
    seniority: str | None = None
    resume_text: str | None = None
    linkedin_profile: str | None = None
    github_profile: str | None = None
    skills: list[str] | None = None
    preferred_locations: list[str] | None = None
    preferred_companies: list[str] | None = None
    preferred_tech_stack: list[str] | None = None
    preferred_skills: list[str] | None = None
    parsed_profile: dict | None = None
    confirmed: bool | None = None
    preferred_work_mode: list[str] | None = None
    current_ctc_lpa: float | None = None
    expected_ctc_lpa: float | None = None
    target_ctc_lpa: float | None = None
    home_country: str | None = None
    preferred_countries: list[str] | None = None
    preferred_cities: list[str] | None = None
    remote_only: bool | None = None
    include_global_remote: bool | None = None
    search_keywords: list[str] | None = None
    suggested_search_keywords: list[str] | None = None


class CareerMemoryCreate(BaseModel):
    memory_type: str
    source: str
    content: str
    importance: int = 5
    metadata_json: dict = Field(default_factory=dict)


class CareerMemoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    memory_type: str
    source: str
    content: str
    importance: int
    metadata_json: dict
    created_at: datetime


class MorningBriefing(BaseModel):
    greeting: str
    jobs_analyzed: int
    new_jobs: int
    excellent_matches: int
    dream_companies: int
    recruiter_opportunities: int
    interview_reminders: int
    followups_due_today: int
    recommended_job: JobRead | None
    recommendation_reason: str
    fit_reasons: list[str] = Field(default_factory=list)
    already_done: list[str] = Field(default_factory=list)
    interview_probability: int | None = None
    estimated_salary: str | None = None
    recommended_action: str
    command_center: dict[str, str] = Field(default_factory=dict)
    evidence_report: list[dict[str, str | int]] = Field(default_factory=list)
    ai_insights: list[str] = Field(default_factory=list)
    prepared_assets_ready: bool
    next_actions: list[str]
    configured_sources: list[dict[str, str]] = Field(default_factory=list)
    job_source_stats: list[dict[str, str | int]] = Field(default_factory=list)


class JobSourceCatalogItem(BaseModel):
    id: str
    label: str
    website: str
    category: str
    job_count: int = 0


class RecruiterMessageRequest(BaseModel):
    sender: str | None = None
    channel: str = "email"
    message: str


class RecruiterMessageSummary(BaseModel):
    recruiter: str
    company: str | None
    role: str | None
    salary: str | None
    urgency: str
    summary: str
    suggested_reply: str
    next_action: str
