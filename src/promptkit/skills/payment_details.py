"""Skill: supplier payments with dates, bank account details, reconciliation status, amounts.

Covers "Show supplier payments with payment dates, bank account details,
reconciliation status, and payment amounts."

Fusion fields (payablesPayments, verified on the pod):

    PaymentNumber / PaymentDate / PaymentAmount / PaymentCurrency
    PaymentStatus / ClearingDate / ClearingValueDate
    DisbursementBankAccountName / DisbursementBankAccountNumber
    Payee / SupplierNumber / PaymentMethod
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class PaymentDetailsParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier (payee) name to filter the payments.")
    status: str | None = Field(
        default=None, description="Payment status, e.g. 'Cleared' or 'Voided'.")
    limit: int = Field(default=100, description="Max payments to show.")


class PaymentDetails(Skill):
    name = "payment_details"
    description = (
        "Show supplier payments with payment dates, bank account details, reconciliation "
        "status (payment status / clearing date) and payment amounts."
    )
    result_key = "payments"
    params_model = PaymentDetailsParams

    FIELDS = ["PaymentNumber", "PaymentDate", "PaymentAmount", "PaymentCurrency",
              "PaymentStatus", "ClearingDate", "PaymentMethod",
              "DisbursementBankAccountName", "DisbursementBankAccountNumber",
              "Payee", "SupplierNumber", "PaymentProcessRequest"]

    def plan(self, params: PaymentDetailsParams) -> list[Step]:
        q = None
        if params.status:
            q = f"PaymentStatus='{params.status.strip()}'"
        elif params.supplier:
            q = f"Payee='{params.supplier.strip()}'"
        return [Step("payments", "payablesPayments", q=q, fields=list(self.FIELDS),
                     limit=max(1, params.limit))]

    def compute(self, rows: dict[str, list[dict]], params: PaymentDetailsParams) -> dict:
        data = rows.get("payments") or []
        total = sum((dec(p.get("PaymentAmount")) for p in data), Decimal("0"))
        out = []
        for p in data[: max(1, params.limit)]:
            out.append({
                "payment_number": p.get("PaymentNumber"),
                "payment_date": p.get("PaymentDate"),
                "amount": money(dec(p.get("PaymentAmount"))),
                "currency": p.get("PaymentCurrency"),
                "payment_status": p.get("PaymentStatus"),
                "clearing_date": p.get("ClearingDate"),
                "reconciliation": "reconciled" if p.get("ClearingDate") else "not reconciled",
                "bank_account": p.get("DisbursementBankAccountName"),
                "bank_account_number": p.get("DisbursementBankAccountNumber"),
                "payee": p.get("Payee"),
                "supplier_number": p.get("SupplierNumber"),
                "payment_method": p.get("PaymentMethod"),
            })
        facts = {
            "payments": out,
            "count": len(data),
            "total_amount": money(total),
            "filter": params.supplier or params.status or "",
        }
        if out:
            e = out[0]
            facts["example"] = (f"payment {e['payment_number']} on {e['payment_date']} of "
                                f"{e['amount']} {e['currency'] or ''} to {e['payee'] or '—'}, "
                                f"{e['payment_status']}, bank account "
                                f"{e['bank_account'] or 'n/a'}")
        return facts

    def answer_template(self, facts: dict) -> str:
        n = facts.get("count", 0)
        if not n:
            return "No supplier payment matched."
        base = (f"Showing {n:,} supplier payment(s) totalling {facts['total_amount']}.")
        if facts.get("example"):
            base += f" Example: {facts['example']}."
        return base
