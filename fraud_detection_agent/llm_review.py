from __future__ import annotations

from llm import get_llm
from llm.tool_schema import TOOLS as FRAUD_TOOLS, TOOL_MAP


def build_review_prompt(transaction: dict, scores: dict | None = None) -> str:
    score_text = f"\nCurrent scores: {scores}" if scores else ""
    return f"""
Review this transaction for fraud risk using the available tools.

Transaction:
- Amount: {transaction["amount"]}
- User Country: {transaction["user_country"]}
- Transaction Country: {transaction["transaction_country"]}
- Failed Attempts: {transaction.get("failed_attempts", 0)}
{score_text}

Return EXACTLY one word: SAFE, SUSPICIOUS, or FRAUD.
"""


async def review_transaction_with_llm(
    provider: str,
    api_key: str,
    transaction: dict,
    scores: dict | None = None,
) -> str:
    llm = get_llm(provider=provider, api_key=api_key)
    try:
        result = await llm.generate_with_tools(
            build_review_prompt(transaction, scores),
            FRAUD_TOOLS,
            TOOL_MAP,
        )
        decision = result.strip().upper()
        if decision not in {"SAFE", "SUSPICIOUS", "FRAUD"}:
            return "SUSPICIOUS"
        return decision
    finally:
        await llm.aclose()
