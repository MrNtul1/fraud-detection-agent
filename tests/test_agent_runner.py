import pytest

from agents.runner import load_agents, run
from data_generator import write_dataset


def test_declared_agents_are_loaded():
    names = {agent.name for agent in load_agents()}
    assert names == {"amount_checker", "country_checker", "anomaly_checker", "fraud_orchestrator"}


@pytest.mark.asyncio
async def test_agent_runner_processes_full_file_by_default(tmp_path):
    path = tmp_path / "transactions.xlsx"
    write_dataset(rows=[
        {
            "Amount": 100,
            "User Country": "USA",
            "Transaction Country": "USA",
            "Failed Attempts": 0,
        },
        {
            "Amount": 20000,
            "User Country": "USA",
            "Transaction Country": "RUS",
            "Failed Attempts": 5,
        },
    ], xlsx_path=path, csv_path=tmp_path / "transactions.csv")

    results = await run(data_path=str(path))

    assert len(results) == 2
    assert {result["agent"] for result in results} == {"fraud_orchestrator"}
