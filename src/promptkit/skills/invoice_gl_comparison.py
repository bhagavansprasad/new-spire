"""Skill: compare AP invoice amounts with their accounted amounts.

Covers "Compare AP invoice amounts with their corresponding accounted amounts in
General Ledger."

What REST can and cannot give: the Financials REST surface exposes no per-invoice
GL journal-line link (`journalBatches` carries no invoice reference and is a
batch-level resource).  The account-side figure the REST surface does carry is
the invoice's own **accounting lines** — `invoices/{id}/child/invoiceLines`
(LineAmount + DistributionCombination), which is what posts to the ledger.  The
skill compares InvoiceAmount with the sum of those accounting-line amounts and
says so in the answer.
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class InvoiceGlComparisonParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier name — limits the comparison to that supplier.")
    limit: int = Field(default=15, description="How many invoices to compare.")


class InvoiceGlComparison(Skill):
    name = "invoice_gl_comparison"
    description = (
        "Compare AP invoice amounts with their corresponding accounted amounts (the invoice's "
        "accounting lines) and identify differences."
    )
    result_key = "comparison"
    params_model = InvoiceGlComparisonParams

    INV_FIELDS = ["InvoiceId", "InvoiceNumber", "Supplier", "InvoiceAmount",
                  "AccountingStatus", "AccountingDate", "InvoiceCurrency", "BaseAmount"]
    LINE_FIELDS = ["LineNumber", "LineAmount", "DistributionCombination"]

    def plan(self, params: InvoiceGlComparisonParams) -> list[Step]:
        q = f"Supplier='{params.supplier.strip()}'" if params.supplier else None
        limit = max(1, params.limit)
        return [
            Step("invoices", "invoices", q=q, fields=list(self.INV_FIELDS), limit=limit),
            Step("invoice_lines", "invoices",
                 path="/invoices/{invoicesUniqID}/child/invoiceLines",
                 fanout_from="invoices", fanout_field="InvoiceId",
                 fanout_param="invoicesUniqID", fields=list(self.LINE_FIELDS),
                 max_parents=limit, tolerate_errors=True,
                 note="the invoice's accounting lines (accounted side)"),
        ]

    def compute(self, rows: dict[str, list[dict]],
                params: InvoiceGlComparisonParams) -> dict:
        invs = rows.get("invoices") or []
        lines = rows.get("invoice_lines") or []

        by_invoice: dict[str, list[dict]] = {}
        for ln in lines:
            by_invoice.setdefault(str(ln.get("_parent") or ""), []).append(ln)

        compared = []
        diffs = []
        total_invoice = Decimal("0")
        total_lines = Decimal("0")
        for i in invs:
            iid = str(i.get("InvoiceId") or "")
            ls = by_invoice.get(iid) or []
            invoice_amount = dec(i.get("InvoiceAmount"))
            lines_total = sum((dec(x.get("LineAmount")) for x in ls), Decimal("0"))
            total_invoice += invoice_amount
            total_lines += lines_total
            diff = invoice_amount - lines_total
            committed = {
                "invoice": i.get("InvoiceNumber"),
                "supplier": i.get("Supplier"),
                "invoice_amount": money(invoice_amount),
                "accounted_amount": money(lines_total),
                "difference": money(diff),
                "accounting_status": i.get("AccountingStatus"),
                "line_count": len(ls),
            }
            compared.append(committed)
            if diff != 0:
                diffs.append(committed)

        return {
            "invoices_compared": len(compared),
            "invoices_with_difference": len(diffs),
            "total_invoice_amount": money(total_invoice),
            "total_accounted_amount": money(total_lines),
            "net_difference": money(total_invoice - total_lines),
            "comparison": compared[: max(1, params.limit)],
            "differences": diffs[: max(1, params.limit)],
            "basis": ("accounted amount = sum of the invoice's accounting lines "
                      "(invoiceLines.LineAmount); per-invoice GL journal detail is not "
                      "exposed by the Financials REST API"),
        }

    def answer_template(self, facts: dict) -> str:
        n = facts.get("invoices_compared", 0)
        if not n:
            return "No AP invoice matched for the comparison."
        base = (f"Compared {n:,} AP invoice(s): {facts['invoices_with_difference']:,} differ from "
                f"their accounted amount. Invoice total {facts['total_invoice_amount']}, "
                f"accounted {facts['total_accounted_amount']}, net difference "
                f"{facts['net_difference']}.")
        diffs = facts.get("differences") or []
        if diffs:
            d = diffs[0]
            base += (f" Example: invoice {d['invoice']} ({d['supplier']}) invoiced "
                     f"{d['invoice_amount']} vs accounted {d['accounted_amount']} — "
                     f"difference {d['difference']}.")
        base += f" Basis: {facts['basis']}."
        return base
