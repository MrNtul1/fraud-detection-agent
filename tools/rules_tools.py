from fraud_detection_agent.scoring import score_amount, score_country


def check_amount(amount, avg_amount):
    """Compare transaction amount to user's normal behavior."""
    return score_amount(amount, avg_amount)


def check_country(user_country, transaction_country, usually_international):
    """Check if user behavior matches transaction pattern."""
    return score_country(user_country, transaction_country, usually_international)
