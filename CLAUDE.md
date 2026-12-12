# SplitBill

`SPEC.md` is the contract. Never edit it. If code and spec disagree, change the code.

## Rules from the spec

- Amounts are rupee strings with two decimal places, such as `"100.00"`.
- Split each bill into whole rupees, in the order participants are listed.
- Count the leftover rupees each person has received on earlier expenses in the group. Each leftover ₹1 goes to the participant with the smallest count. Ties go to the earlier name on this expense.
- Anyone not on an expense is skipped for that bill.
- Paise under ₹1 stay with the earliest name on the expense and never change a count.
- Example: Asha pays `"100.00"` for Dev, Rhea, Asha. Dev pays Asha `34.00` and Rhea pays Asha `33.00`. After a second identical dinner, each pays `67.00` in total.
- Settle the net of every expense, in the order recorded. Walk debtors in group order and creditors in group order. Each transfer is the smaller remaining amount.
- No one both pays and receives.
- The payer is owed the full amount, then owes their own share like everyone else.
- Paying only for yourself creates no transfer.
- `POST /groups` returns `201` and `{id, name, participants}`.
- `POST /groups/{id}/expenses` returns `201`. Omitted `participants` means the whole group, in the group's order.
- `GET /groups/{id}/settlement` returns `{transfers: [{from, to, amount}]}`.
- A missing group is `404`.
- A bad amount, an unknown person, or a blank name is `400` or `422`, never `500`.
- Store names as given. `O'Brien` is valid.

## Choices this repo made where the spec is silent

- Refuse `"100"`, `100`, `"₹100.00"` and `"0.00"` with `400`.
- `participants: []` means the whole group.

## Working rules

- Calculate money in integer paise, never floats. Use `parse_paise` and `format_paise`.
- Use `?` placeholders in every SQL query.
- Do not change URLs, JSON field names, existing function names, or existing tests.
- Keep lines to 100 characters, and functions within 45 lines and 8 branches (`if`, `for`, `while`, `except`).
- Keep every line in `app/` covered by tests, except `demo.py`.
- Never commit `.DS_Store` files, so do not use `git add -A`.

## Checks

Run `source .venv/bin/activate` first. `ruff` and `pytest-cov` are not in `requirements.txt`; install them with `pip install ruff pytest-cov`.

```bash
pytest --cov=app --cov-report=term-missing
ruff check app tests --isolated --select E,F,I,B --line-length 100
python -m app.demo
```
