"""Skill: compare purchase-order 'ordered' value against supplier-invoice value.

Covers the question family "compare ordered vs invoiced" for either

  * a specific purchase order   ("Compare ordered vs invoiced for purchase order 162034.")
  * all purchase orders of a supplier ("Compare ordered vs invoiced for Lee Supplies.")

Fusion fields used (from the compiled catalogue, verified live):

  purchaseOrders.OrderNumber      the PO number
  purchaseOrders.Ordered          the ordered amount (sum of line amounts)
  purchaseOrders.Supplier         supplier name on the PO
  invoices.PurchaseOrderNumber    the PO number an invoice is matched to
  invoices.InvoiceAmount          the invoiced amount

The join is invoices.PurchaseOrderNumber == purchaseOrders.OrderNumber.  Any
invoice of the supplier that carries no matching PO is counted, disclosed and
excluded from the comparison.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

from pydantic import BaseModel, Field

from .base import Skill, SkillError, Step


class CompareOrderedInvoicedParams(BaseModel):
    po_number: str | None = Field(
        default=None,
        description="A specific purchase order number, e.g. '162034'.",
    )
    supplier: str | None = Field(
        default=None,
        description="A supplier name, e.g. 'Lee Supplies' — covers ALL purchase orders of that supplier.",
    )


def _dec(value) -> Decimal:
    if value is None:
        return Decimal("0")
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return Decimal("0")


def _money(value: Decimal) -> str:
    return f"{value:,.2f}"


class CompareOrderedInvoiced(Skill):
    name = "compare_ordered_invoiced"
    description = (
        "Compare purchase-order ordered amounts against supplier-invoice amounts "
        "('ordered vs invoiced') and report the difference. Scope by a specific "
        "purchase order number, or by a supplier name (all POs of that supplier)."
    )
    result_key = "comparison"
    params_model = CompareOrderedInvoicedParams

    # ---- plan ----

    # Only the fields the comparison needs — keeps every row a few hundred bytes,
    # so a full supplier scope fits comfortably in one MCP payload.
    _PO_FIELDS = ["OrderNumber", "Supplier", "Ordered", "Total", "Status", "OrderDate"]
    _INVOICE_FIELDS = ["InvoiceNumber", "Supplier", "SupplierNumber",
                       "InvoiceAmount", "PurchaseOrderNumber", "InvoiceDate"]

    def plan(self, params: CompareOrderedInvoicedParams) -> list[Step]:
        if params.po_number:
            po = params.po_number.strip()
            return [
                Step("purchase_orders", "purchaseOrders", q=f"OrderNumber='{po}'",
                     fields=list(self._PO_FIELDS),
                     note=f"purchase order {po}", fetch_all=True),
                Step("invoices", "invoices", q=f"PurchaseOrderNumber='{po}'",
                     fields=list(self._INVOICE_FIELDS),
                     note=f"invoices matched to PO {po}", fetch_all=True),
            ]
        if params.supplier:
            sup = params.supplier.strip()
            return [
                Step("purchase_orders", "purchaseOrders", q=f"Supplier='{sup}'",
                     fields=list(self._PO_FIELDS),
                     note=f"all purchase orders of {sup}", fetch_all=True),
                Step("invoices", "invoices", q=f"Supplier='{sup}'",
                     fields=list(self._INVOICE_FIELDS),
                     note=f"all invoices of {sup}", fetch_all=True),
            ]
        raise SkillError("compare_ordered_invoiced needs a po_number or a supplier")

    # ---- compute ----

    def compute(self, rows: dict[str, list[dict]],
                params: CompareOrderedInvoicedParams) -> dict:
        pos = rows.get("purchase_orders") or []
        invs = rows.get("invoices") or []

        if params.po_number:
            return self._compute_po(params, pos, invs)
        if params.supplier:
            return self._compute_supplier(params, pos, invs)
        raise SkillError("compare_ordered_invoiced needs a po_number or a supplier")

    @staticmethod
    def _compute_po(params: CompareOrderedInvoicedParams,
                    pos: list[dict], invs: list[dict]) -> dict:
        po_number = (params.po_number or "").strip()
        if not pos:
            return {
                "purchase_order": po_number,
                "found": False,
                "message": f"No purchase order with number {po_number} was found.",
            }
        ordered = sum((_dec(p.get("Ordered")) for p in pos), Decimal("0"))
        invoiced = sum((_dec(i.get("InvoiceAmount")) for i in invs), Decimal("0"))
        diff = invoiced - ordered
        supplier = pos[0].get("Supplier") or ""
        if diff > 0:
            verdict = "over-invoiced"
        elif diff < 0:
            verdict = "under-invoiced"
        else:
            verdict = "fully invoiced"
        return {
            "found": True,
            "purchase_order": po_number,
            "supplier": supplier,
            "ordered": _money(ordered),
            "invoiced": _money(invoiced),
            "invoice_count": len(invs),
            "difference": _money(abs(diff)),
            "difference_signed": _money(diff),
            "verdict": verdict,
        }

    @staticmethod
    def _compute_supplier(params: CompareOrderedInvoicedParams,
                          pos: list[dict], invs: list[dict]) -> dict:
        supplier = (params.supplier or "").strip()
        ordered = sum((_dec(p.get("Ordered")) for p in pos), Decimal("0"))
        poset = {str(p.get("OrderNumber")) for p in pos if p.get("OrderNumber") is not None}

        linked, unlinked = [], []
        for i in invs:
            pon = str(i.get("PurchaseOrderNumber") or "")
            (linked if pon and pon in poset else unlinked).append(i)

        invoiced = sum((_dec(i.get("InvoiceAmount")) for i in linked), Decimal("0"))
        diff = ordered - invoiced
        return {
            "supplier": supplier,
            "purchase_orders": len(pos),
            "ordered": _money(ordered),
            "invoiced": _money(invoiced),
            "difference": _money(diff),
            "invoices": len(invs),
            "invoices_linked": len(linked),
            "invoices_unlinked": len(unlinked),
            "verdict": ("ordered value without a PO-matched invoice"
                        if diff > 0 else "invoiced covers ordered" if diff <= 0 else ""),
        }

    # ---- deterministic fallback answer ----

    def answer_template(self, facts: dict) -> str:
        if facts.get("found") is False:
            return facts.get("message", "No matching purchase order was found.")

        if "purchase_order" in facts and "supplier" in facts and "purchase_orders" not in facts:
            n = facts["invoice_count"]
            noun = "invoice" if n == 1 else "invoices"
            supplier = facts.get("supplier") or ""
            head = (f"PO {facts['purchase_order']} ({supplier})" if supplier
                    else f"PO {facts['purchase_order']}")
            verdict = facts.get("verdict", "")
            return (f"{head}: ordered {facts['ordered']}, invoiced {facts['invoiced']} "
                    f"across {n} {noun} — {verdict} by {facts['difference']}.")

        # supplier scope
        supplier = facts.get("supplier", "")
        base = (f"{supplier}: across {facts.get('purchase_orders', 0):,} purchase order(s), "
                f"ordered {facts['ordered']} and PO-matched invoiced {facts['invoiced']}")
        unlinked = facts.get("invoices_unlinked", 0)
        try:
            diff_num = Decimal(str(facts["difference"]).replace(",", ""))
        except InvalidOperation:
            diff_num = Decimal("0")
        if diff_num > 0:
            base += f" — {facts['difference']} of ordered value has no PO-matched invoice."
        elif diff_num < 0:
            base += f" — PO-matched invoiced exceeds ordered by {_money(abs(diff_num))}."
        else:
            base += " — ordered and PO-matched invoiced match."
        if unlinked:
            base += (f" {unlinked:,} of this supplier's invoices were not linked to a PO "
                     f"and are excluded from the comparison.")
        return base
