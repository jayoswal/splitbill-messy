from app.currency_utils import format_paise
from app.ledger import net_balances
from app.models import transfer_payload


def settle(expenses: list[dict], participants: list[str]) -> list[dict[str, str]]:
    """Walk debtors and creditors in group order, paying the smaller remaining amount."""
    balances = net_balances(expenses)
    in_group_order = [(name, balances.get(name, 0)) for name in participants]
    debtors = [[name, -paise] for name, paise in in_group_order if paise < 0]
    creditors = [[name, paise] for name, paise in in_group_order if paise > 0]
    transfers: list[dict[str, str]] = []
    debtor_index = 0
    creditor_index = 0
    while debtor_index < len(debtors) and creditor_index < len(creditors):
        debtor, owed = debtors[debtor_index]
        creditor, due = creditors[creditor_index]
        paid = min(owed, due)
        transfers.append(transfer_payload(debtor, creditor, format_paise(paid)))
        debtors[debtor_index][1] -= paid
        creditors[creditor_index][1] -= paid
        if owed == paid:
            debtor_index += 1
        if due == paid:
            creditor_index += 1
    return transfers
