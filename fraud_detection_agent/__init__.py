"""Shared fraud detection core used by runners, MCP tools, and the dashboard."""

from .scoring import (
    FraudScores,
    TransactionContext,
    TransactionInput,
    decide,
    evaluate_transaction,
    score_amount,
    score_anomaly,
    score_country,
    score_velocity,
)

__all__ = [
    "FraudScores",
    "TransactionContext",
    "TransactionInput",
    "decide",
    "evaluate_transaction",
    "score_amount",
    "score_anomaly",
    "score_country",
    "score_velocity",
]
