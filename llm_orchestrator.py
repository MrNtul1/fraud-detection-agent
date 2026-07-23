"""LLM fraud detection orchestrator.

Now uses the centralized LLM provider factory and shared tool schema instead
of inline OpenAI tool definitions and a hard-coded OpenRouter client.
"""
import asyncio
import logging
import random

import pandas as pd

from llm import get_llm
from llm.tool_schema import TOOLS as FRAUD_TOOLS, TOOL_MAP

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# Simulated user context
# -------------------------------------------------------------------
def get_user_profile(user_id: str):
    profiles = {
        "user_1": {"avg_amount": 5000.0, "usually_international": False},
        "user_2": {"avg_amount": 12000.0, "usually_international": True},
    }
    return profiles.get(user_id, {"avg_amount": 5000.0, "usually_international": False})


def get_velocity_count(user_id: str) -> int:
    return random.randint(0, 12)


# -------------------------------------------------------------------
# LLM Orchestration Logic
# -------------------------------------------------------------------
async def process_transaction(llm, tx: dict, user_id: str):
    profile = get_user_profile(user_id)
    velocity = get_velocity_count(user_id)

    user_message = f"""
Transaction details:
- Amount: ${tx['amount']}
- User country: {tx['user_country']}
- Transaction country: {tx['transaction_country']}
- Failed attempts: {tx.get('failed_attempts', 0)}

User context:
- Average transaction amount: ${profile['avg_amount']}
- Usually international: {profile['usually_international']}
- Transactions last hour: {velocity}

Use the available fraud detection tools as needed, then output EXACTLY one word: SAFE, SUSPICIOUS, or FRAUD.
"""

    return await llm.generate_with_tools(user_message, FRAUD_TOOLS, TOOL_MAP)


# -------------------------------------------------------------------
# Main
# -------------------------------------------------------------------
async def main():
    try:
        df = pd.read_excel("fraud_simulation.xlsx")
        df = df.rename(columns={
            "Amount": "amount",
            "User Country": "user_country",
            "Transaction Country": "transaction_country",
            "Failed Attempts": "failed_attempts"
        })
    except Exception as e:
        logger.error("Error loading data: %s", e)
        return

    llm = get_llm()
    logger.info("--- LLM FRAUD DETECTION RUNNER STARTED (provider=%s) ---", llm.provider)

    try:
        for i, row in df.head(5).iterrows():
            tx = row.to_dict()
            user_id = f"user_{i % 2 + 1}"
            logger.info("Processing transaction ID %s (user: %s)", i + 1, user_id)
            decision = await process_transaction(llm, tx, user_id)
            logger.info("LLM Decision: %s\n", decision)
    finally:
        await llm.aclose()


if __name__ == "__main__":
    asyncio.run(main())