"""Skill: AP payments vs bank statement transactions — identify unmatched payments.

Covers "Compare AP payments with corresponding bank statement transactions and
identify unmatched payments."

There is no foreign key between `payablesPayments` and the bank-side
`cashExternalTransactions`, so the match is a stated heuristic: same amount (to
the cent) and a transaction date within ±3 days of the payment / clearing date.
The answer says the match is heuristic and names the fields used.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


def _d(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


class PaymentBankMatchParams(BaseModel):
    limit: int = Field(default=50, description="Max unmatched payments to list.")
    payment_limit: int = Field(default=200, description="How many AP payments to examine.")
    date_window_days: int = Field(default=3, description="Max day gap between a payment and a bank transaction to treat as matched.")


class PaymentBankMatch(Skill):
    name = "payment_bank_match"
    description = (
        "Compare AP payments with corresponding bank statement transactions and identify "
        "unmatched payments (matched on amount and date, since no key links the two)."
    )
    result_key = "payments"
    params_model = PaymentBankMatchParams

    PAY_FIELDS = ["PaymentNumber", "PaymentDate", "PaymentAmount", "PaymentCurrency",
                  "PaymentStatus", "ClearingDate", "DisbursementBankAccountName",
                  "Payee", "SupplierNumber"]
    TXN_FIELDS = ["ExternalTransactionId", "TransactionDate", "Amount", "CurrencyCode",
                  "BankAccountName", "Status", "ClearedDate", "TransactionType",
                  "Source", "ReferenceText"]

    def plan(self, params: PaymentBankMatchParams) -> list[Step]:
        return [
            Step("payments", "payablesPayments", fields=list(self.PAY_FIELDS),
                 limit=max(1, params.payment_limit)),
            Step("transactions", "cashExternalTransactions", fields=list(self.TXN_FIELDS),
                 fetch_all=True, note="bank statement / external transactions"),
        ]

    def compute(self, rows: dict[str, list[dict]],
                params: PaymentBankMatchParams) -> dict:
        payments = rows.get("payments") or []
        txns = rows.get("transactions") or []
        window = max(1, int(params.date_window_days))

        txn_info = []
        for t in txns:
            amt = dec(t.get("Amount"))
            txn_info.append((abs(amt), _d(t.get("TransactionDate")), t))

        matched = 0
        unmatched = []
        for p in payments:
            amt = abs(dec(p.get("PaymentAmount")))
            pdate = _d(p.get("PaymentDate")) or _d(p.get("ClearingDate"))
            ok = False
            for tamt, tdate, _t in txn_info:
                if tamt != amt:
                    continue
                if pdate and tdate and abs((pdate - tdate).days) <= window:
                    ok = True
                    break
                if tdate is None and not pdate:
                    ok = True
                    break
            if ok:
                matched += 1
            else:
                unmatched.append({
                    "payment_number": p.get("PaymentNumber"),
                    "payment_date": p.get("PaymentDate"),
                    "amount": money(dec(p.get("PaymentAmount"))),
                    "currency": p.get("PaymentCurrency"),
                    "payment_status": p.get("PaymentStatus"),
                    "clearing_date": p.get("ClearingDate"),
                    "payee": p.get("Payee"),
                    "bank_account": p.get("DisbursementBankAccountName"),
                })

        return {
            "payments_examined": len(payments),
            "bank_transactions": len(txns),
            "matched": matched,
            "unmatched": len(unmatched),
            "unmatched_amount": money(sum((dec(u["amount"]) for u in unmatched), Decimal("0"))),
            "unmatched_payments": unmatched[: max(1, params.limit)],
            "match_rule": f"same amount and date within ±{window} day(s)",
        }

    def answer_template(self, facts: dict) -> str:
        n = facts.get("payments_examined", 0)
        if not n:
            return "No AP payment was available to compare."
        base = (f"Compared {n:,} AP payment(s) with {facts.get('bank_transactions', 0):,} bank "
                f"transaction(s): {facts['matched']:,} matched on {facts['match_rule']}, "
                f"{facts['unmatched']:,} are unmatched"
                + (f" (totalling {facts['unmatched_amount']})" if facts.get("unmatched") else "")
                + ".")
        ups = facts.get("unmatched_payments") or []
        if ups:
            u = ups[0]
            base += (f" Example unmatched: payment {u['payment_number']} on {u['payment_date']} "
                     f"of {u['amount']} to {u['payee'] or '—'} ({u['payment_status']}).")
        return base
