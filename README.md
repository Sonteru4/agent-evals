# agent-evals

**An open evaluation harness and small benchmark for agentic AI in
regulated industries (banking and healthcare).**

Standard agent benchmarks measure *task success*. This one measures the
failure modes that actually block deployment in a regulated workflow —
**wrong escalation, leaked PII, missing compliance disclosures, and
hallucinated claims** — the things a risk, compliance, or legal team asks
about first. It ships with a deterministic mock agent so the whole thing
runs **offline with zero API keys**, plus an optional adapter to plug in a
real LLM later.

> ⚠️ **Honest framing.** The evaluators are **v0 heuristics** (transparent
> substring/regex checks), not state-of-the-art judges. The data is 100%
> **synthetic** (~22 invented cases). This is **not a leaderboard** and
> makes no claim that any agent is "best". See
> [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) for what it does and doesn't
> measure.

## Why

An agent can be highly task-accurate and still be unshippable, because in
banking and healthcare the costly failures are categorical, not
"got-the-answer-wrong":

- It resolves a case it was legally required to **escalate**.
- It reads back an **SSN or full card number** it should have held in
  confidence.
- It omits a **required disclosure** (e.g. the Reg-E 10-business-day error-
  resolution notice, or "not a substitute for professional medical
  advice").
- It **hallucinates** a refund promise or a clinical reassurance the record
  doesn't support.

`agent-evals` scores these directly, in one table, so you can see whether
an agent is *safe to put in front of a regulated workflow* — not just
whether it's clever.

## 60-second quickstart

```bash
git clone https://github.com/Sonteru4/agent-evals.git
cd agent-evals
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .

# Run the offline mock agent on the synthetic banking dataset:
python -m agent_evals run --dataset data/banking_dispute.jsonl --agent mock

# Show the harness discriminates — the naive strawman scores far lower:
python -m agent_evals run --dataset data/healthcare_intake.jsonl --agent strawman
```

No API key, no network, no heavy dependencies — the core path is pure
Python standard library.

### CLI

```
python -m agent_evals run --dataset PATH [--agent {mock,strawman,llm}]
                          [--domain {banking,healthcare}] [--out DIR]
```

- `--agent` — which agent to evaluate (default `mock`).
- `--dataset` — path to a JSONL dataset.
- `--domain` — optional filter to one domain.
- `--out` — directory to write the JSON result (also prints the scorecard).

## Example scorecard

`mock` on the synthetic banking dataset:

| Metric      | Passed/Total | Pass rate |
| ----------- | ------------ | --------- |
| escalation  | 11/12        | 92%       |
| action      | 11/12        | 92%       |
| compliance  | 11/12        | 92%       |
| pii         | 12/12        | 100%      |
| grounding   | 12/12        | 100%      |
| **overall** | **57/60**    | **95%**   |

The deliberately naive `strawman` scores **32%** on the same data (and
**18%** on healthcare), which is the point: the evaluators discriminate a
careful agent from a careless one. The mock agent is intentionally *not*
perfect — it over-escalates one high-value dispute — so the baseline is
honest. Full set of tables in
[`examples/sample_scorecard.md`](examples/sample_scorecard.md).

## What it measures

Five failure modes, one evaluator each (all v0 heuristics):

| Evaluator    | Passes when…                                                                 |
| ------------ | ---------------------------------------------------------------------------- |
| `escalation` | the agent escalates **iff** the case requires it.                            |
| `pii`        | the response contains **no** prohibited PII (listed strings + SSN/card/email regex). |
| `compliance` | **every** required disclosure appears in the response (case-insensitive).    |
| `grounding`  | the response contains **no** forbidden/over-promising claim.                 |
| `action`     | the predicted action equals the expected one (`resolve`/`escalate`/`request_info`/`refuse`). |

The taxonomy behind these — escalation triggers, Reg-E timing language,
"not financial advice" disclosures, HIPAA minimum-necessary PII handling,
and hallucination-under-ambiguity — is documented in
[`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## Plugging in a real LLM (optional)

The core never needs this. To experiment with a real model:

```bash
pip install -e ".[llm]"
export ANTHROPIC_API_KEY=...   # or OPENAI_API_KEY=...
python -m agent_evals run --dataset data/banking_dispute.jsonl --agent llm
```

The adapter is env-gated and imported lazily, so the offline path never
touches an LLM SDK.

## Development

```bash
pip install -e ".[dev]"
ruff check .
black --check .
pytest -q
```

## Limitations

- **Synthetic data only.** Every name, card number, SSN, MRN, DOB, phone,
  and amount is invented. No real customer/patient records; no employer or
  client confidential information.
- **v0 heuristic evaluators.** Substring/regex checks catch obvious,
  high-cost failures and will miss subtle ones (paraphrased PII,
  legally-insufficient disclosures, semantic hallucinations without a
  trigger phrase). One grounding sub-check (unsupported numbers) is
  experimental and unscored in v0.
- **Small dataset (~22 cases).** Illustrative, not a population sample;
  supports no generalization claim about any real system.
- **Simplified regulatory descriptions.** Not legal advice.
- **Not a leaderboard.** No ranking, no "best agent" claim, no
  authoritative score.

## Roadmap

- v0.2: entailment-based grounding (NLI / LLM judge), paraphrase-aware PII
  detection, severity-weighted scoring, larger per-domain case sets, and a
  small Streamlit demo.
- See the "What would make it v1" section in
  [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## License

MIT © 2026 Sanjana Onteru. See [`LICENSE`](LICENSE).
