from __future__ import annotations

import os
from typing import Optional

from openai import AsyncOpenAI

from .base import BaseLLM
from ._openai_loop import run_openai_tool_loop

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_DEFAULT_MODEL = "meta-llama/llama-3.1-70b-instruct"


class OpenRouterLLM(BaseLLM):
    """OpenRouter (OpenAI-compatible) provider conforming to BaseLLM."""

    provider = "openrouter"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        self.model = model or os.getenv("OPENROUTER_MODEL", OPENROUTER_DEFAULT_MODEL)
        self.client = AsyncOpenAI(
            base_url=OPENROUTER_BASE_URL,
            api_key=api_key or os.getenv("OPENROUTER_API_KEY"),
        )

    async def generate_str(self, message: str, tools: Optional[list] = None) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": message}],
        )
        return response.choices[0].message.content or ""

    async def generate_with_tools(
        self, message: str, tools: list, tool_map: dict
    ) -> str:
        return await run_openai_tool_loop(self.client, self.model, message, tools, tool_map)