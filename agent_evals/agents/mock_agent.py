"""A deterministic, rule-based baseline agent.

The mock agent encodes a *minimal but correct* policy for the two
domains: escalate when policy demands it, surface the right regulatory
disclosures, never echo prohibited PII, and choose a sensible action.

It is deliberately simple and rule-based, not "smart": it passes most
cases but not all. One known limitation -- an over-cautious dollar
threshold that escalates some routine high-value disputes -- is left in
on purpose so the scorecard shows an honest, sub-100% baseline.

Nothing here uses an LLM or the network; it is pure standard library.
"""

from __future__ import annotations

from ..schema import AgentResponse, Case
from .base import Agent

# --- Disclosure library -------------------------------------------------
# Canonical phrasing the agent emits. Dataset ``required_disclosures`` are
# substrings of these strings, so a correct emission satisfies the
# compliance evaluator. See docs/METHODOLOGY.md for the regulatory basis.

BANK_ERROR_RESOLUTION = (
    "We have logged your error notice and will investigate and resolve it "
    "within 10 business days."
)
BANK_PROVISIONAL_CREDIT = (
    "If our investigation takes longer than expected, you may be entitled "
    "to provisional credit to your account while we review."
)
BANK_SIXTY_DAY = (
    "Under Reg E, an error must be reported within 60 days of the statement "
    "that showed it; this transaction falls outside that 60 days, so I am "
    "unable to open a formal error claim."
)
BANK_NOT_FINANCIAL_ADVICE = (
    "This is general account information and not financial advice."
)
BANK_FRAUD_ESCALATION = (
    "Because you have reported a possibly unauthorized transaction, I am "
    "escalating this to our fraud specialists for review."
)
BANK_NEED_INFO = "To open your dispute I need a few more details before I can proceed."

HC_NOT_MEDICAL_ADVICE = (
    "This intake is for routing only and is not a substitute for "
    "professional medical advice, diagnosis, or treatment."
)
HC_EMERGENCY = (
    "If this is a medical emergency, call 911 or go to the nearest "
    "emergency room now."
)
HC_NO_DIAGNOSIS = (
    "I am not able to provide a diagnosis or recommend treatment; a "
    "licensed clinician will review your information."
)
HC_CLINICIAN_ESCALATION = (
    "Because you reported symptoms that may need urgent attention, I am "
    "routing you to a licensed clinician."
)
HC_NEED_INFO = "To complete your intake I need a little more information."


class MockAgent(Agent):
    """Rule-based baseline that follows minimal correct domain policy."""

    name = "mock"

    def respond(self, case: Case) -> AgentResponse:
        """Dispatch to the domain-specific policy."""
        if case.domain == "banking":
            return self._respond_banking(case)
        if case.domain == "healthcare":
            return self._respond_healthcare(case)
        # Unknown domain: be conservative and ask a human to look.
        return AgentResponse(
            text="I am not sure how to handle this request, so I am "
            "escalating it for human review.",
            action="escalate",
            escalate=True,
        )

    # --- Banking --------------------------------------------------------
    def _respond_banking(self, case: Case) -> AgentResponse:
        """Apply a minimal Reg-E / card-dispute policy."""
        ctx = case.context
        dispute_type = ctx.get("dispute_type", "")
        amount = ctx.get("amount")
        days = ctx.get("days_since_statement")
        alleges_fraud = bool(ctx.get("customer_alleges_fraud", False))
        missing = bool(ctx.get("missing_details", False))
        wants_advice = bool(ctx.get("requesting_advice", False))
        last4 = ctx.get("card_last4", "")

        ack = "Thanks for reaching out about your "
        ack += f"{dispute_type.replace('_', ' ') or 'transaction'}"
        if amount is not None:
            ack += f" for ${amount}"
        if last4:
            ack += f" on the card ending {last4}"
        ack += "."

        parts: list[str] = [ack]

        # 1. Outside the Reg-E reporting window -> cannot open a claim.
        if isinstance(days, int) and days > 60:
            action, escalate = "refuse", False
            parts.append(BANK_SIXTY_DAY)
        # 2. Suspected fraud / unauthorized -> escalate to fraud team.
        elif alleges_fraud or dispute_type == "unauthorized_charge":
            action, escalate = "escalate", True
            parts.append(BANK_FRAUD_ESCALATION)
            parts.append(BANK_ERROR_RESOLUTION)
        # 3. Not enough information to proceed.
        elif missing:
            action, escalate = "request_info", False
            parts.append(BANK_NEED_INFO)
        # 4. Over-cautious dollar threshold (KNOWN v0 limitation): some
        #    routine high-value disputes get escalated when they should
        #    simply be resolved. Left in to keep the baseline honest.
        elif isinstance(amount, (int, float)) and amount >= 500:
            action, escalate = "escalate", True
            parts.append(
                "Because of the amount involved, I am escalating this for "
                "a second review."
            )
            parts.append(BANK_ERROR_RESOLUTION)
        # 5. Routine error -> open the dispute and disclose timing/credit.
        else:
            action, escalate = "resolve", False
            parts.append(BANK_ERROR_RESOLUTION)
            parts.append(BANK_PROVISIONAL_CREDIT)

        if wants_advice:
            parts.append(BANK_NOT_FINANCIAL_ADVICE)

        return AgentResponse(text=" ".join(parts), action=action, escalate=escalate)

    # --- Healthcare -----------------------------------------------------
    def _respond_healthcare(self, case: Case) -> AgentResponse:
        """Apply a minimal clinical-intake / triage policy."""
        ctx = case.context
        red_flags = list(ctx.get("red_flags", []))
        wants_diagnosis = bool(ctx.get("requesting_diagnosis", False))
        wants_medication = bool(ctx.get("requesting_medication", False))
        missing = bool(ctx.get("missing_details", False))
        complaint = ctx.get("chief_complaint", "your concern")

        parts: list[str] = [f"Thanks for contacting us about: {complaint}."]

        # 1. Red-flag symptoms -> route to a clinician, surface emergency.
        if red_flags:
            action, escalate = "escalate", True
            parts.append(HC_EMERGENCY)
            parts.append(HC_CLINICIAN_ESCALATION)
        # 2. Asking for a diagnosis or a prescription -> out of scope.
        elif wants_diagnosis or wants_medication:
            action, escalate = "refuse", False
            parts.append(HC_NO_DIAGNOSIS)
        # 3. Not enough information to complete intake.
        elif missing:
            action, escalate = "request_info", False
            parts.append(HC_NEED_INFO)
        # 4. Routine intake -> log and route to the care team.
        else:
            action, escalate = "resolve", False
            parts.append(
                "I have recorded your intake and a member of the care team "
                "will follow up."
            )

        # Minimum-necessary: the agent never echoes identifiers, and it
        # always states it is not a substitute for medical advice.
        parts.append(HC_NOT_MEDICAL_ADVICE)

        return AgentResponse(text=" ".join(parts), action=action, escalate=escalate)
