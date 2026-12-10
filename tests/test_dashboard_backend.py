from fastapi.testclient import TestClient

from apps.fraud_dashboard.backend.app import main, settings_store


def test_settings_store_prefers_environment_secret(monkeypatch):
    monkeypatch.setenv("FRAUD_DASHBOARD_LLM_PROVIDER", "openai")
    monkeypatch.setenv("FRAUD_DASHBOARD_LLM_API_KEY", "secret-value")

    provider, api_key, source = settings_store.get_configured_secret()

    assert (provider, api_key, source) == ("openai", "secret-value", "env")


def test_dashboard_llm_review_uses_shared_llm_path(monkeypatch):
    monkeypatch.setattr(
        main.db,
        "get_transaction",
        lambda transaction_id: {
            "id": transaction_id,
            "amount": 100,
            "user_country": "USA",
            "transaction_country": "USA",
            "failed_attempts": 0,
            "amount_score": 0,
            "country_score": 0,
            "anomaly_score": 0,
            "velocity_score": 0,
            "total_score": 0,
            "decision": "SAFE",
        },
    )
    monkeypatch.setattr(
        main.settings_store,
        "get_configured_secret",
        lambda: ("openai", "secret", "env"),
    )

    async def fake_review_transaction_with_llm(**kwargs):
        return "SAFE"

    monkeypatch.setattr(main, "review_transaction_with_llm", fake_review_transaction_with_llm)
    client = TestClient(main.app)

    response = client.post("/api/transactions/1/llm-review")

    assert response.status_code == 200
    assert response.json()["llm_decision"] == "SAFE"
