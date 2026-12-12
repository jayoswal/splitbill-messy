import pytest

from app import ledger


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
    ("amount", "dev", "rhea"),
    [("100.00", "34.00", "33.00"), ("101.00", "34.00", "34.00"), ("99.00", "33.00", "33.00")],
)
def test_leftover_rupees_on_a_first_bill(add_expense, transfers, amount, dev, rhea):
    add_expense(amount=amount)
    assert transfers() == [("Dev", "Asha", dev), ("Rhea", "Asha", rhea)]


def test_paise_stay_with_the_earliest_name_on_the_bill(add_expense, transfers):
    add_expense(amount="100.50")
    assert transfers() == [("Dev", "Asha", "34.50"), ("Rhea", "Asha", "33.00")]


def test_paise_stay_with_the_earliest_name_when_the_rupee_moves(add_expense, transfers):
    add_expense(amount="1.00")
    add_expense(amount="1.50")
    assert transfers() == [("Dev", "Asha", "1.50"), ("Rhea", "Asha", "1.00")]


def test_ties_go_to_the_earlier_name_when_counts_differ(add_expense, transfers):
    add_expense(amount="1.00", participants=["Asha", "Dev", "Rhea"])
    add_expense(amount="1.00", participants=["Asha", "Rhea", "Dev"])
    assert transfers() == [("Rhea", "Asha", "1.00")]


def test_leftover_rupee_comes_back_round(add_expense, transfers):
    for _ in range(4):
        add_expense(amount="1.00")
    assert transfers() == [("Dev", "Asha", "2.00"), ("Rhea", "Asha", "1.00")]


def test_person_missing_from_a_bill_is_skipped(add_expense, transfers):
    add_expense(amount="1.00")
    add_expense(amount="1.00", participants=["Dev", "Asha"])
    add_expense(amount="1.00", participants=["Dev", "Rhea"])
    assert transfers() == [("Dev", "Asha", "1.00"), ("Rhea", "Asha", "1.00")]


def test_unbalanced_ledger_is_never_settled(client, group_id, add_expense, monkeypatch):
    add_expense()
    monkeypatch.setattr(ledger, "_shares", lambda journal, total, participants: [0, 0, 0])
    assert client.get(f"/groups/{group_id}/settlement").status_code == 500


def test_summary_names_each_transfer(client, group_id, add_expense):
    add_expense()
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday dinner | Dev pays Asha Rs 34.00 | Rhea pays Asha Rs 33.00"


def test_summary_of_a_settled_group(client, group_id):
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday dinner is settled"
