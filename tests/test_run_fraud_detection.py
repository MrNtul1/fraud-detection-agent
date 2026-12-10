from data_generator import write_dataset
from run_fraud_detection import run


def test_run_fraud_detection_processes_all_rows(tmp_path):
    rows = [
        {
            "Amount": amount,
            "User Country": "USA",
            "Transaction Country": "USA",
            "Failed Attempts": 0,
        }
        for amount in range(100, 1300, 100)
    ]
    path = tmp_path / "transactions.xlsx"
    write_dataset(rows=rows, xlsx_path=path, csv_path=tmp_path / "transactions.csv")

    results = run(data_path=str(path))

    assert len(results) == 12
    assert all("decision" in result for result in results)
