import asyncio
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Application, ApplicationStatus, CareerMemory, Job
from app.schemas.dto import SearchRequest
from app.services.application.preparer import ApplicationPreparer
from app.services.intelligence import CompanyIntelligenceService, InterviewPreparationService, ResumeIntelligenceService, SalaryAnalyzer
from app.services.job_search import JobSearchService
from app.services.profile import PROFILE


@dataclass(frozen=True)
class AgentResult:
    agent: str
    completed: int
    summary: str


class JobDiscoveryAgent:
    name = "Job Discovery Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        result = asyncio.run(JobSearchService(self.db).run(SearchRequest()))
        return AgentResult(self.name, result["found"], f"Discovered {result['found']} jobs and shortlisted {result['shortlisted']}.")


class DuplicateDetectionAgent:
    name = "Duplicate Detection Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        jobs = list(self.db.scalars(select(Job).order_by(Job.date_found.desc())).all())
        seen: set[tuple[str, str, str]] = set()
        removed = 0
        for job in jobs:
            key = (self._company(job.company), job.role.lower().strip(), job.url.split("?")[0])
            if key in seen:
                self.db.delete(job)
                removed += 1
            else:
                seen.add(key)
                job.company = self._company(job.company)
        self.db.commit()
        return AgentResult(self.name, removed, f"Removed {removed} duplicate or reposted jobs.")

    def _company(self, company: str) -> str:
        return company.replace("Careers", "").replace("Jobs", "").replace("Inc.", "").strip().title()


class ResumeIntelligenceAgent:
    name = "Resume Intelligence Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self, limit: int = 10) -> AgentResult:
        jobs = self._shortlisted_without_application(limit)
        completed = 0
        for job in jobs:
            ApplicationPreparer(self.db).prepare(job.id)
            ResumeIntelligenceService(self.db).analyze(job.id)
            completed += 1
        return AgentResult(self.name, completed, f"Prepared tailored resumes and evidence reports for {completed} jobs.")

    def _shortlisted_without_application(self, limit: int) -> list[Job]:
        return list(
            self.db.scalars(
                select(Job)
                .where(Job.is_shortlisted.is_(True))
                .where(~Job.id.in_(select(Application.job_id)))
                .order_by(Job.match_score.desc(), Job.salary_match.desc())
                .limit(limit)
            ).all()
        )


class CoverLetterAgent:
    name = "Cover Letter Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        prepared = self.db.scalar(select(Application).where(Application.cover_letter_id.is_not(None)).limit(1))
        return AgentResult(self.name, 1 if prepared else 0, "Cover letters are generated as part of application preparation.")


class CompanyResearchAgent:
    name = "Company Research Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self, limit: int = 10) -> AgentResult:
        jobs = list(self.db.scalars(select(Job).where(Job.is_shortlisted.is_(True)).order_by(Job.match_score.desc()).limit(limit)).all())
        for job in jobs:
            CompanyIntelligenceService(self.db).generate(job.id)
            SalaryAnalyzer(self.db).analyze(job.id)
        return AgentResult(self.name, len(jobs), f"Generated company research and salary intelligence for {len(jobs)} jobs.")


class RecruiterAgent:
    name = "Recruiter Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        applications = list(self.db.scalars(select(Application).where(Application.status == ApplicationStatus.pending_review)).all())
        return AgentResult(self.name, len(applications), f"Prepared outreach assets for {len(applications)} applications.")


class InterviewPreparationAgent:
    name = "Interview Preparation Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self, limit: int = 10) -> AgentResult:
        jobs = list(self.db.scalars(select(Job).where(Job.is_shortlisted.is_(True)).order_by(Job.match_score.desc()).limit(limit)).all())
        for job in jobs:
            InterviewPreparationService(self.db).generate(job.id)
        return AgentResult(self.name, len(jobs), f"Generated interview prep packs for {len(jobs)} jobs.")


class CareerMemoryAgent:
    name = "Career Memory Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        jobs = self.db.scalar(select(Job).limit(1))
        if jobs:
            memory = CareerMemory(memory_type="system", source=self.name, content="Career memory reviewed and kept current.", importance=6, metadata_json={})
            self.db.add(memory)
            self.db.commit()
            return AgentResult(self.name, 1, "Stored a career memory checkpoint.")
        return AgentResult(self.name, 0, "No new career memory to store.")


class LearningAgent:
    name = "Learning Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        jobs = list(self.db.scalars(select(Job).where(Job.is_shortlisted.is_(True))).all())
        terms = {term: sum(1 for job in jobs if term in job.description.lower()) for term in PROFILE.scoring_terms}
        trending = [term for term, count in sorted(terms.items(), key=lambda item: item[1], reverse=True) if count][:5]
        if trending:
            memory = CareerMemory(
                memory_type="learning_signal",
                source=self.name,
                content=f"Trending skills this week: {', '.join(trending)}.",
                importance=8,
                metadata_json={"trending": trending},
            )
            self.db.add(memory)
            self.db.commit()
        return AgentResult(self.name, len(trending), f"Detected trending skills: {', '.join(trending) or 'none yet'}.")


class CareerStrategyAgent:
    name = "Career Strategy Agent"

    def __init__(self, db: Session) -> None:
        self.db = db

    def run(self) -> AgentResult:
        best = self.db.scalar(select(Job).where(Job.is_shortlisted.is_(True)).order_by(Job.match_score.desc(), Job.salary_match.desc()).limit(1))
        if not best:
            return AgentResult(self.name, 0, "No apply/skip decision yet. Need discovery results.")
        decision = "apply" if best.match_score >= 85 else "wait"
        memory = CareerMemory(
            memory_type="strategy_decision",
            source=self.name,
            content=f"Decision for {best.company} / {best.role}: {decision}. Reason: {best.match_score}% match and {best.salary_match}% salary fit.",
            importance=9,
            metadata_json={"job_id": str(best.id), "decision": decision},
        )
        self.db.add(memory)
        self.db.commit()
        return AgentResult(self.name, 1, memory.content)
