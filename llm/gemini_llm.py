from __future__ import annotations

import os
from typing import Optional

from google import genai
from google.genai import types

from .base import BaseLLM
from .tool_schema import serialize_tool_result


class GeminiLLM(BaseLLM):
    """Gemini wrapper using the current ``google-genai`` SDK.

    The legacy ``google.generativeai`` package configured the API key at import
    time (crashing if the env var was unset). This uses the new SDK and defers
    client creation to ``__init__``.
    """

    provider = "gemini"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        self.client = genai.Client(api_key=api_key or os.getenv("GEMINI_API_KEY"))

    async def generate_str(self, message: str, tools: Optional[list] = None) -> str:
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=message,
        )
        return response.text or ""

    async def generate_with_tools(
        self, message: str, tools: list, tool_map: dict
    ) -> str:
        from .tool_schema import to_gemini_declarations

        declarations = [
            types.FunctionDeclaration(**d) for d in to_gemini_declarations()
        ]
        live_tool = types.Tool(function_declarations=declarations)

        contents: list = [message]
        max_iterations = 10

        for _ in range(max_iterations):
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                tools=[live_tool],
            )

            candidate = response.candidates[0]
            parts = candidate.content.parts
            function_calls = [p for p in parts if p.function_call]

            if not function_calls:
                return (response.text or "").strip()

            contents.append(candidate.content)
            for part in function_calls:
                fc = part.function_call
                func = tool_map.get(fc.name)
                if func is None:
                    result = f"Unknown tool: {fc.name}"
                else:
                    try:
                        result = func(**(dict(fc.args) if fc.args else {}))
                    except Exception as exc:
                        result = f"Tool error: {exc}"
                contents.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=fc.name,
                            response={"result": serialize_tool_result(result)},
                        )
                    )
                )

        return "SUSPICIOUS"