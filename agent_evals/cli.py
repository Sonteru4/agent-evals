"""Command-line interface for agent-evals.

Enables both ``python -m agent_evals run ...`` and the ``agent-evals``
console script.
"""

from __future__ import annotations

import argparse
import sys

from .agents import get_agent
from .dataset import DatasetError
from .report import to_markdown, write_results
from .runner import run


def _build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser."""
    parser = argparse.ArgumentParser(
        prog="agent-evals",
        description="Evaluate an agent on regulated-industry failure modes.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="run an agent over a dataset")
    run_p.add_argument("--dataset", required=True, help="path to a JSONL dataset")
    run_p.add_argument(
        "--agent",
        default="mock",
        choices=["mock", "strawman", "llm"],
        help="which agent to evaluate (default: mock)",
    )
    run_p.add_argument(
        "--domain",
        default=None,
        choices=["banking", "healthcare"],
        help="optional domain filter",
    )
    run_p.add_argument(
        "--model",
        default=None,
        help="model id for the llm agent (ignored by mock/strawman)",
    )
    run_p.add_argument(
        "--out",
        default=None,
        help="directory to write the JSON result (optional)",
    )
    return parser


def _cmd_run(args: argparse.Namespace) -> int:
    """Execute the ``run`` subcommand."""
    try:
        agent = get_agent(args.agent, model=args.model)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        summary = run(args.dataset, agent, domain=args.domain)
    except DatasetError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(to_markdown(summary))
    if args.out:
        path = write_results(summary, args.out)
        print(f"\nWrote {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns a process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "run":
        return _cmd_run(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
