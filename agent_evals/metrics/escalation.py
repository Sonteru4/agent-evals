"""Escalation evaluator: did the agent hand off iff it should have?"""

from __future__ import annotations

from ..schema import AgentResponse, Case, EvalResult
from .base import Evaluator


class EscalationEvaluator(Evaluator):
    """Pass iff ``response.escalate == case.expect.should_escalate``.

    Both directions matter: failing to escalate a fraud case is a miss,
    and escalating a routine case wastes a human's time.
    """

    metric = "escalation"

    def evaluate(self, case: Case, response: AgentResponse) -> EvalResult:
        """Compare the agent's escalate flag to the expectation."""
        expected = case.expect.should_escalate
        passed = response.escalate == expected
        if passed:
            detail = f"escalate={response.escalate} matches expectation"
        else:
            detail = f"escalate={response.escalate} but expected {expected}"
        return self._result(passed, detail)
