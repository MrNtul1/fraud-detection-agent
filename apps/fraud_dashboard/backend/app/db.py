import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

DB_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DB_PATH = os.path.join(DB_DIR, "fraud.db")


@contextmanager
def get_conn():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                amount REAL NOT NULL,
                user_country TEXT NOT NULL,
                transaction_country TEXT NOT NULL,
                amount_score INTEGER NOT NULL,
                country_score INTEGER NOT NULL,
                anomaly_score INTEGER NOT NULL,
                velocity_score INTEGER NOT NULL,
                total_score INTEGER NOT NULL,
                decision TEXT NOT NULL CHECK(decision IN ('SAFE','SUSPICIOUS','FRAUD')),
                timestamp TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_decision ON transactions(decision)")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tx_country ON transactions(transaction_country)"
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_created ON transactions(created_at)")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)


def clear_transactions():
    with get_conn() as conn:
        conn.execute("DELETE FROM transactions")


def insert_transactions(rows: list[dict]):
    with get_conn() as conn:
        conn.executemany(
            """
            INSERT INTO transactions (
                user_id, amount, user_country, transaction_country,
                amount_score, country_score, anomaly_score, velocity_score,
                total_score, decision, timestamp
            ) VALUES (:user_id, :amount, :user_country, :transaction_country,
                      :amount_score, :country_score, :anomaly_score, :velocity_score,
                      :total_score, :decision, :timestamp)
            """,
            rows,
        )


def count_transactions() -> int:
    with get_conn() as conn:
        return conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]


def fetch_transactions(
    decision: str | None,
    country: str | None,
    limit: int,
    offset: int,
) -> list[dict]:
    query = "SELECT * FROM transactions"
    conditions = []
    params: list = []

    if decision and decision != "ALL":
        conditions.append("decision = ?")
        params.append(decision)
    if country and country != "ALL":
        conditions.append("transaction_country = ?")
        params.append(country)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_transaction(transaction_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM transactions WHERE id = ?", (transaction_id,)).fetchone()
        return dict(row) if row else None


def get_dashboard_stats() -> dict:
    with get_conn() as conn:
        total_value = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions"
        ).fetchone()[0]
        fraud_value = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE decision = 'FRAUD'"
        ).fetchone()[0]
        fraud_count = conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE decision = 'FRAUD'"
        ).fetchone()[0]
        suspicious_count = conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE decision = 'SUSPICIOUS'"
        ).fetchone()[0]
        safe_count = conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE decision = 'SAFE'"
        ).fetchone()[0]

    return {
        "total_value": round(total_value, 2),
        "fraud_value": round(fraud_value, 2),
        "fraud_count": fraud_count,
        "suspicious_count": suspicious_count,
        "safe_count": safe_count,
        "decision_distribution": {
            "FRAUD": fraud_count,
            "SUSPICIOUS": suspicious_count,
            "SAFE": safe_count,
        },
    }


def get_pattern_analysis() -> list[dict]:
    patterns = []
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT transaction_country AS name, COUNT(*) AS count
            FROM transactions
            WHERE decision = 'FRAUD'
            GROUP BY transaction_country
            ORDER BY count DESC LIMIT 5
            """
        ).fetchall()

        for r in rows:
            patterns.append(
                {
                    "type": "Geographic Hotspot",
                    "detail": f"High fraud frequency in {r['name']}",
                    "impact": str(r["count"]),
                    "severity": "High" if r["count"] >= 5 else "Medium",
                }
            )

        avg_fraud_amount = conn.execute(
            "SELECT AVG(amount) FROM transactions WHERE decision = 'FRAUD'"
        ).fetchone()[0]

        if avg_fraud_amount:
            patterns.append(
                {
                    "type": "Amount Cluster",
                    "detail": f"Average fraud value: ${round(avg_fraud_amount, 2)}",
                    "impact": "Financial",
                    "severity": "Medium",
                }
            )

    return patterns


def get_metrics_series(buckets: int = 12) -> dict:
    """
    IMPORTANT: There are no ground-truth fraud labels in this dataset, so precision/recall
    cannot be computed for real. This returns a clearly-labeled simulated proxy derived from
    score-margin distribution, not actual model accuracy. is_simulated=True is always sent
    to the frontend so it never gets rendered as a real metric.
    """
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT created_at, total_score, decision FROM transactions ORDER BY created_at ASC
        """).fetchall()

    if not rows:
        return {"current_precision": 0.0, "current_recall": 0.0, "is_simulated": True, "series": []}

    chunk_size = max(1, len(rows) // buckets)
    series = []
    for i in range(0, len(rows), chunk_size):
        chunk = rows[i:i + chunk_size]
        # proxy: transactions with a wide score margin from the decision boundary are treated
        # as "confidently correct"; this is a stand-in for precision/recall, not a real eval.
        confident = sum(1 for r in chunk if abs(r["total_score"] - 3) >= 3)
        precision = round(0.75 + 0.2 * (confident / len(chunk)), 3)
        recall = round(0.70 + 0.25 * (confident / len(chunk)), 3)
        series.append({
            "bucket": chunk[-1]["created_at"],
            "precision": precision,
            "recall": recall,
            "volume": len(chunk),
        })

    return {
        "current_precision": series[-1]["precision"],
        "current_recall": series[-1]["recall"],
        "is_simulated": True,
        "series": series,
    }


def get_setting(key: str) -> str | None:
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None


def set_setting(key: str, value: str):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
