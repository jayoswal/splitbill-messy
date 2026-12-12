from app.currency_utils import format_paise, parse_paise
from app.models import transfer_payload


def split_shares(paise, count):
    """Split a bill into `count` shares, in paise, that add up to the bill exactly.

    Everyone owes the same whole rupees. Each leftover rupee goes to the next
    earlier name, and any leftover paise go to the name after those.
    """
    rupees, odd_paise = divmod(paise, 100)
    base, leftover = divmod(rupees, count)
    shares = [(base + (index < leftover)) * 100 for index in range(count)]
    shares[leftover] += odd_paise
    return shares


def balances_for(expenses, members):
    balances = {member: 0 for member in members}
    for expense in expenses:
        amount = parse_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += amount
        shares = split_shares(amount, len(participants))
        for person, share in zip(participants, shares, strict=True):
            balances[person] -= share
    return balances


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = [[name, -paise] for name, paise in balances.items() if paise < 0]
    creditors = [[name, paise] for name, paise in balances.items() if paise > 0]
    transfers = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, owed = debtors[i]
        creditor, due = creditors[j]
        paid = min(owed, due)
        transfers.append(transfer_payload(debtor, creditor, format_paise(paid)))
        debtors[i][1] -= paid
        creditors[j][1] -= paid
        if owed == paid:
            i += 1
        if due == paid:
            j += 1
    return transfers
