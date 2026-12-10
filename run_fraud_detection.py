"""Single-process fraud detection runner using the shared scoring core."""

from __future__ import annotations

import argparse
import logging

from fraud_detection_agent.context import build_contexts, context_for_row, load_transactions
from fraud_detection_agent.scoring import evaluate_transaction

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run(limit: int | None = None, data_path: str = "fraud_simulation.xlsx") -> list[dict]:
    df = load_transactions(data_path)
    if limit is not None:
        df = df.head(limit)
    contexts = build_contexts(df)

    results = []
    for index, row in df.iterrows():
        transaction = row.to_dict()
        scores = evaluate_transaction(transaction, context_for_row(transaction, contexts))
        result = {
            "transaction_id": int(index) + 1,
            "user_id": transaction["user_id"],
            **scores.as_dict(),
        }
        results.append(result)
        logger.info(
            "Transaction %s user=%s total=%s decision=%s",
            result["transaction_id"],
            result["user_id"],
            result["total_score"],
            result["decision"],
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run deterministic fraud detection.")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--data-path", default="fraud_simulation.xlsx")
    args = parser.parse_args()
    run(limit=args.limit, data_path=args.data_path)


if __name__ == "__main__":
    main()
