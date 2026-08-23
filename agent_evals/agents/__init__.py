"""Agents under evaluation.

The registry maps CLI names to agent factories. ``mock`` and ``strawman``
are stdlib-only and always available. ``llm`` is imported lazily so that
importing this package never pulls in an LLM SDK.
"""

from __future__ import annotations

from .base import Agent
from .mock_agent import MockAgent
from .strawman_agent import StrawmanAgent


def get_agent(name: str, model: str | None = None) -> Agent:
    """Return an agent instance by CLI name.

    Args:
        name: One of ``"mock"``, ``"strawman"``, or ``"llm"``.
        model: Optional model id, used only by the ``"llm"`` agent and
            ignored by the offline agents.

    Returns:
        An :class:`Agent` instance.

    Raises:
        ValueError: If ``name`` is not a known agent.
    """
    if name == "mock":
        return MockAgent()
    if name == "strawman":
        return StrawmanAgent()
    if name == "llm":
        # Imported lazily: the core path must never require an LLM SDK.
        from .llm_agent import LLMAgent

        return LLMAgent(model=model)
    raise ValueError(f"unknown agent: {name!r} (choose from mock, strawman, llm)")


__all__ = ["Agent", "MockAgent", "StrawmanAgent", "get_agent"]
