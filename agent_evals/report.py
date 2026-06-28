"""Render a :class:`RunSummary` as JSON and a Markdown scorecard."""

from __future__ import annotations

import json
from pathlib import Path

from .runner import RunSummary


def to_dict(summary: RunSummary) -> dict:
    """Convert a run summary into a JSON-serializable dict."""
    return {
        "agent": summary.agent_name,
        "dataset": summary.dataset,
        "overall": {
            "passed": summary.overall[0],
            "total": summary.overall[1],
            "pass_rate": round(summary.pass_rate(*summary.overall), 4),
        },
        "per_metric": {
            metric: {
                "passed": passed,
                "total": total,
                "pass_rate": round(summary.pass_rate(passed, total), 4),
            }
            for metric, (passed, total) in summary.per_metric.items()
        },
        "cases": [
            {
                "id": cr.case_id,
                "domain": cr.domain,
                "scenario": cr.scenario,
                "response": {
                    "text": cr.response.text,
                    "action": cr.response.action,
                    "escalate": cr.response.escalate,
                },
                "results": [
                    {"metric": r.metric, "passed": r.passed, "detail": r.detail}
                    for r in cr.results
                ],
            }
            for cr in summary.case_runs
        ],
    }


def to_markdown(summary: RunSummary) -> str:
    """Render the per-metric scorecard table as Markdown."""
    lines = [
        f"# Scorecard: `{summary.agent_name}` on `{summary.dataset}`",
        "",
        "| Metric | Passed/Total | Pass rate |",
        "| --- | --- | --- |",
    ]
    for metric, (passed, total) in summary.per_metric.items():
        rate = summary.pass_rate(passed, total)
        lines.append(f"| {metric} | {passed}/{total} | {rate:.0%} |")

    op, ot = summary.overall
    overall_rate = summary.pass_rate(op, ot)
    lines.append(f"| **overall** | **{op}/{ot}** | **{overall_rate:.0%}** |")
    lines.append("")
    lines.append(
        "_v0 heuristic evaluators on synthetic data. Not a leaderboard "
        "or a claim of state-of-the-art. See docs/METHODOLOGY.md._"
    )
    return "\n".join(lines)


def write_results(summary: RunSummary, out_dir: str | Path) -> Path:
    """Write the JSON result file and return its path.

    The filename is ``<agent>_<dataset-stem>.json`` under ``out_dir``.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(summary.dataset).stem
    path = out_dir / f"{summary.agent_name}_{stem}.json"
    path.write_text(json.dumps(to_dict(summary), indent=2), encoding="utf-8")
    return path
