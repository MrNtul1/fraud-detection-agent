"""Shared agentic tool-calling loop for OpenAI-compatible clients.

OpenAI, NVIDIA, and OpenRouter all speak the OpenAI Chat Completions API
(including the ``tools`` / ``tool_calls`` shape), so the orchestration loop is
identical across them.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from .tool_schema import serialize_tool_result

logger = logging.getLogger(__name__)


async def run_openai_tool_loop(
    client: Any,
    model: str,
    message: str,
    tools: list,
    tool_map: dict,
    max_iterations: int = 10,
) -> str:
    """Run an OpenAI-compatible function-calling loop and return final text."""
    messages: list = [{"role": "user", "content": message}]
    for _ in range(max_iterations):
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return (msg.content or "").strip()

        messages.append(msg.model_dump())
        for tool_call in msg.tool_calls:
            name = tool_call.function.name
            raw_args = tool_call.function.arguments or "{}"
            try:
                args = json.loads(raw_args)
            except json.JSONDecodeError:
                logger.warning("Malformed tool args for %s: %s", name, raw_args)
                args = {}
            func = tool_map.get(name)
            if func is None:
                result = f"Unknown tool: {name}"
            else:
                try:
                    result = func(**args)
                except Exception as exc:
                    result = f"Tool error: {exc}"
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": serialize_tool_result(result),
                }
            )

    return "SUSPICIOUS"