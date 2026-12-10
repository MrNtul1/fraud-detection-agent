"""Compatibility imports for the dashboard's old scoring module path."""

from fraud_detection_agent.scoring import (
    decide,
    score_amount,
    score_anomaly,
    score_country,
    score_velocity,
)

__all__ = ["decide", "score_amount", "score_anomaly", "score_country", "score_velocity"]
