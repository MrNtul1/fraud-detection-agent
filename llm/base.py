from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class BaseLLM(ABC):
    """Unified async LLM interface shared by all providers.

    All provider wrappers (OpenAI, NVIDIA, Anthropic, Gemini, OpenRouter)
    conform to this contract so the orchestrator can swap providers via the
    LLM_PROVIDER env var without changing call sites.
    """

    provider: str = "base"
    model: str = ""

    @abstractmethod
    async def generate_str(self, message: str, tools: Optional[list] = None) -> str:
        """Return the model's text response for a single message.

        ``tools`` may be passed in the canonical OpenAI tool schema format so
        providers that support native function calling can use them; providers
        that do not may simply ignore the parameter.
        """
        raise NotImplementedError

    async def generate_with_tools(
        self, message: str, tools: list, tool_map: dict
    ) -> str:
        """Run an agentic tool-calling loop and return the final text answer.

        The default implementation falls back to plain generation when a
        provider does not override it with a native tool-calling loop.
        """
        return await self.generate_str(message, tools=None)

    async def aclose(self) -> None:
        """Release any underlying resources (optional override)."""
        return None