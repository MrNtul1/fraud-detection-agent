import asyncio
import json
import random

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import db, settings_store
from .generator import generate_batch
from .schemas import (
    DashboardStats, LlmKeyStatus, LlmKeyUpdate, MetricsResponse,
    LlmReview, Pattern, SyncResult, Transaction,
)
from fraud_detection_agent.llm_review import review_transaction_with_llm

app = FastAPI(title="Fraud Detection API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    db.init_db()
    if db.count_transactions() == 0:
        db.insert_transactions(generate_batch(200))


@app.post("/api/sync", response_model=SyncResult)
def sync(limit: int = Query(200, ge=1, le=2000)):
    rows = generate_batch(limit)
    db.clear_transactions()
    db.insert_transactions(rows)
    return SyncResult(
        processed=len(rows),
        fraud=sum(1 for r in rows if r["decision"] == "FRAUD"),
        suspicious=sum(1 for r in rows if r["decision"] == "SUSPICIOUS"),
        safe=sum(1 for r in rows if r["decision"] == "SAFE"),
    )


@app.get("/api/transactions", response_model=list[Transaction])
def list_transactions(
    decision: str | None = Query(None, description="SAFE | SUSPICIOUS | FRAUD | ALL"),
    country: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    return db.fetch_transactions(decision, country, limit, offset)


@app.get("/api/stats", response_model=DashboardStats)
def stats():
    return db.get_dashboard_stats()


@app.get("/api/metrics", response_model=MetricsResponse)
def metrics():
    return db.get_metrics_series()


@app.get("/api/patterns", response_model=list[Pattern])
def patterns():
    return db.get_pattern_analysis()


@app.get("/api/settings/llm-key", response_model=LlmKeyStatus)
def get_llm_key():
    return settings_store.get_status()


@app.put("/api/settings/llm-key", response_model=LlmKeyStatus)
def put_llm_key(update: LlmKeyUpdate):
    if not update.api_key.strip():
        raise HTTPException(400, "api_key must not be empty")
    try:
        settings_store.set_key(update.provider, update.api_key)
    except RuntimeError as exc:
        raise HTTPException(400, str(exc)) from exc
    return settings_store.get_status()


@app.delete("/api/settings/llm-key", response_model=LlmKeyStatus)
def delete_llm_key():
    settings_store.clear_key()
    return settings_store.get_status()


@app.post("/api/transactions/{transaction_id}/llm-review", response_model=LlmReview)
async def llm_review(transaction_id: int):
    row = db.get_transaction(transaction_id)
    if row is None:
        raise HTTPException(404, "transaction not found")

    provider, api_key, _source = settings_store.get_configured_secret()
    if not api_key or provider == "none":
        raise HTTPException(400, "No LLM provider key is configured")

    decision = await review_transaction_with_llm(
        provider=provider,
        api_key=api_key,
        transaction=row,
        scores={
            "amount_score": row["amount_score"],
            "country_score": row["country_score"],
            "anomaly_score": row["anomaly_score"],
            "velocity_score": row["velocity_score"],
            "total_score": row["total_score"],
        },
    )
    return LlmReview(
        transaction_id=transaction_id,
        provider=provider,
        deterministic_decision=row["decision"],
        llm_decision=decision,
    )


@app.get("/api/stream")
async def stream_alerts():
    """
    SSE stream of new FRAUD-decision transactions. Polls the DB for now — swap the
    generate_batch(1) line for a real message-queue consumer once transactions arrive
    from a live pipeline instead of the synthetic generator.
    """
    async def event_generator():
        while True:
            await asyncio.sleep(4)
            if random.random() < 0.3:
                row = generate_batch(1)[0]
                db.insert_transactions([row])
                if row["decision"] == "FRAUD":
                    yield f"data: {json.dumps(row)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
