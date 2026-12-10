from __future__ import annotations

from dataclasses import dataclass

try:
    from mcp_agent.agents.agent import Agent
except ModuleNotFoundError:

    @dataclass(frozen=True)
    class Agent:  # type: ignore[no-redef]
        name: str
        instruction: str
        server_names: list[str]
