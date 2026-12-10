"""Centralized fraud-detection tool schema and executor map.

Every provider wrapper reads from here and adapts the canonical (OpenAI format)
definitions to its own wire format.
"""
from __future__ import annotations

import json
from typing import Any, Callable

from fraud_detection_agent.scoring import score_amount, score_anomaly, score_country, score_velocity


def check_amount(amount: float, avg_amount: float) -> int:
    return score_amount(amount, avg_amount)


def check_country(user_country: str, transaction_country: str, usually_international: bool) -> int:
    return score_country(user_country, transaction_country, usually_international)


def check_velocity(transactions_last_hour: int) -> int:
    return score_velocity(transactions_last_hour)


def check_anomaly_score(amount: float) -> int:
    return score_anomaly(amount)


# Canonical OpenAI-format tool definitions
TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "check_amount_tool",
            "description": (
                "Compare a transaction amount to the user's average. "
                "Returns a risk score 0-3."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "avg_amount": {"type": "number"},
                },
                "required": ["amount", "avg_amount"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_country_tool",
            "description": (
                "Check country mismatch between user and transaction. "
                "Returns a risk score 0-3."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_country": {"type": "string"},
                    "transaction_country": {"type": "string"},
                    "usually_international": {"type": "boolean"},
                },
                "required": [
                    "user_country",
                    "transaction_country",
                    "usually_international",
                ],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_anomaly_tool",
            "description": (
                "Unsupervised ML anomaly detection on the amount. "
                "Returns 3 if anomalous, else 0."
            ),
            "parameters": {
                "type": "object",
                "properties": {"amount": {"type": "number"}},
                "required": ["amount"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_velocity_tool",
            "description": (
                "Check transaction frequency over the last hour. "
                "Returns a risk score 0-3."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "transactions_last_hour": {"type": "integer"},
                },
                "required": ["transactions_last_hour"],
            },
        },
    },
]

TOOL_MAP: dict[str, Callable[..., Any]] = {
    "check_amount_tool": check_amount,
    "check_country_tool": check_country,
    "check_anomaly_tool": check_anomaly_score,
    "check_velocity_tool": check_velocity,
}


def to_anthropic_tools() -> list[dict[str, Any]]:
    """Convert canonical tools into Anthropic's input_schema format."""
    return [
        {
            "name": t["function"]["name"],
            "description": t["function"]["description"],
            "input_schema": t["function"]["parameters"],
        }
        for t in TOOLS
    ]


def to_gemini_declarations() -> list[dict[str, Any]]:
    """Return function declarations in the google-genai dict format.

    Each declaration is a plain dict matching the ``FunctionDeclaration``
    schema (name/description/parameters). The Gemini wrapper passes these to
    ``types.FunctionDeclaration``.
    """
    return [
        {
            "name": t["function"]["name"],
            "description": t["function"]["description"],
            "parameters": t["function"]["parameters"],
        }
        for t in TOOLS
    ]


def serialize_tool_result(result: Any) -> str:
    """Render a tool execution result as a string message for the model."""
    if isinstance(result, (dict, list)):
        return json.dumps(result)
    return str(result)
