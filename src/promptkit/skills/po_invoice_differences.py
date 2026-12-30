"""Skill: purchase-order ordered amount vs matched supplier-invoice amounts.

Covers the prompt family "Compare purchase order amounts with corresponding
supplier invoice amounts and identify differences."

Fusion fields (verified against the catalogue / pod):

    purchaseOrders.OrderNumber            the PO number (join key)
    purchaseOrders.Ordered                the ordered amount
    purchaseOrders.Supplier               supplier name on the PO
    invoices.PurchaseOrderNumber          the PO an invoice is matched to
    invoices.InvoiceAmount                the invoiced amount

Scope: a specific PO number, a supplier, or — when the prompt names neither —
every purchase order that has a matched invoice.  An invoice whose
PurchaseOrderNumber matches no purchase order is counted and disclosed, never
silently dropped.
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, SkillError, Step
from .util import dec, money


class PoInvoiceDifferencesParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier name — limits the comparison to that supplier.")
    po_number: str | None = Field(
        default=None, description="A single purchase order number, e.g. '162034'.")
    limit: int = Field(default=25, description="Max differing purchase orders to list.")


class PoInvoiceDifferences(Skill):
    name = "po_invoice_differences"
    description = (
        "Compare purchase-order ordered amounts with the supplier-invoice amounts matched to "
        "them (join on purchase-order number) and identify the purchase orders whose ordered "
        "and invoiced amounts differ. Scope by supplier and/or a purchase order number."
    )
    result_key = "differences"
    params_model = PoInvoiceDifferencesParams

    PO_FIELDS = ["OrderNumber", "Supplier", "Ordered", "Status"]
    INV_FIELDS = ["InvoiceNumber", "Supplier", "InvoiceAmount", "PurchaseOrderNumber",
                  "InvoiceDate"]

    def plan(self, params: PoInvoiceDifferencesParams) -> list[Step]:
        if params.po_number:
            po = params.po_number.strip()
            return [
                Step("purchase_orders", "purchaseOrders", q=f"OrderNumber='{po}'",
                     fields=list(self.PO_FIELDS), fetch_all=True),
                Step("invoices", "invoices", q=f"PurchaseOrderNumber='{po}'",
                     fields=list(self.INV_FIELDS), fetch_all=True),
            ]
        if params.supplier:
            sup = params.supplier.strip()
            return [
                Step("purchase_orders", "purchaseOrders", q=f"Supplier='{sup}'",
                     fields=list(self.PO_FIELDS), fetch_all=True),
                Step("invoices", "invoices", q=f"Supplier='{sup}'",
                     fields=list(self.INV_FIELDS), fetch_all=True),
            ]
        # no scope named: every purchase order that has a matched invoice
        return [
            Step("invoices", "invoices", q="PurchaseOrderNumber is not null",
                 fields=list(self.INV_FIELDS), fetch_all=True),
            Step("purchase_orders", "purchaseOrders",
                 fields=list(self.PO_FIELDS), fetch_all=True),
        ]

    def compute(self, rows: dict[str, list[dict]], params: PoInvoiceDifferencesParams) -> dict:
        pos = rows.get("purchase_orders") or []
        invs = rows.get("invoices") or []

        po_by_num: dict[str, dict] = {}
        for p in pos:
            n = str(p.get("OrderNumber") or "")
            if n and n not in po_by_num:
                po_by_num[n] = p

        invoiced: dict[str, Decimal] = {}
        count_inv: dict[str, int] = {}
        linked_invs = unlinked_invs = 0
        for i in invs:
            n = str(i.get("PurchaseOrderNumber") or "")
            if n and n in po_by_num:
                invoiced[n] = invoiced.get(n, Decimal("0")) + dec(i.get("InvoiceAmount"))
                count_inv[n] = count_inv.get(n, 0) + 1
                linked_invs += 1
            else:
                unlinked_invs += 1

        compared = sorted(invoiced)

        if params.po_number:
            # a specific PO: show it even when no invoice is matched
            po = params.po_number.strip()
            if po in po_by_num and po not in invoiced:
                invoiced[po] = Decimal("0")
                count_inv[po] = 0
                compared = [po]

        total_ordered = sum((dec(po_by_num[n].get("Ordered")) for n in compared), Decimal("0"))
        total_invoiced = sum((invoiced[n] for n in compared), Decimal("0"))

        diffs = []
        for n in compared:
            ordered = dec(po_by_num[n].get("Ordered"))
            inv = invoiced[n]
            d = inv - ordered
            if d != 0:
                diffs.append({
                    "purchase_order": n,
                    "supplier": po_by_num[n].get("Supplier") or "",
                    "ordered": money(ordered),
                    "invoiced": money(inv),
                    "difference": money(d),
                    "invoices": count_inv[n],
                })
        diffs.sort(key=lambda x: abs(float(x["difference"].replace(",", ""))), reverse=True)

        facts = {
            "scope": ("po " + params.po_number) if params.po_number
                     else ("supplier " + params.supplier) if params.supplier
                     else "all purchase orders with a matched invoice",
            "purchase_orders_compared": len(compared),
            "purchase_orders_with_difference": len(diffs),
            "total_ordered": money(total_ordered),
            "total_invoiced": money(total_invoiced),
            "net_difference": money(total_invoiced - total_ordered),
            "invoices_linked": linked_invs,
            "invoices_unlinked": unlinked_invs,
            "differences": diffs[: max(1, params.limit)],
            "differences_total": len(diffs),
        }
        if params.po_number and params.po_number.strip() not in po_by_num:
            facts["not_found"] = True
            facts["message"] = f"No purchase order with number {params.po_number.strip()} was found."
        return facts

    def answer_template(self, facts: dict) -> str:
        if facts.get("not_found"):
            return facts["message"]
        n = facts.get("purchase_orders_compared", 0)
        if n == 0:
            return ("No purchase order with a matched supplier invoice was found for this scope.")
        diffs = facts.get("differences") or []
        base = (f"Compared {n:,} purchase order(s) with matched supplier invoices "
                f"({facts['scope']}): {facts['purchase_orders_with_difference']:,} show a difference. "
                f"Ordered {facts['total_ordered']}, invoiced {facts['total_invoiced']}, "
                f"net difference {facts['net_difference']}.")
        if diffs:
            d = diffs[0]
            base += (f" Largest: PO {d['purchase_order']} ({d['supplier']}) ordered {d['ordered']} "
                     f"vs invoiced {d['invoiced']} — difference {d['difference']}.")
            if facts.get("differences_total", 0) > len(diffs):
                base += (f" Showing the top {len(diffs)} of {facts['differences_total']} "
                         f"differing purchase orders.")
        if facts.get("invoices_unlinked"):
            base += (f" {facts['invoices_unlinked']:,} invoice(s) in scope carry no matching "
                     f"purchase order and are excluded.")
        return base
