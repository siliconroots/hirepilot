import uuid

from app.models.entities import Application, ApplicationStatus
from app.services.application.safety import ApplicationSafetyGate, SubmissionBlockedError


def test_application_requires_manual_approval_before_submission() -> None:
    application = Application(job_id=uuid.uuid4(), status=ApplicationStatus.pending_review)

    decision = ApplicationSafetyGate().evaluate(application)

    assert decision.can_fill is True
    assert decision.can_submit is False


def test_submission_is_blocked_without_approval() -> None:
    application = Application(job_id=uuid.uuid4(), status=ApplicationStatus.pending_review)

    try:
        ApplicationSafetyGate().assert_can_submit(application)
    except SubmissionBlockedError:
        return

    raise AssertionError("Submission should be blocked before manual approval")
