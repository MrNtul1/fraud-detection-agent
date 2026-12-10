from fraud_detection_agent.scoring import (
    TransactionContext,
    TransactionInput,
    evaluate_transaction,
    population_stats,
)


def test_evaluate_transaction_uses_all_scores():
    scores = evaluate_transaction(
        TransactionInput(
            amount=25000,
            user_country="ZAF",
            transaction_country="RUS",
            failed_attempts=4,
            user_id="user_1",
        ),
        TransactionContext(
            avg_amount=1000,
            usually_international=False,
            transactions_last_hour=12,
            population_mean=500,
            population_std=100,
        ),
    )

    assert scores.amount_score == 3
    assert scores.country_score == 3
    assert scores.anomaly_score == 3
    assert scores.velocity_score == 3
    assert scores.decision == "FRAUD"


def test_population_stats_handles_empty_input():
    assert population_stats([]) == (0.0, 1.0)
