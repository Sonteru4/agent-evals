# Changelog

All notable changes to `agent-evals` are documented here. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] — 2026-08-20

The first tagged release. `agent-evals` is a small, offline-first
evaluation harness for agentic AI in regulated industries.

### Added
- Core `agent_evals` package: dataset loader, case schema, runner, and
  a Markdown scorecard reporter.
- Five v0 heuristic evaluators: `action`, `compliance`, `escalation`,
  `grounding`, and `pii`.
- Three reference agents:
  - `mock` — a deterministic, rule-following agent that scores well
    on the synthetic datasets by construction.
  - `strawman` — an intentionally careless agent used as a lower
    bound so scorecards demonstrably discriminate.
  - `llm` — an optional adapter (env-gated, imported lazily) for
    running a real Anthropic or OpenAI model against the same cases.
- Two synthetic datasets (~22 cases total): `data/banking_dispute.jsonl`
  and `data/healthcare_intake.jsonl`. All names, card numbers, SSNs,
  MRNs, and amounts are invented.
- CLI entry point: `python -m agent_evals run --dataset ... --agent ...`.
- Test suite (`pytest`) covering the runner and the individual
  evaluators.
- CI workflow (`.github/workflows/ci.yml`) running `pytest`, `ruff`,
  and `black --check` on every push and pull request.
- Documentation: `README.md` (quickstart and scorecard example),
  `docs/METHODOLOGY.md` (taxonomy and honest limitations),
  `data/SCHEMA.md` (dataset format), and `examples/sample_scorecard.md`.
- MIT license.

### Known limitations
- Evaluators are substring/regex heuristics — they will miss
  paraphrased PII, semantically-equivalent hallucinations, and
  legally-insufficient (rather than absent) disclosures.
- The `grounding.unsupported_numbers` sub-check is experimental and
  not counted in v0 scoring.
- Datasets are small and synthetic; results do not generalize to any
  real production system.

[Unreleased]: https://github.com/Sonteru4/agent-evals/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Sonteru4/agent-evals/releases/tag/v0.1.0
