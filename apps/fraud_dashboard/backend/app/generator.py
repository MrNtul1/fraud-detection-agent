import random
import statistics
from datetime import datetime, timedelta, timezone

from fraud_detection_agent.scoring import (
    decide,
    score_amount,
    score_anomaly,
    score_country,
    score_velocity,
)

COUNTRIES = ["USA", "GBR", "DEU", "FRA", "NGA", "IND", "BRA", "RUS", "CHN", "MEX"]
HIGH_RISK_COUNTRIES = {"NGA", "RUS"}

USER_PROFILES = {
    f"user_{i}": {
        "home_country": random.choice(COUNTRIES),
        "avg_amount": round(random.uniform(500, 15000), 2),
        "usually_international": random.random() < 0.25,
    }
    for i in range(1, 41)
}


def _velocity_for(user_id: str) -> int:
    # Skewed distribution so most users are low-velocity, a few spike
    return int(random.choices(
        population=[0, 2, 6, 12],
        weights=[70, 18, 8, 4],
    )[0])


def generate_batch(n: int) -> list[dict]:
    """Generates n synthetic transactions with realistic-ish fraud/safe mix."""
    now = datetime.now(timezone.utc)
    amounts_pool = [random.gauss(4000, 3000) for _ in range(200)]
    pop_mean = statistics.mean(a for a in amounts_pool if a > 0) if amounts_pool else 0
    pop_std = statistics.pstdev(a for a in amounts_pool if a > 0) if amounts_pool else 1

    rows = []
    for i in range(n):
        user_id = random.choice(list(USER_PROFILES.keys()))
        profile = USER_PROFILES[user_id]

        # occasionally simulate a genuine outlier so FRAUD cases exist
        is_outlier_draw = random.random() < 0.12
        base = profile["avg_amount"]
        amount = round(
            max(1.0, random.gauss(base * (6 if is_outlier_draw else 1), base * 0.3)),
            2,
        )

        if random.random() < 0.15:
            transaction_country = random.choice(list(HIGH_RISK_COUNTRIES))
        else:
            transaction_country = (
                profile["home_country"] if random.random() < 0.8 else random.choice(COUNTRIES)
            )

        velocity = _velocity_for(user_id)

        amt_score = score_amount(amount, profile["avg_amount"])
        country_score = score_country(
            profile["home_country"],
            transaction_country,
            profile["usually_international"],
        )
        anomaly_score = score_anomaly(amount, pop_mean, pop_std)
        velocity_score = score_velocity(velocity)
        total = amt_score + country_score + anomaly_score + velocity_score

        timestamp = (now - timedelta(minutes=random.randint(0, 60 * 24 * 7))).isoformat()

        rows.append({
            "user_id": user_id,
            "amount": amount,
            "user_country": profile["home_country"],
            "transaction_country": transaction_country,
            "amount_score": amt_score,
            "country_score": country_score,
            "anomaly_score": anomaly_score,
            "velocity_score": velocity_score,
            "total_score": total,
            "decision": decide(total),
            "timestamp": timestamp,
        })

    return rows
