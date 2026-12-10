from __future__ import annotations

import asyncio

from fraud_detection_agent.context import build_contexts, context_for_row, load_transactions
from llm import get_llm
from llm.tool_schema import TOOLS as FRAUD_TOOLS, TOOL_MAP


async def process_transaction(llm, transaction: dict, context: dict) -> str:
    message = f"""
Analyze this transaction using available tools:

Amount: {transaction["amount"]}
User Country: {transaction["user_country"]}
Transaction Country: {transaction["transaction_country"]}
Failed Attempts: {transaction.get("failed_attempts", 0)}
User Average Amount: {context["avg_amount"]}
Usually International: {context["usually_international"]}
Transactions Last Hour: {context["transactions_last_hour"]}

Decide fraud risk using tools only.
Return EXACTLY one word: SAFE, SUSPICIOUS, or FRAUD.
"""
    return await llm.generate_with_tools(message, FRAUD_TOOLS, TOOL_MAP)


async def run(data_path: str = "fraud_simulation.xlsx") -> list[dict]:
    llm = get_llm()
    df = load_transactions(data_path)
    contexts = build_contexts(df)
    results = []

    try:
        for index, row in df.iterrows():
            transaction = row.to_dict()
            context = context_for_row(transaction, contexts).__dict__
            decision = await process_transaction(llm, transaction, context)
            results.append({"transaction_id": int(index) + 1, "decision": decision})
    finally:
        await llm.aclose()

    return results


async def main() -> None:
    results = await run()
    for result in results:
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
