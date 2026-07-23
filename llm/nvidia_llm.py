from __future__ import annotations

import os
from typing import Optional

from openai import AsyncOpenAI

from .base import BaseLLM
from ._openai_loop import run_openai_tool_loop

# NVIDIA NIM hosts OpenAI-compatible model endpoints at integrate.api.nvidia.com
NVIDIA_DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_DEFAULT_MODEL = "nvidia/llama-3.1-nemotron-70b-instruct"


class NvidiaLLM(BaseLLM):
    provider = "nvidia"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> None:
        self.model = model or os.getenv("NVIDIA_MODEL", NVIDIA_DEFAULT_MODEL)
        self.client = AsyncOpenAI(
            api_key=api_key or os.getenv("NVIDIA_API_KEY"),
            base_url=base_url or os.getenv("NVIDIA_BASE_URL", NVIDIA_DEFAULT_BASE_URL),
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