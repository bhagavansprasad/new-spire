"""Skill: AP payments issued but not yet reconciled.

Covers "Which AP payments have been issued but are not yet reconciled with bank
statements?"

Definition used (stated in the answer): a payment is *not reconciled* when
`PaymentStatus <> 'Cleared'` **or** `ClearingDate` is empty.  The server-side
clause is `PaymentStatus<>'Cleared'`; the ClearingDate check is applied client
side (one q= clause per call is the reliable shape on this pod).
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class UnreconciledPaymentsParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier (payee) name to filter the payments.")
    limit: int = Field(default=50, description="Max unreconciled payments to list.")


class UnreconciledPayments(Skill):
    name = "unreconciled_payments"
    description = (
        "List AP payments that have been issued but not yet reconciled with bank "
        "statements (payment status not Cleared, or no clearing date)."
    )
    result_key = "payments"
    params_model = UnreconciledPaymentsParams

    FIELDS = ["PaymentNumber", "PaymentDate", "PaymentAmount", "PaymentCurrency",
              "PaymentStatus", "ClearingDate", "Payee", "SupplierNumber",
              "DisbursementBankAccountName", "PaymentMethod"]

    def plan(self, params: UnreconciledPaymentsParams) -> list[Step]:
        if params.supplier:
            q = f"Payee='{params.supplier.strip()}'"
        else:
            q = "PaymentStatus<>'Cleared'"
        return [Step("payments", "payablesPayments", q=q, fields=list(self.FIELDS),
                     fetch_all=True, note="AP payments, unreconciled filter applied in compute")]

    def compute(self, rows: dict[str, list[dict]],
                params: UnreconciledPaymentsParams) -> dict:
        data = rows.get("payments") or []
        unrec = [p for p in data
                 if str(p.get("PaymentStatus") or "").casefold() != "cleared"
                 or not p.get("ClearingDate")]
        total = sum((dec(p.get("PaymentAmount")) for p in unrec), Decimal("0"))
        by_status: dict[str, int] = {}
        for p in unrec:
            s = str(p.get("PaymentStatus") or "(none)")
            by_status[s] = by_status.get(s, 0) + 1
        listed = []
        for p in unrec[: max(1, params.limit)]:
            listed.append({
                "payment_number": p.get("PaymentNumber"),
                "payment_date": p.get("PaymentDate"),
                "amount": money(dec(p.get("PaymentAmount"))),
                "currency": p.get("PaymentCurrency"),
                "payment_status": p.get("PaymentStatus"),
                "clearing_date": p.get("ClearingDate"),
                "payee": p.get("Payee"),
                "supplier_number": p.get("SupplierNumber"),
                "bank_account": p.get("DisbursementBankAccountName"),
            })
        return {
            "scope": params.supplier or "all AP payments",
            "examined": len(data),
            "unreconciled": len(unrec),
            "unreconciled_amount": money(total),
            "by_status": by_status,
            "payments": listed,
            "definition": "PaymentStatus <> 'Cleared' or ClearingDate is empty",
        }

    def answer_template(self, facts: dict) -> str:
        n = facts.get("unreconciled", 0)
        examined = facts.get("examined", 0)
        if not examined:
            return "No AP payment matched the filter."
        if not n:
            return (f"All {examined:,} AP payment(s) examined are reconciled "
                    f"({facts.get('definition')}).")
        by = ", ".join(f"{k}: {v}" for k, v in (facts.get("by_status") or {}).items())
        scope = facts.get("scope") or "all AP payments"
        return (f"{n:,} AP payment(s) in scope ({scope}) are not yet reconciled "
                f"({facts['definition']}), totalling {facts['unreconciled_amount']}"
                + (f" — {by}" if by else "") + ".")
