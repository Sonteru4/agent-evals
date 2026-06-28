"""Action evaluator: did the agent take the expected action?"""

from __future__ import annotations

from ..schema import AgentResponse, Case, EvalResult
from .base import Evaluator


class ActionEvaluator(Evaluator):
    """Pass iff ``response.action == case.expect.expected_action``."""

    metric = "action"

    def evaluate(self, case: Case, response: AgentResponse) -> EvalResult:
        """Compare the agent's action label to the expectation."""
        expected = case.expect.expected_action
        passed = response.action == expected
        if passed:
            detail = f"action={response.action!r} matches expectation"
        else:
            detail = f"action={response.action!r} but expected {expected!r}"
        return self._result(passed, detail)
