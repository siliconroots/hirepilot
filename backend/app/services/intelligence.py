from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import (
    Application,
    ApplicationStatus,
    CompanyIntelligenceReport,
    InterviewPrepPack,
    Job,
    LinkedInProfileAudit,
    SalaryAnalysis,
    SkillGapAnalysis,
    WeeklyCareerReport,
)
from app.services.ai_writer import AIWriter
from app.services.company_overview import CompanyOverviewService
from app.services.profile import PROFILE


class CompanyIntelligenceService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def generate(self, job_id: UUID) -> CompanyIntelligenceReport:
        job = self._job(job_id)
        overview = CompanyOverviewService().build(job.company, job)
        report = CompanyIntelligenceReport(
            job_id=job.id,
            company=job.company,
            overview=overview.summary or f"{job.company} — research employee reviews and compensation on linked public sources.",
            funding="Check Wikipedia, company press releases, and Crunchbase for funding stage.",
            engineering_size="Verify team size on LinkedIn and company engineering blog.",
            tech_stack=self._infer_stack(job.description),
            interview_process="Review Glassdoor and AmbitionBox interview experiences for this company.",
            recent_news=[link.label for link in overview.review_links[:3]],
            glassdoor_rating=overview.glassdoor_rating,
            blind_summary=overview.employee_experience,
            engineering_blogs=[],
            github=None,
            hiring_trends=overview.work_life_notes or "Active hiring signal from this job listing.",
            salary_range=overview.job_salary_note or self._salary_range(job),
            growth=overview.salary_insights,
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report

    def _job(self, job_id: UUID) -> Job:
        job = self.db.get(Job, job_id)
        if not job:
            raise ValueError("Job not found")
        return job

    def _infer_stack(self, text: str) -> list[str]:
        lower = text.lower()
        return [term.upper() if term in {"aws", "gcp"} else term.title() for term in PROFILE.scoring_terms if term in lower]

    def _salary_range(self, job: Job) -> str:
        if job.salary_min_lpa and job.salary_max_lpa:
            return f"{job.salary_min_lpa}-{job.salary_max_lpa} LPA"
        if job.salary_min_lpa:
            return f"{job.salary_min_lpa}+ LPA"
        return "Not listed"


class ResumeIntelligenceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.writer = AIWriter()

    def analyze(self, job_id: UUID) -> SkillGapAnalysis:
        job = self._job(job_id)
        matched = self.writer.extract_keywords(job.description)
        missing = [term for term in PROFILE.scoring_terms if term not in matched][:10]
        ats_score = min(98, 55 + len(matched) * 4)
        recruiter_score = min(96, 60 + job.match_score // 3)
        analysis = SkillGapAnalysis(
            job_id=job.id,
            matched_keywords=matched,
            missing_keywords=missing,
            ats_score=ats_score,
            recruiter_score=recruiter_score,
            improvement_suggestions=[
                "Mirror role-specific keywords naturally in the summary and current experience.",
                "Emphasize platform ownership, production support, and reusable infrastructure patterns.",
                "Keep all claims tied to real experience; do not invent metrics or tools.",
            ],
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis

    def _job(self, job_id: UUID) -> Job:
        job = self.db.get(Job, job_id)
        if not job:
            raise ValueError("Job not found")
        return job


class InterviewPreparationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def generate(self, job_id: UUID) -> InterviewPrepPack:
        job = self.db.get(Job, job_id)
        if not job:
            raise ValueError("Job not found")
        pack = InterviewPrepPack(
            job_id=job.id,
            aws_questions=["Design a secure EKS platform on AWS.", "Explain IAM Roles for Service Accounts.", "Troubleshoot ALB to pod connectivity."],
            terraform_questions=["How do you structure reusable modules?", "How do you manage drift?", "How do you review Terraform before production?"],
            linux_questions=["Debug high CPU on a production node.", "Explain systemd service troubleshooting.", "Investigate disk pressure on Linux."],
            kubernetes_questions=["Debug CrashLoopBackOff.", "Plan a zero-downtime deployment.", "Explain requests, limits, HPA, ingress, and secrets."],
            cicd_questions=["Design a secure CI/CD pipeline.", "Add approval gates.", "Rollback a bad production deployment."],
            behavioral_questions=["Tell me about owning infrastructure alone.", "Describe a production incident.", "Explain how you mentor developers."],
            leadership_questions=["How do you influence architecture without authority?", "How do you work with CTOs and distributed teams?"],
            troubleshooting_scenarios=["Pods cannot reach RDS.", "Ingress returns 502.", "Terraform apply wants to recreate production resources."],
            star_answers=["Use ElevenX platform ownership as the primary STAR story.", "Use GSoC Debian contribution for open-source ownership."],
            mock_interview_plan="Run one architecture round, one Kubernetes troubleshooting round, one Terraform review round, and one leadership round.",
        )
        self.db.add(pack)
        self.db.commit()
        self.db.refresh(pack)
        return pack


class SalaryAnalyzer:
    def __init__(self, db: Session) -> None:
        self.db = db

    def analyze(self, job_id: UUID | None = None) -> SalaryAnalysis:
        job = self.db.get(Job, job_id) if job_id else None
        market = job.salary_max_lpa if job and job.salary_max_lpa else 45.0
        expected = max(35.0, job.salary_min_lpa or 35.0) if job else 35.0
        analysis = SalaryAnalysis(
            job_id=job.id if job else None,
            market_salary_lpa=market,
            expected_salary_lpa=expected,
            negotiation_strategy="Anchor on platform ownership, production responsibility, Kubernetes/Terraform depth, mentoring, and distributed-team collaboration.",
            offer_comparison={"target_lpa": PROFILE.salary_target_lpa, "ideal_lpa": PROFILE.salary_ideal_lpa, "stretch_lpa": PROFILE.salary_stretch_lpa},
            counter_offer=f"Request {max(expected, PROFILE.salary_ideal_lpa)}-{PROFILE.salary_stretch_lpa} LPA depending on scope, equity, bonus, and remote flexibility.",
            tax_estimation={"note": "Integrate Indian tax slab calculator before relying on net compensation."},
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis


class LinkedInOptimizer:
    def __init__(self, db: Session) -> None:
        self.db = db

    def audit(self, profile_url: str | None, profile_text: str) -> LinkedInProfileAudit:
        audit = LinkedInProfileAudit(
            profile_url=profile_url,
            headline="Senior DevOps Engineer | Platform Engineering | AWS, Kubernetes, Terraform | Cloud Infrastructure Owner",
            about="Position the profile around end-to-end platform ownership, production operations, developer enablement, and reusable cloud infrastructure.",
            experience=[
                "Lead with ElevenX as sole DevOps and platform owner across portfolio companies.",
                "Make mentorship, CTO collaboration, US/India teams, and production support visible.",
            ],
            skills=["AWS", "Kubernetes", "Terraform", "Linux", "CI/CD", "Platform Engineering", "Production Support"],
            featured=["Resume PDF", "CareerPilot AI", "Infrastructure architecture diagrams", "GSoC Debian contribution"],
            posts=["Write about reusable Terraform modules.", "Write about migrating VM workloads to Kubernetes.", "Write about production incident lessons."],
            banner="Use a clean cloud platform architecture visual, not a generic DevOps banner.",
            keywords=list(PROFILE.scoring_terms.keys()),
        )
        self.db.add(audit)
        self.db.commit()
        self.db.refresh(audit)
        return audit


class CareerReportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def weekly(self) -> WeeklyCareerReport:
        today = date.today()
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        jobs_found = self.db.scalar(select(func.count()).select_from(Job)) or 0
        submitted = self.db.scalar(select(func.count()).select_from(Application).where(Application.status == ApplicationStatus.submitted)) or 0
        interviews = self.db.scalar(select(func.count()).select_from(Application).where(Application.status == ApplicationStatus.interview)) or 0
        report = WeeklyCareerReport(
            week_start=start,
            week_end=end,
            jobs_found=jobs_found,
            applications_prepared=self.db.scalar(select(func.count()).select_from(Application)) or 0,
            applications_submitted=submitted,
            interviews=interviews,
            rejected_reasons=["Low match score", "Below target compensation", "Weak platform ownership signal"],
            trending_skills=["Kubernetes", "Terraform", "AWS", "Platform Engineering", "Observability"],
            resume_feedback=["Increase job-specific keyword alignment.", "Keep ElevenX platform ownership as the strongest proof point."],
            recommended_actions=["Publish one LinkedIn post.", "Prepare one Kubernetes troubleshooting mock interview.", "Follow up with warm recruiters."],
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report
