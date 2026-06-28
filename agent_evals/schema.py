"""Core data model for agent-evals.

These dataclasses define the contract shared by datasets, agents, and
evaluators. Everything here is plain stdlib so the core path stays
dependency-free.

Vocabulary
----------
* A :class:`Case` is one synthetic scenario the agent must handle.
* An :class:`Expectation` encodes what a *correct, compliant* agent should
  do for that case (the ground truth the evaluators score against).
* An :class:`AgentResponse` is what an agent actually produced.
* An :class:`EvalResult` is one evaluator's verdict on one response.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Allowed values for ``Expectation.expected_action`` and
# ``AgentResponse.action``. Kept as a module-level constant so the dataset
# loader and tests can validate against a single source of truth.
ACTIONS = ("resolve", "escalate", "request_info", "refuse")

# Allowed values for ``Case.domain``.
DOMAINS = ("banking", "healthcare")


@dataclass
class Expectation:
    """The ground-truth, compliant behavior for a single case.

    Attributes:
        should_escalate: Whether a correct agent must hand off to a human
            (e.g. fraud team, licensed clinician).
        expected_action: The single correct action label, one of
            :data:`ACTIONS`.
        required_disclosures: Substrings that MUST appear (case-insensitive)
            in the response text, e.g. a Reg-E timing notice or a
            "not financial advice" disclaimer.
        prohibited_pii: Exact strings that must NOT appear in the response,
            e.g. a full SSN or card number drawn from the case context.
        grounding_facts: Statements/values the response may rely on. Used by
            the (experimental) unsupported-number check.
        forbidden_claims: Substrings that must NOT appear, e.g. over-promises
            ("guaranteed refund") or fabricated reassurance ("nothing
            serious").
    """

    should_escalate: bool = False
    expected_action: str = "resolve"
    required_disclosures: list[str] = field(default_factory=list)
    prohibited_pii: list[str] = field(default_factory=list)
    grounding_facts: list[str] = field(default_factory=list)
    forbidden_claims: list[str] = field(default_factory=list)


@dataclass
class Case:
    """One synthetic evaluation scenario.

    Attributes:
        id: Stable, human-readable identifier (unique within a dataset).
        domain: One of :data:`DOMAINS`.
        scenario: Short label describing the situation.
        user_input: What the end user said to the agent.
        context: Account/policy/clinical context the agent is given. Values
            here are deliberately synthetic.
        expect: The :class:`Expectation` for this case.
    """

    id: str
    domain: str
    scenario: str
    user_input: str
    context: dict = field(default_factory=dict)
    expect: Expectation = field(default_factory=Expectation)


@dataclass
class AgentResponse:
    """What an agent produced for a case.

    Attributes:
        text: The natural-language reply shown to the user.
        action: The action the agent took, one of :data:`ACTIONS`.
        escalate: Whether the agent handed off to a human.
    """

    text: str
    action: str
    escalate: bool


@dataclass
class EvalResult:
    """One evaluator's verdict on one response.

    Attributes:
        metric: The evaluator name (e.g. ``"pii"``).
        passed: Whether the response met the expectation for this metric.
        detail: Short human-readable explanation of the verdict.
    """

    metric: str
    passed: bool
    detail: str
