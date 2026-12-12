import sqlite3

import pytest

from app.db import insert_group


def test_names_are_stored_as_given(client):
    body = {"name": "O'Brien's trip", "participants": ["O'Brien", " Asha "]}
    created = client.post("/groups", json=body)
    assert created.status_code == 201
    assert client.get(f"/groups/{created.json()['id']}").json() == created.json()
    assert created.json()["name"] == "O'Brien's trip"
    assert created.json()["participants"] == ["O'Brien", " Asha "]


def test_apostrophe_name_can_pay_and_owe(client):
    body = {"name": "Cab", "participants": ["O'Brien", "Asha"]}
    group = client.post("/groups", json=body).json()["id"]
    expense = {"payer": "O'Brien", "amount": "50.00", "description": "Asha's cab"}
    assert client.post(f"/groups/{group}/expenses", json=expense).status_code == 201
    settlement = client.get(f"/groups/{group}/settlement").json()
    assert settlement == {"transfers": [{"from": "Asha", "to": "O'Brien", "amount": "25.00"}]}


def test_description_cannot_inject_an_expense(add_expense, transfers):
    description = "x'), (1, 'Asha', '999.00', 'injected"
    assert add_expense(description=description).json()["description"] == description
    assert transfers() == [("Dev", "Asha", "34.00"), ("Rhea", "Asha", "33.00")]


def test_failed_write_is_undone_and_does_not_lock_the_database(client, group_id):
    with pytest.raises(sqlite3.Error):
        insert_group("Half written", ["Dev", object()])
    body = {"name": "Next", "participants": ["Dev"]}
    created = client.post("/groups", json=body)
    assert created.status_code == 201
    assert created.json()["id"] == group_id + 1
