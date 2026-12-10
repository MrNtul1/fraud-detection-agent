import json
from types import SimpleNamespace

import pytest

from llm._openai_loop import run_openai_tool_loop


class Message:
    def __init__(self, content="", tool_calls=None):
        self.content = content
        self.tool_calls = tool_calls or []

    def model_dump(self):
        return {"role": "assistant", "content": self.content, "tool_calls": []}


class FakeCompletions:
    def __init__(self):
        self.calls = 0

    async def create(self, **kwargs):
        self.calls += 1
        if self.calls == 1:
            tool_call = SimpleNamespace(
                id="call_1",
                function=SimpleNamespace(name="score", arguments=json.dumps({"value": 2})),
            )
            return SimpleNamespace(
                choices=[SimpleNamespace(message=Message(tool_calls=[tool_call]))]
            )
        assert kwargs["messages"][-1]["content"] == "4"
        return SimpleNamespace(choices=[SimpleNamespace(message=Message(content="SAFE"))])


@pytest.mark.asyncio
async def test_openai_loop_executes_tool_calls():
    client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))

    result = await run_openai_tool_loop(
        client,
        "model",
        "message",
        tools=[],
        tool_map={"score": lambda value: value * 2},
    )

    assert result == "SAFE"
