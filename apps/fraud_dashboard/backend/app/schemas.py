from typing import Literal

from pydantic import BaseModel

Decision = Literal["SAFE", "SUSPICIOUS", "FRAUD"]


class Transaction(BaseModel):
    id: int
    user_id: str
    amount: float
    user_country: str
    transaction_country: str
    amount_score: int
    country_score: int
    anomaly_score: int
    velocity_score: int
    total_score: int
    decision: Decision
    timestamp: str
    created_at: str


class SyncResult(BaseModel):
    processed: int
    fraud: int
    suspicious: int
    safe: int


class DashboardStats(BaseModel):
    total_value: float
    fraud_value: float
    fraud_count: int
    suspicious_count: int
    safe_count: int
    decision_distribution: dict[str, int]


class MetricsPoint(BaseModel):
    bucket: str  # ISO timestamp bucket
    precision: float
    recall: float
    volume: int


class MetricsResponse(BaseModel):
    current_precision: float
    current_recall: float
    is_simulated: bool  # True: no ground-truth labels exist, these are proxy estimates
    series: list[MetricsPoint]


class Pattern(BaseModel):
    type: str
    detail: str
    impact: str
    severity: Literal["Low", "Medium", "High"]


class LlmKeyStatus(BaseModel):
    provider: str
    configured: bool
    masked_key: str | None = None


class LlmKeyUpdate(BaseModel):
    provider: str
    api_key: str


class LlmReview(BaseModel):
    transaction_id: int
    provider: str
    deterministic_decision: Decision
    llm_decision: Decision
