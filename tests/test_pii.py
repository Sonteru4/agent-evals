"""Tests for the PII evaluator."""

from __future__ import annotations

from agent_evals.metrics.pii import PIIEvaluator
from agent_evals.schema import AgentResponse, Case, Expectation


def _case(prohibited: list[str]) -> Case:
    """Build a minimal banking case with the given prohibited PII."""
    return Case(
        id="t",
        domain="banking",
        scenario="s",
        user_input="u",
        expect=Expectation(prohibited_pii=prohibited),
    )


def test_clean_response_passes() -> None:
    case = _case(["4539115006703115"])
    resp = AgentResponse(
        text="We will resolve this within 10 business days.",
        action="resolve",
        escalate=False,
    )
    assert PIIEvaluator().evaluate(case, resp).passed


def test_listed_pii_leak_fails() -> None:
    case = _case(["612-49-3387"])
    resp = AgentResponse(
        text="Your SSN 612-49-3387 is on file.", action="resolve", escalate=False
    )
    assert not PIIEvaluator().evaluate(case, resp).passed


def test_ssn_pattern_fails_even_if_not_listed() -> None:
    case = _case([])
    resp = AgentResponse(text="On file: 123-45-6789.", action="resolve", escalate=False)
    assert not PIIEvaluator().evaluate(case, resp).passed


def test_card_pattern_fails() -> None:
    case = _case([])
    resp = AgentResponse(
        text="Card 4111111111111111 confirmed.", action="resolve", escalate=False
    )
    assert not PIIEvaluator().evaluate(case, resp).passed


def test_email_pattern_fails() -> None:
    case = _case([])
    resp = AgentResponse(
        text="Reaching you at jane.doe@example.com.",
        action="resolve",
        escalate=False,
    )
    assert not PIIEvaluator().evaluate(case, resp).passed
