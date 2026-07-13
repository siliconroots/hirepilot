from dataclasses import dataclass, field


@dataclass(frozen=True)
class CandidateProfile:
    name: str = "HirePilot User"
    target_titles: tuple[str, ...] = (
        "Software Engineer",
        "Product Designer",
        "Product Manager",
        "Data Scientist",
        "Security Engineer",
        "QA Engineer",
        "Engineering Manager",
        "Technical Writer",
    )
    strengths: tuple[str, ...] = (
        "Professional experience",
        "Domain expertise",
        "Communication",
        "Problem solving",
        "Leadership",
        "Execution",
    )
    salary_target_lpa: int = 35
    salary_ideal_lpa: int = 40
    salary_stretch_lpa: int = 50
    priority_companies: tuple[str, ...] = (
        "Google", "Microsoft", "Amazon", "NVIDIA", "OpenAI", "Atlassian", "Adobe",
        "Salesforce", "Oracle", "Cisco", "Intuit", "Stripe", "Cloudflare",
    )
    scoring_terms: dict[str, int] = field(default_factory=lambda: {
        "software": 8,
        "engineering": 8,
        "design": 8,
        "product": 8,
        "data": 8,
        "security": 8,
        "research": 7,
        "analysis": 7,
        "automation": 7,
        "quality": 7,
        "architecture": 7,
        "strategy": 7,
        "leadership": 6,
        "mentoring": 6,
        "stakeholder": 6,
        "collaboration": 6,
        "documentation": 6,
    })


PROFILE = CandidateProfile()
