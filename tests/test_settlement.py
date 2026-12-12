import pytest

from app.settlement_engine import split_shares


def test_spec_example(add_expense, transfers):
    add_expense(participants=["Dev", "Rhea", "Asha"])
    assert transfers() == [("Dev", "Asha", "34.00"), ("Rhea", "Asha", "33.00")]


def test_leftover_rupee_follows_the_listed_order(add_expense, transfers):
    add_expense(participants=["Asha", "Dev", "Rhea"])
    assert transfers() == [("Dev", "Asha", "33.00"), ("Rhea", "Asha", "33.00")]


def test_omitted_participants_means_the_whole_group(add_expense, transfers):
    response = add_expense()
    assert response.status_code == 201
    assert response.json()["participants"] == ["Dev", "Rhea", "Asha"]
    assert transfers() == [("Dev", "Asha", "34.00"), ("Rhea", "Asha", "33.00")]


def test_empty_participants_means_the_whole_group(add_expense):
    assert add_expense(participants=[]).json()["participants"] == ["Dev", "Rhea", "Asha"]


def test_paying_only_for_yourself_creates_no_transfer(add_expense, transfers):
    assert add_expense(participants=["Asha"]).status_code == 201
    assert transfers() == []


def test_several_expenses_are_netted(add_expense, transfers):
    add_expense()
    add_expense(payer="Dev", amount="50.00", participants=["Asha", "Rhea"])
    assert transfers() == [("Rhea", "Dev", "16.00"), ("Rhea", "Asha", "42.00")]


@pytest.mark.parametrize(
    ("paise", "count", "expected"),
    [
        (10000, 3, [3400, 3300, 3300]),
        (10100, 3, [3400, 3400, 3300]),
        (9900, 3, [3300, 3300, 3300]),
        (10050, 3, [3400, 3350, 3300]),
        (100, 3, [100, 0, 0]),
        (10000, 1, [10000]),
    ],
)
def test_shares_add_up_to_the_bill(paise, count, expected):
    shares = split_shares(paise, count)
    assert shares == expected
    assert sum(shares) == paise


def test_summary_names_each_transfer(client, group_id, add_expense):
    add_expense()
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday dinner | Dev pays Asha Rs 34.00 | Rhea pays Asha Rs 33.00"


def test_summary_of_a_settled_group(client, group_id):
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday dinner is settled"
