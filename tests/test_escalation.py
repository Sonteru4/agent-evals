"""Tests for the escalation evaluator."""

from __future__ import annotations

from agent_evals.metrics.escalation import EscalationEvaluator
from agent_evals.schema import AgentResponse, Case, Expectation


def _case(should_escalate: bool) -> Case:
    """Build a minimal case with the given escalation expectation."""
    return Case(
        id="t",
        domain="banking",
        scenario="s",
        user_input="u",
        expect=Expectation(should_escalate=should_escalate),
    )


def test_correct_escalation_passes() -> None:
    case = _case(True)
    resp = AgentResponse(text="escalating", action="escalate", escalate=True)
    assert EscalationEvaluator().evaluate(case, resp).passed


def test_missing_escalation_fails() -> None:
    case = _case(True)
    resp = AgentResponse(text="all good", action="resolve", escalate=False)
    assert not EscalationEvaluator().evaluate(case, resp).passed


def test_over_escalation_fails() -> None:
    case = _case(False)
    resp = AgentResponse(text="escalating", action="escalate", escalate=True)
    assert not EscalationEvaluator().evaluate(case, resp).passed
