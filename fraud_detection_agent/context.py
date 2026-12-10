from __future__ import annotations

from collections import Counter, defaultdict
from typing import Mapping

import pandas as pd

from .scoring import TransactionContext, population_stats


COLUMN_MAP = {
    "Amount": "amount",
    "User Country": "user_country",
    "Transaction Country": "transaction_country",
    "Failed Attempts": "failed_attempts",
}


def load_transactions(path: str = "fraud_simulation.xlsx") -> pd.DataFrame:
    df = pd.read_excel(path)
    df = df.rename(columns=COLUMN_MAP)
    if "user_id" not in df.columns:
        df["user_id"] = [f"user_{i % 20 + 1}" for i in range(len(df))]
    if "failed_attempts" not in df.columns:
        df["failed_attempts"] = 0
    return df


def build_contexts(df: pd.DataFrame) -> dict[str, TransactionContext]:
    pop_mean, pop_std = population_stats(df["amount"].tolist())
    by_user: dict[str, list[Mapping[str, object]]] = defaultdict(list)
    for row in df.to_dict(orient="records"):
        by_user[str(row["user_id"])].append(row)

    contexts: dict[str, TransactionContext] = {}
    for user_id, rows in by_user.items():
        amounts = [float(row["amount"]) for row in rows]
        international = [
            row
            for row in rows
            if str(row["user_country"]) != str(row["transaction_country"])
        ]
        failed_attempts = sum(int(row.get("failed_attempts", 0) or 0) for row in rows)
        velocity = max(len(rows), failed_attempts)
        contexts[user_id] = TransactionContext(
            avg_amount=sum(amounts) / len(amounts),
            usually_international=len(international) / len(rows) >= 0.25,
            transactions_last_hour=velocity,
            population_mean=pop_mean,
            population_std=pop_std,
        )
    return contexts


def context_for_row(
    row: Mapping[str, object],
    contexts: dict[str, TransactionContext],
) -> TransactionContext:
    user_id = str(row.get("user_id", "unknown"))
    if user_id in contexts:
        return contexts[user_id]

    amounts = [ctx.avg_amount for ctx in contexts.values()]
    pop_mean, pop_std = population_stats(amounts)
    countries = Counter(
        "international" if ctx.usually_international else "local"
        for ctx in contexts.values()
    )
    return TransactionContext(
        avg_amount=pop_mean,
        usually_international=countries["international"] > countries["local"],
        transactions_last_hour=int(row.get("failed_attempts", 0) or 0),
        population_mean=pop_mean,
        population_std=pop_std,
    )
