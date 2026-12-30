"""Skill: supplier invoices with their purchase-order number, PO amount, receipt amount.

Covers "Show supplier invoices along with their associated purchase order numbers,
PO amounts, and receipt amounts."

Fusion fields (verified against the catalogue / pod):

    invoices.InvoiceNumber / Supplier / InvoiceAmount / PurchaseOrderNumber / InvoiceDate
    purchaseOrders.OrderNumber / Ordered / Total
    purchaseOrderSchedules.OrderNumber / ReceivedAmount / BilledAmount

Each invoice's PO number is used to look up the purchase order and its schedules.
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class InvoicePoReceiptsParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier name — limits the invoices to that supplier.")
    limit: int = Field(default=20, description="How many supplier invoices to show.")


class InvoicePoReceipts(Skill):
    name = "invoice_po_receipts"
    description = (
        "Show supplier invoices along with their associated purchase order number, the purchase "
        "order amount, and the receipt amount recorded against that purchase order."
    )
    result_key = "invoices"
    params_model = InvoicePoReceiptsParams

    INV_FIELDS = ["InvoiceNumber", "Supplier", "InvoiceAmount", "PurchaseOrderNumber",
                  "InvoiceDate"]
    PO_FIELDS = ["OrderNumber", "Ordered", "Total"]
    SCHED_FIELDS = ["OrderNumber", "Amount", "Quantity", "ReceivedQuantity",
                    "ReceivedAmount", "BilledAmount"]

    def plan(self, params: InvoicePoReceiptsParams) -> list[Step]:
        q = "PurchaseOrderNumber is not null"
        if params.supplier:
            q = f"Supplier='{params.supplier.strip()}'"
        return [
            Step("invoices", "invoices", q=q, fields=list(self.INV_FIELDS),
                 limit=max(1, params.limit)),
            Step("purchase_orders", "purchaseOrders",
                 fanout_from="invoices", fanout_field="PurchaseOrderNumber",
                 q_template="OrderNumber='{value}'", fields=list(self.PO_FIELDS),
                 max_parents=max(1, params.limit), tolerate_errors=True,
                 note="PO amount for each invoice's purchase order"),
            Step("schedules", "purchaseOrderSchedules",
                 fanout_from="invoices", fanout_field="PurchaseOrderNumber",
                 q_template="OrderNumber='{value}'", fields=list(self.SCHED_FIELDS),
                 max_parents=max(1, params.limit), tolerate_errors=True,
                 note="receipt amount for each invoice's purchase order"),
        ]

    def compute(self, rows: dict[str, list[dict]], params: InvoicePoReceiptsParams) -> dict:
        invs = rows.get("invoices") or []
        pos = rows.get("purchase_orders") or []
        scheds = rows.get("schedules") or []

        po_amount: dict[str, Decimal] = {}
        for p in pos:
            n = str(p.get("_parent") or p.get("OrderNumber") or "")
            if n:
                po_amount[n] = dec(p.get("Ordered"))

        received: dict[str, Decimal] = {}
        received_qty: dict[str, Decimal] = {}
        derived = False
        for s in scheds:
            n = str(s.get("_parent") or s.get("OrderNumber") or "")
            if not n:
                continue
            amt = dec(s.get("ReceivedAmount"))
            qty = dec(s.get("ReceivedQuantity"))
            if amt == 0 and qty > 0:
                # ReceivedAmount is not populated on this pod — derive it from
                # the schedule line amount pro-rated by the received quantity.
                line_qty = dec(s.get("Quantity"))
                if line_qty > 0:
                    amt = (dec(s.get("Amount")) * qty / line_qty)
                    derived = derived or amt > 0
            received[n] = received.get(n, Decimal("0")) + amt
            received_qty[n] = received_qty.get(n, Decimal("0")) + qty

        out = []
        for i in invs:
            po = str(i.get("PurchaseOrderNumber") or "")
            out.append({
                "invoice": i.get("InvoiceNumber"),
                "supplier": i.get("Supplier"),
                "invoice_amount": money(dec(i.get("InvoiceAmount"))),
                "purchase_order": po,
                "po_amount": money(po_amount.get(po, Decimal("0"))) if po in po_amount else None,
                "receipt_amount": money(received.get(po, Decimal("0"))) if po else None,
                "receipt_quantity": float(received_qty.get(po, Decimal("0"))) if po else None,
            })

        facts = {
            "invoices": out,
            "count": len(out),
            "supplier": params.supplier or "",
            "receipt_basis": (
                "receipt amount derived from the PO schedule line amount pro-rated by "
                "ReceivedQuantity (ReceivedAmount is not populated on this pod)"
                if derived else "purchaseOrderSchedules.ReceivedAmount"),
        }
        if out:
            example = out[0]
            facts["example"] = (f"invoice {example['invoice']} ({example['supplier']}) "
                                f"{example['invoice_amount']} on PO "
                                f"{example['purchase_order'] or '—'}, PO amount "
                                f"{example['po_amount'] or 'n/a'}, receipt "
                                f"{example['receipt_amount'] or 'n/a'}")
        return facts

    def answer_template(self, facts: dict) -> str:
        n = facts.get("count", 0)
        if not n:
            return "No supplier invoice with a purchase order number matched."
        base = f"Showing {n:,} supplier invoice(s) with their purchase order, PO amount and receipt amount."
        if facts.get("example"):
            base += f" Example: {facts['example']}."
        if facts.get("receipt_basis"):
            base += f" Receipt basis: {facts['receipt_basis']}."
        return base
