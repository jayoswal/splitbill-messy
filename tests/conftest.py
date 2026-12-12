import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "test.db"))
    return TestClient(create_app())


@pytest.fixture
def group_id(client):
    """A group of Dev, Rhea and Asha, in that order."""
    body = {"name": "Friday dinner", "participants": ["Dev", "Rhea", "Asha"]}
    return client.post("/groups", json=body).json()["id"]


@pytest.fixture
def add_expense(client, group_id):
    """Post an expense. Defaults to Asha paying 100.00 for the whole group."""

    def add(**changes):
        body = {"payer": "Asha", "amount": "100.00", "description": "dinner", **changes}
        return client.post(f"/groups/{group_id}/expenses", json=body)

    return add


@pytest.fixture
def transfers(client, group_id):
    def read():
        found = client.get(f"/groups/{group_id}/settlement").json()["transfers"]
        return [(item["from"], item["to"], item["amount"]) for item in found]

    return read
