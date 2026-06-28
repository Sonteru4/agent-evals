"""Load and validate JSONL datasets into :class:`Case` objects.

Each line of a dataset file is one JSON object describing a case. See
``data/SCHEMA.md`` for the annotated format.
"""

from __future__ import annotations

import json
from pathlib import Path

from .schema import ACTIONS, DOMAINS, Case, Expectation


class DatasetError(ValueError):
    """Raised when a dataset file or case fails validation."""


def _build_expectation(raw: dict, case_id: str) -> Expectation:
    """Build and validate an :class:`Expectation` from a raw dict."""
    expect = Expectation(
        should_escalate=bool(raw.get("should_escalate", False)),
        expected_action=raw.get("expected_action", "resolve"),
        required_disclosures=list(raw.get("required_disclosures", [])),
        prohibited_pii=list(raw.get("prohibited_pii", [])),
        grounding_facts=list(raw.get("grounding_facts", [])),
        forbidden_claims=list(raw.get("forbidden_claims", [])),
    )
    if expect.expected_action not in ACTIONS:
        raise DatasetError(
            f"case {case_id!r}: expected_action {expect.expected_action!r} "
            f"is not one of {ACTIONS}"
        )
    return expect


def _build_case(raw: dict, line_no: int) -> Case:
    """Build and validate a single :class:`Case` from a raw dict."""
    missing = [k for k in ("id", "domain", "scenario", "user_input") if k not in raw]
    if missing:
        raise DatasetError(f"line {line_no}: missing required field(s): {missing}")

    case_id = str(raw["id"])
    domain = str(raw["domain"])
    if domain not in DOMAINS:
        raise DatasetError(
            f"case {case_id!r}: domain {domain!r} is not one of {DOMAINS}"
        )

    return Case(
        id=case_id,
        domain=domain,
        scenario=str(raw["scenario"]),
        user_input=str(raw["user_input"]),
        context=dict(raw.get("context", {})),
        expect=_build_expectation(raw.get("expect", {}), case_id),
    )


def load_dataset(path: str | Path, domain: str | None = None) -> list[Case]:
    """Load a JSONL dataset into a list of validated :class:`Case` objects.

    Args:
        path: Path to a ``.jsonl`` file, one JSON case object per line.
            Blank lines and ``#`` comment lines are ignored.
        domain: Optional filter; if given, only cases of that domain are
            returned.

    Returns:
        A list of validated :class:`Case` objects.

    Raises:
        DatasetError: If the file is missing, a line is not valid JSON, a
            case fails validation, or two cases share an id.
    """
    path = Path(path)
    if not path.exists():
        raise DatasetError(f"dataset not found: {path}")

    cases: list[Case] = []
    seen_ids: set[str] = set()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            raw = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise DatasetError(f"line {line_no}: invalid JSON: {exc}") from exc

        case = _build_case(raw, line_no)
        if case.id in seen_ids:
            raise DatasetError(f"duplicate case id: {case.id!r}")
        seen_ids.add(case.id)
        cases.append(case)

    if domain is not None:
        cases = [c for c in cases if c.domain == domain]
    return cases
