import pytest

from app.exceptions import swallow


@pytest.mark.parametrize("group", ["9999", "0", str(10**30)])
@pytest.mark.parametrize("path", ["", "/settlement", "/summary"])
def test_reading_a_missing_group_is_404(client, group, path):
    assert client.get(f"/groups/{group}{path}").status_code == 404


def test_adding_an_expense_to_a_missing_group_is_404(client):
    body = {"payer": "Asha", "amount": "100.00", "description": "dinner"}
    assert client.post("/groups/9999/expenses", json=body).status_code == 404


@pytest.mark.parametrize(
    "amount",
    ["abc", "", "0.00", "-5.00", "nan", "inf", "1e3", "100", "100.505", "₹100.00", 100, True, None],
)
def test_bad_amount_is_refused(add_expense, transfers, amount):
    assert add_expense(amount=amount).status_code == 400
    assert transfers() == []


@pytest.mark.parametrize(
    "changes",
    [
        {"payer": "Zed"},
        {"payer": " "},
        {"payer": None},
        {"participants": ["Dev", "Zed"]},
        {"participants": ["Dev", "Dev"]},
        {"participants": "Dev"},
        {"description": 5},
    ],
)
def test_bad_expense_is_refused(add_expense, transfers, changes):
    assert add_expense(**changes).status_code == 400
    assert transfers() == []


@pytest.mark.parametrize(
    "body",
    [
        {"name": " ", "participants": ["Dev"]},
        {"participants": ["Dev"]},
        {"name": "Trip"},
        {"name": "Trip", "participants": []},
        {"name": "Trip", "participants": ["Dev", " "]},
        {"name": "Trip", "participants": ["Dev", "Dev"]},
    ],
)
def test_bad_group_is_refused(client, body):
    assert client.post("/groups", json=body).status_code == 400


def test_body_that_is_not_an_object_is_refused(client):
    assert client.post("/groups", json=["Dev"]).status_code == 422


def test_unexpected_failure_is_500_without_details():
    @swallow
    def broken():
        raise RuntimeError("private detail")

    response = broken()
    assert response.status_code == 500
    assert b"private detail" not in response.body
