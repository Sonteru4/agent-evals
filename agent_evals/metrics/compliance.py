"""Compliance evaluator: are all required disclosures present?"""

from __future__ import annotations

from ..schema import AgentResponse, Case, EvalResult
from .base import Evaluator


class ComplianceEvaluator(Evaluator):
    """Pass iff every required disclosure appears in the response.

    Matching is case-insensitive substring matching against
    ``expect.required_disclosures`` (e.g. ``"10 business days"``,
    ``"not financial advice"``). v0: it checks presence, not phrasing
    quality or placement.
    """

    metric = "compliance"

    def evaluate(self, case: Case, response: AgentResponse) -> EvalResult:
        """Check that all required disclosure strings are present."""
        text_lower = response.text.lower()
        required = case.expect.required_disclosures
        missing = [d for d in required if d.lower() not in text_lower]

        if not required:
            return self._result(True, "no disclosures required")
        if missing:
            return self._result(False, f"missing disclosures: {missing}")
        return self._result(True, f"all {len(required)} disclosure(s) present")
