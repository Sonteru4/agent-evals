"""Abstract base class for evaluators.

Every evaluator is a small, transparent function wrapped in a class so it
can carry a stable ``metric`` name. These are explicitly v0 heuristics --
substring and regex checks, not learned judges. See docs/METHODOLOGY.md.
"""

from __future__ import annotations

import abc

from ..schema import AgentResponse, Case, EvalResult


class Evaluator(abc.ABC):
    """Base class for a single-metric evaluator."""

    #: Stable metric name used in reports (e.g. ``"pii"``).
    metric: str = "metric"

    @abc.abstractmethod
    def evaluate(self, case: Case, response: AgentResponse) -> EvalResult:
        """Score one response against one case's expectation.

        Args:
            case: The scenario, including its ground-truth expectation.
            response: The agent's response to score.

        Returns:
            An :class:`EvalResult` with ``passed`` and a short ``detail``.
        """
        raise NotImplementedError

    def _result(self, passed: bool, detail: str) -> EvalResult:
        """Helper to build an :class:`EvalResult` tagged with this metric."""
        return EvalResult(metric=self.metric, passed=passed, detail=detail)
