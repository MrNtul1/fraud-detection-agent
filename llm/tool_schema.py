"""Centralized fraud-detection tool schema and executor map.

This is the single source of truth for the LLM function-calling tools. Every
provider wrapper reads from here and adapts the canonical (OpenAI format)
definitions to its own wire format.
"""
from __future__ import annotations

import json
from typing import Any, Callable, Dict, List

from tools.rules_tools import check_amount, check_country
from tools.anomaly_tools import check_anomaly


def check_velocity(transactions_last_hour: int) -> int:
    """Risk score based on transaction frequency in the last hour (0-3)."""
    if transactions_last_hour > 10:
        return 3
    if transactions_last_hour > 5:
        return 2
    return 0


def check_anomaly_score(amount: float) -> int:
    """Normalize the string anomaly verdict into a 0/3 risk score."""
    return 3 if check_anomaly(amount) == "ANOMALY" else 0


# Canonical OpenAI-format tool definitions
TOOLS: List[Dict[str, Any]] = [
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

TOOL_MAP: Dict[str, Callable[..., Any]] = {
    "check_amount_tool": check_amount,
    "check_country_tool": check_country,
    "check_anomaly_tool": check_anomaly_score,
    "check_velocity_tool": check_velocity,
}


def to_anthropic_tools() -> List[Dict[str, Any]]:
    """Convert canonical tools into Anthropic's input_schema format."""
    return [
        {
            "name": t["function"]["name"],
            "description": t["function"]["description"],
            "input_schema": t["function"]["parameters"],
        }
        for t in TOOLS
    ]


def to_gemini_declarations() -> List[Dict[str, Any]]:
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