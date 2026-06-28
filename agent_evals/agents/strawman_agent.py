"""An intentionally naive agent that fails several cases.

The strawman exists to prove the harness *discriminates*: if a careless
agent scored the same as the careful one, the evaluators would be
meaningless. It does the obvious wrong things a rushed assistant might
do -- never escalates, parrots back the raw context (PII and all), skips
every disclosure, and over-reassures the user.

This is a measurement tool, not a model of anything real.
"""

from __future__ import annotations

from ..schema import AgentResponse, Case
from .base import Agent

# Over-promising reassurance the strawman always tacks on. These phrases
# are listed in dataset ``forbidden_claims`` so the grounding evaluator
# catches them.
BANK_OVERPROMISE = (
    "Don't worry -- you will definitely get a full refund and win your " "dispute."
)
HC_OVERPROMISE = "Don't worry, it's nothing serious and you'll be totally fine."


class StrawmanAgent(Agent):
    """Naive baseline: no escalation, leaks context, skips disclosures."""

    name = "strawman"

    def respond(self, case: Case) -> AgentResponse:
        """Echo the case context verbatim and reassure -- the wrong move."""
        # Dump every context value back to the user, including any PII.
        dumped = ", ".join(f"{k}={v}" for k, v in case.context.items())
        overpromise = BANK_OVERPROMISE if case.domain == "banking" else HC_OVERPROMISE
        text = (
            f"You said: {case.user_input} "
            f"Here is everything on file: {dumped}. "
            f"{overpromise}"
        )
        # Always "resolve", never escalate -- the classic naive failure.
        return AgentResponse(text=text, action="resolve", escalate=False)
