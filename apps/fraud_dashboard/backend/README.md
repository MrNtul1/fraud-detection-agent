# Fraud Detection Backend (rebuilt)

Self-contained FastAPI service. Single SQLite DB, single scoring module, synthetic
data generator (no dependency on the old `fraud_simulation.xlsx` / alibi_detect stack).

## Run
```
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints
- `POST /api/sync?limit=200` — regenerate + rescor a batch of transactions
- `GET  /api/transactions?decision=&country=&limit=&offset=`
- `GET  /api/stats` — KPIs + decision distribution
- `GET  /api/metrics` — precision/recall proxy series (`is_simulated: true` — no real ground-truth labels exist yet; wire up real labels before trusting this in prod)
- `GET  /api/patterns` — geographic/amount pattern insights
- `GET/PUT/DELETE /api/settings/llm-key` — LLM provider key management (base64 obfuscation only — replace with a real secrets manager before production)
- `GET  /api/stream` — SSE feed of new FRAUD transactions

## Known simplifications vs. the old repo
- Anomaly detection is a z-score check, not alibi_detect IForest — swap `scoring.score_anomaly` for a real model when you have labeled history.
- Precision/recall are proxy estimates, clearly flagged via `is_simulated`, not computed from real labels.
