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
    Pattern, SyncResult, Transaction,
)

app = FastAPI(title="Fraud Detection API")

# Tighten this to your actual frontend origin(s) before deploying.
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
    settings_store.set_key(update.provider, update.api_key)
    return settings_store.get_status()


@app.delete("/api/settings/llm-key", response_model=LlmKeyStatus)
def delete_llm_key():
    settings_store.clear_key()
    return settings_store.get_status()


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
