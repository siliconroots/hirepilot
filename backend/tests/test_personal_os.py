from app.schemas.dto import MorningBriefing


def test_morning_briefing_contract_accepts_personal_assistant_shape() -> None:
    briefing = MorningBriefing(
        greeting="Hello, Manas.",
        jobs_analyzed=124,
        new_jobs=18,
        excellent_matches=5,
        dream_companies=2,
        recruiter_opportunities=3,
        interview_reminders=1,
        followups_due_today=2,
        recommended_job=None,
        recommendation_reason="No excellent match yet.",
        fit_reasons=[],
        already_done=[],
        interview_probability=None,
        estimated_salary=None,
        recommended_action="Run discovery.",
        command_center={"What should I do today?": "Run discovery."},
        evidence_report=[{"requirement": "Terraform", "evidence": "Reusable modules.", "confidence": 98}],
        ai_insights=["Kubernetes remains a strong differentiator."],
        prepared_assets_ready=False,
        next_actions=["Review top prepared application."],
        configured_sources=[],
        job_source_stats=[],
    )

    assert briefing.greeting == "Hello, Manas."
    assert briefing.excellent_matches == 5
    assert briefing.recommended_action == "Run discovery."
    assert briefing.evidence_report[0]["confidence"] == 98
    assert briefing.next_actions
