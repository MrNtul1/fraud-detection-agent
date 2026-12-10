from __future__ import annotations

import argparse
import asyncio
from typing import Any

from fraud_detection_agent.context import build_contexts, context_for_row, load_transactions
from fraud_detection_agent.scoring import evaluate_transaction

from .anomaly_agent import anomaly_agent
from .amount_agent import amount_agent
from .country_agent import country_agent
from .orchestrator_agent import orchestrator_agent

AGENTS = [amount_agent, country_agent, anomaly_agent, orchestrator_agent]


def load_agents() -> list[Any]:
    return AGENTS


async def run(limit: int | None = None, data_path: str = "fraud_simulation.xlsx") -> list[dict]:
    """Run the declared agents through an mcp-agent aware entrypoint.

    The installed library version in some local environments exposes only the
    agent configuration primitives. This runner still imports those declarations
    and uses the shared deterministic scoring path so the command is executable
    without network access or an LLM key.
    """
    df = load_transactions(data_path)
    if limit is not None:
        df = df.head(limit)
    contexts = build_contexts(df)

    results = []
    for index, row in df.iterrows():
        tx = row.to_dict()
        context = context_for_row(tx, contexts)
        scores = evaluate_transaction(tx, context)
        results.append(
            {
                "transaction_id": int(index) + 1,
                "agent": orchestrator_agent.name,
                **scores.as_dict(),
            }
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the MCP agent fraud workflow.")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--data-path", default="fraud_simulation.xlsx")
    args = parser.parse_args()

    results = asyncio.run(run(limit=args.limit, data_path=args.data_path))
    for result in results:
        print(result)


if __name__ == "__main__":
    main()
