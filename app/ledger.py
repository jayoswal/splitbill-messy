"""Post each expense into a journal and net the balances."""

from app.currency_utils import parse_paise


class _Journal:
    def __init__(self) -> None:
        self.entries: list[tuple[str, int]] = []
        self.rupees: dict[str, int] = {}

    def leftovers(self, name: str) -> int:
        """How many leftover rupees this person has received so far."""
        return self.rupees.get(name, 0)

    def note_rupee(self, name: str) -> None:
        self.rupees[name] = self.leftovers(name) + 1

    def post(self, name: str, paise: int) -> None:
        self.entries.append((name, paise))

    def balances(self) -> dict[str, int]:
        totals: dict[str, int] = {}
        for name, paise in self.entries:
            totals[name] = totals.get(name, 0) + paise
        return {name: paise for name, paise in totals.items() if paise}


def _order(journal: _Journal, participants: list[str]) -> list[int]:
    """Positions by smallest leftover count. The sort is stable, so ties keep list order."""
    return sorted(
        range(len(participants)), key=lambda index: journal.leftovers(participants[index])
    )


def _shares(journal: _Journal, total: int, participants: list[str]) -> list[int]:
    """Split whole rupees equally. Paise stay with the first name and are never counted."""
    rupees, odd_paise = divmod(total, 100)
    base, extra = divmod(rupees, len(participants))
    shares = [base * 100 for _ in participants]
    for index in _order(journal, participants)[:extra]:
        shares[index] += 100
        journal.note_rupee(participants[index])
    shares[0] += odd_paise
    return shares


def net_balances(expenses: list[dict]) -> dict[str, int]:
    journal = _Journal()
    for expense in expenses:
        participants = [str(person) for person in expense["participants"]]
        total = parse_paise(expense["amount"])
        shares = _shares(journal, total, participants)
        payer = str(expense["payer"])
        journal.post(payer, total)
        for person, share in zip(participants, shares, strict=True):
            journal.post(person, -share)
    if sum(paise for _, paise in journal.entries) != 0:
        raise RuntimeError("ledger does not balance")
    return journal.balances()
