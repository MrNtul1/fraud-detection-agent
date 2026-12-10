from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import mean, pstdev
from typing import Iterable, Mapping


Decision = str


@dataclass(frozen=True)
class TransactionInput:
    amount: float
    user_country: str
    transaction_country: str
    failed_attempts: int = 0
    user_id: str = "unknown"


@dataclass(frozen=True)
class TransactionContext:
    avg_amount: float
    usually_international: bool = False
    transactions_last_hour: int = 0
    population_mean: float | None = None
    population_std: float | None = None


@dataclass(frozen=True)
class FraudScores:
    amount_score: int
    country_score: int
    anomaly_score: int
    velocity_score: int
    total_score: int
    decision: Decision

    def as_dict(self) -> dict[str, int | str]:
        return asdict(self)


def score_amount(amount: float, avg_amount: float) -> int:
    if avg_amount <= 0:
        return 0
    ratio = amount / avg_amount
    if ratio >= 5:
        return 3
    if ratio >= 3:
        return 2
    if ratio >= 2:
        return 1
    return 0


def score_country(user_country: str, transaction_country: str, usually_international: bool) -> int:
    if user_country == transaction_country:
        return 0
    return 1 if usually_international else 3


def score_anomaly(
    amount: float,
    population_mean: float | None = None,
    population_std: float | None = None,
) -> int:
    """Return a 0-3 anomaly score using shared, deterministic z-score thresholds."""
    if population_mean is None:
        population_mean = 350.0
    if population_std is None:
        population_std = 170.0
    if population_std <= 0:
        return 0

    z_score = abs(amount - population_mean) / population_std
    if z_score >= 3:
        return 3
    if z_score >= 2:
        return 1
    return 0


def score_velocity(transactions_last_hour: int) -> int:
    if transactions_last_hour > 10:
        return 3
    if transactions_last_hour > 5:
        return 2
    return 0


def decide(total_score: int) -> Decision:
    if total_score <= 2:
        return "SAFE"
    if total_score <= 5:
        return "SUSPICIOUS"
    return "FRAUD"


def evaluate_transaction(
    transaction: TransactionInput | Mapping[str, object],
    context: TransactionContext | Mapping[str, object],
) -> FraudScores:
    tx = _coerce_transaction(transaction)
    ctx = _coerce_context(context)

    amount_score = score_amount(tx.amount, ctx.avg_amount)
    country_score = score_country(
        tx.user_country,
        tx.transaction_country,
        ctx.usually_international,
    )
    anomaly_score = score_anomaly(tx.amount, ctx.population_mean, ctx.population_std)
    velocity_score = score_velocity(ctx.transactions_last_hour)
    total_score = amount_score + country_score + anomaly_score + velocity_score

    return FraudScores(
        amount_score=amount_score,
        country_score=country_score,
        anomaly_score=anomaly_score,
        velocity_score=velocity_score,
        total_score=total_score,
        decision=decide(total_score),
    )


def population_stats(amounts: Iterable[float]) -> tuple[float, float]:
    values = [float(amount) for amount in amounts if float(amount) > 0]
    if not values:
        return 0.0, 1.0
    if len(values) == 1:
        return values[0], 1.0
    return mean(values), pstdev(values) or 1.0


def _coerce_transaction(transaction: TransactionInput | Mapping[str, object]) -> TransactionInput:
    if isinstance(transaction, TransactionInput):
        return transaction
    return TransactionInput(
        amount=float(transaction["amount"]),
        user_country=str(transaction["user_country"]),
        transaction_country=str(transaction["transaction_country"]),
        failed_attempts=int(transaction.get("failed_attempts", 0) or 0),
        user_id=str(transaction.get("user_id", "unknown")),
    )


def _coerce_context(context: TransactionContext | Mapping[str, object]) -> TransactionContext:
    if isinstance(context, TransactionContext):
        return context
    return TransactionContext(
        avg_amount=float(context.get("avg_amount", 0.0) or 0.0),
        usually_international=bool(context.get("usually_international", False)),
        transactions_last_hour=int(context.get("transactions_last_hour", 0) or 0),
        population_mean=(
            float(context["population_mean"])
            if context.get("population_mean") is not None
            else None
        ),
        population_std=(
            float(context["population_std"]) if context.get("population_std") is not None else None
        ),
    )
