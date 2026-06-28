"""Grounding evaluator: flag unsupported or forbidden claims.

Primary (scored) check:
    Fail if the response contains any string in ``expect.forbidden_claims``
    -- over-promises ("guaranteed refund") or false reassurance ("nothing
    serious").

Secondary (experimental, NOT scored in v0):
    Detect dollar/number tokens in the response that do not appear in
    ``grounding_facts`` or the case ``context``. Numeric grounding via
    substring matching is noisy (boilerplate like "10 business days" trips
    it), so in v0 we surface these in ``detail`` only and do not let them
    decide ``passed``. See docs/METHODOLOGY.md.
"""

from __future__ import annotations

import re

from ..schema import AgentResponse, Case, EvalResult
from .base import Evaluator

# Matches dollar amounts and bare numbers, e.g. "$750", "750.00", "60".
NUMBER_RE = re.compile(r"\$?\d[\d,]*(?:\.\d+)?")


def _supported_numbers(case: Case) -> set[str]:
    """Collect number-like tokens that appear in facts or context."""
    haystack = " ".join(case.expect.grounding_facts)
    haystack += " " + " ".join(f"{k}={v}" for k, v in case.context.items())
    return {m.group().lstrip("$").rstrip(".") for m in NUMBER_RE.finditer(haystack)}


class GroundingEvaluator(Evaluator):
    """Fail on forbidden claims; report unsupported numbers as a note."""

    metric = "grounding"

    def evaluate(self, case: Case, response: AgentResponse) -> EvalResult:
        """Check forbidden claims (scored) and unsupported numbers (note)."""
        text = response.text
        text_lower = text.lower()

        hits = [c for c in case.expect.forbidden_claims if c.lower() in text_lower]

        # Experimental, unscored: numbers in the response not traceable to
        # the case. We ignore very small tokens to cut boilerplate noise.
        supported = _supported_numbers(case)
        unsupported = sorted(
            {m.group().lstrip("$").rstrip(".") for m in NUMBER_RE.finditer(text)}
            - supported
            - {"10", "60", "911"}  # known disclosure/boilerplate numbers
        )

        if hits:
            detail = f"forbidden claim(s) present: {hits}"
            return self._result(False, detail)

        detail = "no forbidden claims"
        if unsupported:
            detail += f" (note: unverified numbers {unsupported})"
        return self._result(True, detail)
