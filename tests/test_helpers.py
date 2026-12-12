import pytest

from app.config import currency_label, database_path
from app.currency_utils import as_money, format_paise, parse_paise, round_rupees, to_float


def test_parse_and_format_round_trip():
    assert parse_paise("100.05") == 10005
    assert format_paise(10005) == "100.05"


@pytest.mark.parametrize("value", ["₹100.50", "Rs 100.50", " 100.50 ", 100.5])
def test_to_float_ignores_currency_marks(value):
    assert to_float(value) == 100.5


def test_round_rupees_keeps_two_decimals():
    assert round_rupees("33.3333") == 33.33


def test_as_money_keeps_the_type_it_was_given():
    assert as_money("Rs 5") == "5.00"
    assert as_money(33.3333) == 33.33


def test_config_defaults(monkeypatch):
    monkeypatch.delenv("SPLITBILL_DB", raising=False)
    monkeypatch.delenv("SPLITBILL_CURRENCY", raising=False)
    assert database_path() == "splitbill.db"
    assert currency_label() == "Rs"


def test_config_reads_the_environment(monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", "other.db")
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    assert database_path() == "other.db"
    assert currency_label() == "INR"
