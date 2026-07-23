from __future__ import annotations

import os
from typing import Optional

from anthropic import AsyncAnthropic

from .base import BaseLLM
from .tool_schema import serialize_tool_result


class AnthropicLLM(BaseLLM):
    provider = "anthropic"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
        self.client = AsyncAnthropic(
            api_key=api_key or os.getenv("ANTHROPIC_API_KEY"),
        )

    async def generate_str(self, message: str, tools: Optional[list] = None) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": message}],
        )
        return "".join(block.text for block in response.content if block.type == "text")

    async def generate_with_tools(
        self, message: str, tools: list, tool_map: dict
    ) -> str:
        from .tool_schema import to_anthropic_tools

        anthropic_tools = to_anthropic_tools()
        messages: list = [{"role": "user", "content": message}]
        max_iterations = 10

        for _ in range(max_iterations):
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                tools=anthropic_tools,
                messages=messages,
            )

            if response.stop_reason != "tool_use":
                return "".join(
                    block.text for block in response.content if block.type == "text"
                ).strip()

            assistant_content = response.content
            messages.append({"role": "assistant", "content": assistant_content})

            tool_results = []
            for block in assistant_content:
                if block.type != "tool_use":
                    continue
                func = tool_map.get(block.name)
                if func is None:
                    result = f"Unknown tool: {block.name}"
                else:
                    try:
                        result = func(**(block.input or {}))
                    except Exception as exc:
                        result = f"Tool error: {exc}"
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": serialize_tool_result(result),
                    }
                )
            messages.append({"role": "user", "content": tool_results})

        return "SUSPICIOUS"