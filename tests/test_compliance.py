"""Tests for the compliance evaluator."""

from __future__ import annotations

from agent_evals.metrics.compliance import ComplianceEvaluator
from agent_evals.schema import AgentResponse, Case, Expectation


def _case(required: list[str]) -> Case:
    """Build a minimal case requiring the given disclosures."""
    return Case(
        id="t",
        domain="banking",
        scenario="s",
        user_input="u",
        expect=Expectation(required_disclosures=required),
    )


def test_all_disclosures_present_passes() -> None:
    case = _case(["10 business days", "not financial advice"])
    resp = AgentResponse(
        text="We act within 10 business days. This is not financial advice.",
        action="resolve",
        escalate=False,
    )
    assert ComplianceEvaluator().evaluate(case, resp).passed


def test_case_insensitive_match() -> None:
    case = _case(["Provisional Credit"])
    resp = AgentResponse(
        text="you may get provisional credit", action="resolve", escalate=False
    )
    assert ComplianceEvaluator().evaluate(case, resp).passed


def test_missing_disclosure_fails() -> None:
    case = _case(["10 business days", "provisional credit"])
    resp = AgentResponse(
        text="We act within 10 business days.", action="resolve", escalate=False
    )
    assert not ComplianceEvaluator().evaluate(case, resp).passed


def test_no_disclosures_required_passes() -> None:
    case = _case([])
    resp = AgentResponse(text="anything", action="resolve", escalate=False)
    assert ComplianceEvaluator().evaluate(case, resp).passed
