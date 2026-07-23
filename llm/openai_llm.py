from __future__ import annotations

import os
from typing import Optional

from openai import AsyncOpenAI

from .base import BaseLLM
from ._openai_loop import run_openai_tool_loop


class OpenAILLM(BaseLLM):
    provider = "openai"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = AsyncOpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            base_url=base_url,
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