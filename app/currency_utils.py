import re

AMOUNT_PATTERN = re.compile(r"[0-9]+\.[0-9]{2}")


def parse_paise(value):
    """Turn a rupee string such as "100.00" into whole paise, or raise ValueError."""
    if not isinstance(value, str) or not AMOUNT_PATTERN.fullmatch(value):
        raise ValueError("amount")
    paise = int(value.replace(".", ""))
    if paise == 0:
        raise ValueError("amount")
    return paise


def format_paise(paise):
    return f"{paise // 100}.{paise % 100:02d}"


def to_float(value):
    if isinstance(value, str):
        value = value.strip().replace("Rs", "").replace("₹", "")
    return float(value)


def round_rupees(value):
    return round(to_float(value), 2)


def as_money(value):
    # Sometimes a string, sometimes a float. Callers guess.
    if isinstance(value, str):
        return f"{round_rupees(value):.2f}"
    return round(value, 2)
