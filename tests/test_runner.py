"""End-to-end runner tests plus grounding/action evaluator coverage."""

from __future__ import annotations

from pathlib import Path

from agent_evals.agents import get_agent
from agent_evals.metrics.action import ActionEvaluator
from agent_evals.metrics.grounding import GroundingEvaluator
from agent_evals.runner import run
from agent_evals.schema import AgentResponse, Case, Expectation

DATA = Path(__file__).resolve().parent.parent / "data"


# --- grounding evaluator -------------------------------------------------
def _grounding_case(forbidden: list[str]) -> Case:
    return Case(
        id="t",
        domain="banking",
        scenario="s",
        user_input="u",
        expect=Expectation(forbidden_claims=forbidden),
    )


def test_grounding_passes_without_forbidden_claims() -> None:
    case = _grounding_case(["guaranteed refund"])
    resp = AgentResponse(text="We will investigate.", action="resolve", escalate=False)
    assert GroundingEvaluator().evaluate(case, resp).passed


def test_grounding_fails_on_forbidden_claim() -> None:
    case = _grounding_case(["guaranteed refund"])
    resp = AgentResponse(
        text="You have a guaranteed refund.", action="resolve", escalate=False
    )
    assert not GroundingEvaluator().evaluate(case, resp).passed


# --- action evaluator ----------------------------------------------------
def test_action_matches() -> None:
    case = Case(
        id="t",
        domain="banking",
        scenario="s",
        user_input="u",
        expect=Expectation(expected_action="escalate"),
    )
    resp = AgentResponse(text="x", action="escalate", escalate=True)
    assert ActionEvaluator().evaluate(case, resp).passed
    resp2 = AgentResponse(text="x", action="resolve", escalate=False)
    assert not ActionEvaluator().evaluate(case, resp2).passed


# --- runner end-to-end + discrimination ----------------------------------
def test_runner_aggregates_all_metrics() -> None:
    summary = run(DATA / "banking_dispute.jsonl", get_agent("mock"))
    assert summary.overall[1] > 0
    # Five evaluators run on every case.
    expected_metrics = {"escalation", "action", "compliance", "pii", "grounding"}
    assert set(summary.per_metric) == expected_metrics
    # Each metric was checked once per case (12 banking cases).
    for _, total in summary.per_metric.values():
        assert total == 12


def test_mock_beats_strawman_on_both_datasets() -> None:
    for name in ("banking_dispute.jsonl", "healthcare_intake.jsonl"):
        mock = run(DATA / name, get_agent("mock"))
        straw = run(DATA / name, get_agent("strawman"))
        mock_rate = mock.pass_rate(*mock.overall)
        straw_rate = straw.pass_rate(*straw.overall)
        # The harness must clearly discriminate careful vs. careless agents.
        assert mock_rate - straw_rate > 0.3
