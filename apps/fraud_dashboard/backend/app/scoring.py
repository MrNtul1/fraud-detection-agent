"""
Self-contained scoring logic. Replaces the old scattered rules_tools.py / anomaly.py /
agents/* split — one module, one place to tune thresholds.
"""


def score_amount(amount: float, user_avg_amount: float) -> int:
    if user_avg_amount <= 0:
        return 0
    ratio = amount / user_avg_amount
    if ratio >= 5:
        return 3
    if ratio >= 3:
        return 2
    if ratio >= 1.5:
        return 1
    return 0


def score_country(user_country: str, transaction_country: str, usually_international: bool) -> int:
    if user_country == transaction_country:
        return 0
    if usually_international:
        return 1
    return 3


def score_anomaly(amount: float, population_mean: float, population_std: float) -> int:
    """Simple z-score based anomaly flag in place of the old alibi_detect IForest model."""
    if population_std <= 0:
        return 0
    z = abs(amount - population_mean) / population_std
    if z >= 3:
        return 3
    if z >= 2:
        return 1
    return 0


def score_velocity(transactions_last_hour: int) -> int:
    if transactions_last_hour > 10:
        return 3
    if transactions_last_hour > 5:
        return 2
    return 0


def decide(total_score: int) -> str:
    if total_score <= 2:
        return "SAFE"
    if total_score <= 5:
        return "SUSPICIOUS"
    return "FRAUD"
