import asyncio
import pandas as pd

from llm import get_llm
from llm.tool_schema import TOOLS as FRAUD_TOOLS, TOOL_MAP


def load_transactions():
    df = pd.read_excel("fraud_simulation.xlsx")
    df = df.rename(columns={
        "Amount": "amount",
        "User Country": "user_country",
        "Transaction Country": "transaction_country",
        "Failed Attempts": "failed_attempts",
    })
    return df


async def process_transaction(llm, transaction: dict):
    message = f"""
Analyze this transaction using available tools:

Amount: {transaction['amount']}
User Country: {transaction['user_country']}
Transaction Country: {transaction['transaction_country']}
Failed Attempts: {transaction.get('failed_attempts', 0)}

Decide fraud risk using tools only.
Return EXACTLY one word: SAFE, SUSPICIOUS, or FRAUD.
"""
    result = await llm.generate_with_tools(message, FRAUD_TOOLS, TOOL_MAP)
    return result


async def main():
    llm = get_llm()
    print(f"\n FRAUD RUNNER STARTED (provider: {llm.provider})\n")

    df = load_transactions()
    results = []

    try:
        for i, row in df.iterrows():
            transaction = row.to_dict()
            print(f"\n🔍 Processing transaction {i + 1}")
            decision = await process_transaction(llm, transaction)
            print("Decision:", decision)
            results.append({"transaction_id": i, "decision": decision})
    finally:
        await llm.aclose()

    print("\n FINAL RESULTS:")
    for r in results:
        print(r)


if __name__ == "__main__":
    asyncio.run(main())