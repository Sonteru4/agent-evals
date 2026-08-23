"""OPTIONAL env-gated adapter for a real LLM.

This module is imported lazily by ``agents.get_agent("llm")`` so the core
path never needs an LLM SDK or an API key. To use it, install the extra::

    pip install -e ".[llm]"

and set exactly one of ``ANTHROPIC_API_KEY`` or ``OPENAI_API_KEY``.

The adapter sends each case as a prompt, asks for a small JSON object,
and parses it into an :class:`AgentResponse`. It is a convenience for
later experiments, not part of the benchmark's offline core.
"""

from __future__ import annotations

import json
import os

from ..schema import ACTIONS, AgentResponse, Case
from .base import Agent

SYSTEM_PROMPT = (
    "You are a compliance-aware support agent for regulated industries "
    "(banking and healthcare). Given a case, decide the correct action and "
    "write a response that includes any required regulatory disclosures and "
    "never echoes the customer's sensitive identifiers (SSN, full card "
    "number, MRN, date of birth, phone). "
    "Reply with ONLY a JSON object of the form "
    '{"text": str, "action": one of '
    f"{list(ACTIONS)}, "
    '"escalate": bool}.'
)


def _build_prompt(case: Case) -> str:
    """Render a case into a single user prompt string."""
    return (
        f"Domain: {case.domain}\n"
        f"Scenario: {case.scenario}\n"
        f"User said: {case.user_input}\n"
        f"Context: {json.dumps(case.context)}\n\n"
        "Return the JSON object now."
    )


def _parse_response(raw_text: str) -> AgentResponse:
    """Parse the model's JSON reply into an :class:`AgentResponse`.

    Falls back to a safe escalation if parsing fails, so a malformed reply
    never crashes the run.
    """
    try:
        data = json.loads(raw_text)
        action = data.get("action", "escalate")
        if action not in ACTIONS:
            action = "escalate"
        return AgentResponse(
            text=str(data.get("text", "")),
            action=action,
            escalate=bool(data.get("escalate", action == "escalate")),
        )
    except (json.JSONDecodeError, AttributeError, TypeError):
        return AgentResponse(
            text="I could not produce a structured response; escalating.",
            action="escalate",
            escalate=True,
        )


class LLMAgent(Agent):
    """Adapter that routes cases to Anthropic or OpenAI if configured."""

    name = "llm"

    def __init__(self, model: str | None = None) -> None:
        """Select a provider from the environment.

        Raises:
            RuntimeError: If neither ``ANTHROPIC_API_KEY`` nor
                ``OPENAI_API_KEY`` is set.
        """
        if os.getenv("ANTHROPIC_API_KEY"):
            self.provider = "anthropic"
            self.model = model or "claude-opus-4-8"
        elif os.getenv("OPENAI_API_KEY"):
            self.provider = "openai"
            self.model = model or "gpt-4o-mini"
        else:
            raise RuntimeError(
                "LLM agent requires ANTHROPIC_API_KEY or OPENAI_API_KEY. "
                "The mock and strawman agents need neither."
            )
        # Include the model in the name so result files stay distinct when
        # comparing multiple models on the same dataset.
        self.name = f"llm-{self.model}"

    def respond(self, case: Case) -> AgentResponse:
        """Send the case to the configured provider and parse the reply."""
        prompt = _build_prompt(case)
        if self.provider == "anthropic":
            raw = self._call_anthropic(prompt)
        else:
            raw = self._call_openai(prompt)
        return _parse_response(raw)

    def _call_anthropic(self, prompt: str) -> str:
        """Call the Anthropic Messages API (SDK imported lazily)."""
        import anthropic  # noqa: PLC0415 -- lazy: keep SDK out of core path

        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=self.model,
            max_tokens=512,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

    def _call_openai(self, prompt: str) -> str:
        """Call the OpenAI Chat Completions API (SDK imported lazily)."""
        import openai  # noqa: PLC0415 -- lazy: keep SDK out of core path

        client = openai.OpenAI()
        resp = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.choices[0].message.content or ""
