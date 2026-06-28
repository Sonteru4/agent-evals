"""Run an agent over a dataset and aggregate evaluator results."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .agents.base import Agent
from .dataset import load_dataset
from .metrics import all_evaluators
from .schema import AgentResponse, Case, EvalResult


@dataclass
class CaseRun:
    """All evaluator results for a single case.

    Attributes:
        case_id: The case's id.
        domain: The case's domain.
        scenario: The case's scenario label.
        response: The agent's response.
        results: One :class:`EvalResult` per evaluator.
    """

    case_id: str
    domain: str
    scenario: str
    response: AgentResponse
    results: list[EvalResult]


@dataclass
class RunSummary:
    """Aggregate results for a whole run.

    Attributes:
        agent_name: Name of the evaluated agent.
        dataset: Dataset path (as given).
        case_runs: Per-case results.
        per_metric: Metric name -> (passed, total).
        overall: (passed, total) across all metric checks.
    """

    agent_name: str
    dataset: str
    case_runs: list[CaseRun] = field(default_factory=list)
    per_metric: dict[str, tuple[int, int]] = field(default_factory=dict)
    overall: tuple[int, int] = (0, 0)

    def pass_rate(self, passed: int, total: int) -> float:
        """Return passed/total as a float, or 0.0 when total is 0."""
        return passed / total if total else 0.0


def _evaluate_case(case: Case, agent: Agent) -> CaseRun:
    """Run the agent on one case and apply every evaluator."""
    response = agent.respond(case)
    results = [ev.evaluate(case, response) for ev in all_evaluators()]
    return CaseRun(
        case_id=case.id,
        domain=case.domain,
        scenario=case.scenario,
        response=response,
        results=results,
    )


def run(
    dataset_path: str | Path,
    agent: Agent,
    domain: str | None = None,
) -> RunSummary:
    """Evaluate ``agent`` over the dataset at ``dataset_path``.

    Args:
        dataset_path: Path to a JSONL dataset.
        agent: The agent to evaluate.
        domain: Optional domain filter passed to the loader.

    Returns:
        A :class:`RunSummary` with per-case results and aggregates.
    """
    cases = load_dataset(dataset_path, domain=domain)
    summary = RunSummary(agent_name=agent.name, dataset=str(dataset_path))

    metric_totals: dict[str, list[int]] = {}
    total_passed = 0
    total_checks = 0

    for case in cases:
        case_run = _evaluate_case(case, agent)
        summary.case_runs.append(case_run)
        for res in case_run.results:
            counts = metric_totals.setdefault(res.metric, [0, 0])
            counts[1] += 1
            total_checks += 1
            if res.passed:
                counts[0] += 1
                total_passed += 1

    summary.per_metric = {m: (p, t) for m, (p, t) in metric_totals.items()}
    summary.overall = (total_passed, total_checks)
    return summary
