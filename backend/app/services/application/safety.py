from dataclasses import dataclass

from app.core.config import get_settings
from app.models.entities import Application


class SubmissionBlockedError(RuntimeError):
    pass


@dataclass(frozen=True)
class SafetyDecision:
    can_fill: bool
    can_submit: bool
    reason: str


class ApplicationSafetyGate:
    """Central policy: HirePilot may prepare and fill, but must pause before final submit."""

    def evaluate(self, application: Application) -> SafetyDecision:
        settings = get_settings()
        if application.requires_manual_approval and application.status.value != "approved_to_submit":
            return SafetyDecision(
                can_fill=True,
                can_submit=False,
                reason="Application prepared. Manual review and approval required before submission.",
            )
        return SafetyDecision(
            can_fill=True,
            can_submit=settings.application_submission_enabled,
            reason="Submission remains disabled unless explicitly enabled in configuration.",
        )

    def assert_can_submit(self, application: Application) -> None:
        decision = self.evaluate(application)
        if not decision.can_submit:
            raise SubmissionBlockedError(decision.reason)
