import random
import pandas as pd

COUNTRIES = ["South Africa", "Nigeria", "Kenya", "USA", "Brazil", "Russia", "UK"]


def generate_normal_transaction():
    return {
        "amount": random.randint(100, 1000),
        "country": "South Africa",
    }


def generate_fraud_transaction():
    return {
        "amount": random.randint(10000, 20000),
        "country": random.choice(["Nigeria", "Brazil", "Russia"]),
    }


def generate_dataset(n_normal=50, n_fraud=20):
    data = []
    for _ in range(n_normal):
        data.append(generate_normal_transaction())
    for _ in range(n_fraud):
        data.append(generate_fraud_transaction())
    random.shuffle(data)
    return data


def build_transaction_rows(n_normal=80, n_fraud=20):
    """Build rows matching the schema the runners expect from the Excel file.

    Columns: Amount, User Country, Transaction Country, Failed Attempts.
    """
    rows = []
    for _ in range(n_normal):
        rows.append({
            "Amount": random.randint(100, 1000),
            "User Country": "South Africa",
            "Transaction Country": random.choice(
                ["South Africa", "South Africa", "South Africa", "UK"]
            ),
            "Failed Attempts": random.randint(0, 1),
        })
    for _ in range(n_fraud):
        rows.append({
            "Amount": random.randint(10000, 20000),
            "User Country": "South Africa",
            "Transaction Country": random.choice(["Nigeria", "Brazil", "Russia"]),
            "Failed Attempts": random.randint(2, 5),
        })
    random.shuffle(rows)
    return rows


def write_dataset(
    rows=None,
    xlsx_path="fraud_simulation.xlsx",
    csv_path="transactions.csv",
):
    """Persist the synthetic dataset to Excel and CSV so runners can consume it."""
    if rows is None:
        rows = build_transaction_rows()
    df = pd.DataFrame(rows)
    df.to_excel(xlsx_path, index=False)
    df.to_csv(csv_path, index=False)
    return df


if __name__ == "__main__":
    dataset = generate_dataset()
    for d in dataset[:5]:
        print(d)

    df = write_dataset()
    print(f"Wrote {len(df)} rows to fraud_simulation.xlsx and transactions.csv")
