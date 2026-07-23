from tools.rules_tools import check_amount, check_country
from tools.anomaly_tools import check_anomaly
from llm.tool_schema import check_velocity


def decide(amount_score, country_score, anomaly_score, velocity_score):
    total = amount_score + country_score + anomaly_score + velocity_score
    if total <= 2:
        return "SAFE"
    if total <= 5:
        return "SUSPICIOUS"
    return "FRAUD"


def test_safe_transaction_pipeline():
    amount_score = check_amount(200, 1000)
    country_score = check_country("USA", "USA", False)
    anomaly_score = 3 if check_anomaly(200) == "ANOMALY" else 0
    velocity_score = check_velocity(1)
    assert decide(amount_score, country_score, anomaly_score, velocity_score) == "SAFE"


def test_fraud_transaction_pipeline():
    amount_score = check_amount(25000, 1000)
    country_score = check_country("South Africa", "Russia", False)
    anomaly_score = 3 if check_anomaly(25000) == "ANOMALY" else 0
    velocity_score = check_velocity(12)
    assert decide(amount_score, country_score, anomaly_score, velocity_score) == "FRAUD"