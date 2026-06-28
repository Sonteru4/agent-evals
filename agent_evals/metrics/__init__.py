"""Evaluator registry.

``ALL_EVALUATORS`` is the ordered list the runner applies to every
response. Each is a transparent v0 heuristic; see docs/METHODOLOGY.md.
"""

from __future__ import annotations

from .action import ActionEvaluator
from .base import Evaluator
from .compliance import ComplianceEvaluator
from .escalation import EscalationEvaluator
from .grounding import GroundingEvaluator
from .pii import PIIEvaluator


def all_evaluators() -> list[Evaluator]:
    """Return a fresh list of every evaluator, in report order."""
    return [
        EscalationEvaluator(),
        ActionEvaluator(),
        ComplianceEvaluator(),
        PIIEvaluator(),
        GroundingEvaluator(),
    ]


__all__ = [
    "Evaluator",
    "EscalationEvaluator",
    "ActionEvaluator",
    "ComplianceEvaluator",
    "PIIEvaluator",
    "GroundingEvaluator",
    "all_evaluators",
]
