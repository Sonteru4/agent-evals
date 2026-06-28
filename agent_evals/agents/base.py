"""Abstract base class for agents under evaluation."""

from __future__ import annotations

import abc

from ..schema import AgentResponse, Case


class Agent(abc.ABC):
    """Base class for anything that can answer a :class:`Case`.

    Subclasses implement :meth:`respond`. The harness treats every agent
    identically: it passes a case in and reads an :class:`AgentResponse`
    out.
    """

    #: Short name used in reports and result filenames.
    name: str = "agent"

    @abc.abstractmethod
    def respond(self, case: Case) -> AgentResponse:
        """Produce a response for a single case.

        Args:
            case: The scenario to handle.

        Returns:
            The agent's :class:`AgentResponse`.
        """
        raise NotImplementedError
