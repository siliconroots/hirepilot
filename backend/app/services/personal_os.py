from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import (
    Application,
    ApplicationStatus,
    CareerMemory,
    Job,
    PersonalProfile,
    Reminder,
    ReminderStatus,
    RecruiterConversation,
)
from app.schemas.dto import CareerMemoryCreate, MorningBriefing, PersonalProfileUpdate, RecruiterMessageRequest, RecruiterMessageSummary
from app.services.application.preparer import ApplicationPreparer
from app.services.intelligence import CompanyIntelligenceService, InterviewPreparationService, ResumeIntelligenceService, SalaryAnalyzer
from app.services.job_sources.registry import configured_job_sources, source_label


class PersonalCareerOS:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create_profile(self) -> PersonalProfile:
        profile = self.db.scalar(select(PersonalProfile).limit(1))
        if profile:
            return profile
        profile = PersonalProfile(
            name="HirePilot User",
            professional_title=None,
            summary="Upload a resume to let HirePilot build your local career profile.",
            years_experience=None,
            target_roles=[],
            industries=[],
            seniority=None,
            resume_text="",
            linkedin_profile=None,
            github_profile=None,
            skills=[],
            preferred_locations=[],
            preferred_companies=[],
            preferred_tech_stack=[],
            preferred_skills=[],
            preferred_work_mode=["Remote", "Hybrid"],
            parsed_profile={
                "home_country": None,
                "preferred_countries": [],
                "preferred_cities": [],
                "remote_only": False,
                "include_global_remote": True,
            },
            confirmed=False,
            current_ctc_lpa=None,
            expected_ctc_lpa=None,
            target_ctc_lpa=None,
        )
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def update_profile(self, payload: PersonalProfileUpdate) -> PersonalProfile:
        profile = self.get_or_create_profile()
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(profile, key, value)
        self.db.commit()
        self.db.refresh(profile)
        self.remember("profile_update", "dashboard", "Updated personal career profile.", 7, payload.model_dump(exclude_unset=True))
        return profile

    def remember(self, memory_type: str, source: str, content: str, importance: int = 5, metadata_json: dict | None = None) -> CareerMemory:
        memory = CareerMemory(memory_type=memory_type, source=source, content=content, importance=importance, metadata_json=metadata_json or {})
        self.db.add(memory)
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def add_memory(self, payload: CareerMemoryCreate) -> CareerMemory:
        return self.remember(payload.memory_type, payload.source, payload.content, payload.importance, payload.metadata_json)

    def autoprepare_shortlisted_jobs(self, limit: int = 5) -> int:
        """Disabled: applications are prepared only when the user clicks Prepare."""
        return 0

    def _manual_prepared_count(self) -> int:
        applications = list(
            self.db.scalars(select(Application).where(Application.resume_version_id.is_not(None))).all()
        )
        return sum(1 for application in applications if (application.prepared_payload or {}).get("preparation_source") == "manual")

    def morning_briefing(self, *, prepare_assets: bool = False) -> MorningBriefing:
        profile = self.get_or_create_profile()
        prepared = 0
        today_start = datetime.combine(date.today(), datetime.min.time())
        jobs_analyzed = self.db.scalar(select(func.count()).select_from(Job)) or 0
        new_jobs = self.db.scalar(select(func.count()).select_from(Job).where(Job.date_found >= today_start)) or 0
        excellent_matches = self.db.scalar(select(func.count()).select_from(Job).where(Job.is_shortlisted.is_(True))) or 0
        dream_companies = self.db.scalar(select(func.count()).select_from(Job).where(Job.is_exceptional_company.is_(True), Job.is_shortlisted.is_(True))) or 0
        recruiter_opportunities = self.db.scalar(select(func.count()).select_from(Application).where(Application.recruiter_contact.is_not(None))) or 0
        interview_reminders = self.db.scalar(select(func.count()).select_from(Application).where(Application.status.in_([ApplicationStatus.interview, ApplicationStatus.hr_round, ApplicationStatus.technical_round, ApplicationStatus.manager_round]))) or 0
        followups_due_today = self.db.scalar(select(func.count()).select_from(Reminder).where(Reminder.status == ReminderStatus.pending, Reminder.due_at <= datetime.utcnow())) or 0
        prepared_count = self._manual_prepared_count()
        recommended_job = self.db.scalar(
            select(Job)
            .where(Job.is_shortlisted.is_(True))
            .order_by(
                Job.match_score.desc(),
                Job.salary_match.desc(),
                Job.career_growth.desc(),
                Job.company_reputation.desc(),
                Job.learning_opportunity.desc(),
                Job.remote_score.desc(),
            )
            .limit(1)
        )
        reason = "No excellent match yet. Run discovery to find new roles worth your time."
        fit_reasons: list[str] = []
        interview_probability = None
        estimated_salary = None
        recommended_action = "Run job discovery and let HirePilot prepare the top opportunities."
        if recommended_job:
            matched_terms = (recommended_job.score_breakdown or {}).get("matched_terms", [])[:5]
            matched = ", ".join(matched_terms)
            fit_reasons = self._fit_reasons(recommended_job, matched_terms)
            interview_probability = self._interview_probability(recommended_job)
            estimated_salary = self._estimated_salary(recommended_job)
            recommended_action = "Apply today after reviewing the prepared resume, cover letter, and outreach draft."
            reason = (
                f"{recommended_job.company} is the best first application because the {recommended_job.role} role matches "
                f"{recommended_job.match_score}% overall, with strong overlap in {matched or 'your uploaded resume and target role evidence'}. "
                f"It also scores {recommended_job.salary_match}% on salary fit and {recommended_job.career_growth}% on career growth."
            )
        already_done = [
            "Tailored resume",
            "Generated cover letter",
            "Prepared recruiter message",
            "Prepared referral request",
            "Generated interview questions",
            "Researched company",
            "Estimated salary",
        ] if prepared_count > 0 else []
        source_counts = dict(self.db.execute(select(Job.source, func.count()).group_by(Job.source)).all())
        configured = configured_job_sources()
        job_source_stats = [
            {
                "id": item["id"],
                "label": item["label"],
                "website": item["website"],
                "category": item["category"],
                "job_count": int(source_counts.get(item["id"], 0)),
            }
            for item in configured
        ]
        return MorningBriefing(
            greeting=f"Hello, {profile.name}.",
            jobs_analyzed=jobs_analyzed,
            new_jobs=new_jobs,
            excellent_matches=excellent_matches,
            dream_companies=dream_companies,
            recruiter_opportunities=recruiter_opportunities,
            interview_reminders=interview_reminders,
            followups_due_today=followups_due_today,
            recommended_job=recommended_job,
            recommendation_reason=reason,
            fit_reasons=fit_reasons,
            already_done=already_done,
            interview_probability=interview_probability,
            estimated_salary=estimated_salary,
            recommended_action=recommended_action,
            command_center=self._command_center(recommended_job, profile),
            evidence_report=self._evidence_report(recommended_job, profile),
            ai_insights=self._insights(),
            prepared_assets_ready=prepared_count > 0,
            next_actions=[
                "Review the recommended application's prepared resume and cover letter.",
                "Send the recruiter or referral message if a warm path exists.",
                "Spend interview prep time only on the top-ranked opportunity.",
            ],
            configured_sources=configured,
            job_source_stats=job_source_stats,
        )

    def _command_center(self, job: Job | None, profile: PersonalProfile) -> dict[str, str]:
        if not job:
            return {
                "What should I do today?": "Run local discovery and let the agents prepare your best opportunities.",
                "What is the highest paying opportunity today?": "No salary-ranked opportunity yet.",
                "Which application has the highest probability of interview?": "No interview probability available yet.",
                "What should I learn this week?": "Confirm your profile so HirePilot can infer learning priorities from live hiring trends.",
                "What action will most improve my chances?": "Upload a strong resume and let HirePilot prepare applications grounded in real evidence.",
            }
        target = ", ".join((profile.target_roles or [])[:2]) or profile.professional_title or "your target role"
        return {
            "What should I do today?": f"Review and apply to {job.company} - {job.role}.",
            "What is the highest paying opportunity today?": f"{job.company} - estimated {self._estimated_salary(job)}.",
            "Which application has the highest probability of interview?": f"{job.company} at {self._interview_probability(job)}% estimated probability.",
            "What should I learn this week?": f"Focus on the most repeated skills across jobs matching {target}.",
            "What action will most improve my chances?": "Apply to the top-ranked role today after reviewing the prepared resume, letter, and outreach.",
        }

    def _evidence_report(self, job: Job | None, profile: PersonalProfile) -> list[dict[str, str | int]]:
        matched = set((job.score_breakdown or {}).get("matched_terms", [])) if job else set()
        evidence = []
        for skill in (profile.skills or profile.preferred_skills or [])[:5]:
            confidence = 94 if skill.lower() in matched else 82
            evidence.append({
                "requirement": skill,
                "evidence": f"{skill} appears in the uploaded resume and is available as evidence for tailored applications.",
                "confidence": confidence,
            })
        return evidence

    def summarize_recruiter_message(self, payload: RecruiterMessageRequest) -> RecruiterMessageSummary:
        message_lower = payload.message.lower()
        company = self._extract_after(payload.message, ["company:", "at "])
        role = self._extract_after(payload.message, ["role:", "for "])
        salary = self._extract_salary(payload.message)
        urgency = "high" if any(term in message_lower for term in ("urgent", "immediate", "today", "asap")) else "normal"
        summary = "Recruiter outreach received. Review role fit, salary, location, and ask for JD before committing time."
        suggested_reply = (
            "Hi, thanks for reaching out. The role sounds potentially relevant to my background. "
            "Could you please share the full JD, compensation range, work mode, interview process, and expected joining timeline?"
        )
        next_action = "Reply and request JD, salary range, work mode, and interview process."
        conversation = RecruiterConversation(
            recruiter_name=payload.sender,
            company=company,
            channel=payload.channel,
            transcript=payload.message,
            sentiment="positive" if "shortlist" in message_lower or "interview" in message_lower else "neutral",
            next_action=next_action,
        )
        self.db.add(conversation)
        self.db.commit()
        return RecruiterMessageSummary(
            recruiter=payload.sender or "Unknown recruiter",
            company=company,
            role=role,
            salary=salary,
            urgency=urgency,
            summary=summary,
            suggested_reply=suggested_reply,
            next_action=next_action,
        )

    def _fit_reasons(self, job: Job, matched_terms: list[str]) -> list[str]:
        reasons = [f"{term.title()} appears directly in the job description." for term in matched_terms[:4]]
        if job.technical_match >= 85:
            reasons.append("Strong overlap with skills and evidence from your uploaded resume.")
        if job.remote_score >= 85:
            reasons.append("Work mode aligns with your remote/hybrid preference.")
        if job.career_growth >= 85:
            reasons.append("Role has strong growth potential for your target career direction.")
        return reasons[:6]

    def _interview_probability(self, job: Job) -> int:
        return min(96, max(35, round((job.match_score * 0.55) + (job.technical_match * 0.25) + (job.company_reputation * 0.10) + (job.salary_match * 0.10))))

    def _estimated_salary(self, job: Job) -> str:
        if job.salary_min_lpa and job.salary_max_lpa:
            return f"{int(job.salary_min_lpa)}-{int(job.salary_max_lpa)} LPA"
        if job.salary_min_lpa:
            return f"{int(job.salary_min_lpa)}+ LPA"
        if job.is_exceptional_company:
            return "35-45+ LPA, verify with recruiter"
        return "Market range unavailable; verify with recruiter"

    def _insights(self) -> list[str]:
        jobs = list(self.db.scalars(select(Job).where(Job.is_shortlisted.is_(True))).all())
        descriptions = " ".join(job.description.lower() for job in jobs)
        total = max(1, len(jobs))
        insights = []
        profile = self.get_or_create_profile()
        terms = [term.lower() for term in (profile.skills or profile.preferred_skills or profile.target_roles or [])[:8]]
        for term in terms:
            count = sum(1 for job in jobs if term in job.description.lower())
            if count:
                insights.append(f"{term.title()} appears in {round((count / total) * 100)}% of your shortlisted jobs.")
        if descriptions and not insights:
            insights.append("HirePilot is learning which skills repeat across your shortlisted jobs.")
        insights.append("Weekly recommendations will improve as more jobs and outcomes are stored locally.")
        return insights[:5]

    def _extract_salary(self, text: str) -> str | None:
        import re

        match = re.search(r"(\d{2,3}\s*[-–]\s*\d{2,3}\s*LPA|\d{2,3}\+?\s*LPA)", text, flags=re.IGNORECASE)
        return match.group(1) if match else None

    def _extract_after(self, text: str, markers: list[str]) -> str | None:
        lower = text.lower()
        for marker in markers:
            index = lower.find(marker)
            if index >= 0:
                fragment = text[index + len(marker):].strip()
                return fragment.split("\n")[0].split(".")[0][:80].strip() or None
        return None
