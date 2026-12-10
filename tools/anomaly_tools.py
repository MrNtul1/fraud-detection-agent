from fraud_detection_agent.scoring import score_anomaly


def check_anomaly(amount: float) -> str:
    return "ANOMALY" if score_anomaly(amount) >= 3 else "NORMAL"
