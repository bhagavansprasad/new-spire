"""Skill: AP invoices associated with suppliers whose payment sites are inactive.

Covers "Show AP invoices associated with suppliers whose payment sites are
inactive."

Fusion fields (verified on the pod):

    suppliers (root)                       SupplierId / Supplier / SupplierNumber
    suppliers/{id}/child/sites             SupplierSite / Status / InactiveDate
                                           / SitePurposePayFlag
    invoices (q=SupplierSite='<site>')     InvoiceNumber / Supplier / SupplierSite
                                           / InvoiceAmount / InvoiceDate

An inactive payment site = a site with SitePurposePayFlag true where Status is
not ACTIVE or InactiveDate is set.  Invoices carry the site name (`SupplierSite`),
so the invoice read is scoped by the site name of each inactive site.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class InactiveSiteInvoicesParams(BaseModel):
    limit: int = Field(default=50, description="Max invoices to list.")
    supplier: str | None = Field(
        default=None, description="Supplier name to restrict the scan to.")


class InactiveSiteInvoices(Skill):
    name = "inactive_site_invoices"
    description = (
        "Show AP invoices associated with suppliers whose payment sites are inactive "
        "(supplier sites with SitePurposePayFlag and status not ACTIVE or an inactive date)."
    )
    result_key = "invoices"
    params_model = InactiveSiteInvoicesParams

    SUP_FIELDS = ["SupplierId", "Supplier", "SupplierNumber"]
    SITE_FIELDS = ["SupplierSite", "SupplierSiteId", "Status", "InactiveDate",
                   "SitePurposePayFlag"]
    INV_FIELDS = ["InvoiceNumber", "Supplier", "SupplierSite", "InvoiceAmount",
                  "InvoiceDate", "AccountingStatus"]

    _INACTIVE_PAY_SITE = [
        {"field": "SitePurposePayFlag", "is_true": True},
        {"any_of": [
            {"field": "Status", "not_equals": "ACTIVE"},
            {"field": "InactiveDate", "not_null": True},
        ]},
    ]

    def plan(self, params: InactiveSiteInvoicesParams) -> list[Step]:
        sup_q = f"Supplier='{params.supplier.strip()}'" if params.supplier else None
        return [
            Step("suppliers", "suppliers", q=sup_q, fields=list(self.SUP_FIELDS),
                 fetch_all=True),
            Step("sites", "suppliers",
                 path="/suppliers/{SupplierId}/child/sites",
                 fanout_from="suppliers", fanout_field="SupplierId",
                 fanout_param="SupplierId", fields=list(self.SITE_FIELDS),
                 tolerate_errors=True, result_where=list(self._INACTIVE_PAY_SITE),
                 note="sites of each supplier filtered to inactive payment sites"),
            Step("invoices", "invoices",
                 fanout_from="sites", fanout_field="SupplierSite",
                 q_template="SupplierSite='{value}'", fields=list(self.INV_FIELDS),
                 limit=20, max_parents=200, tolerate_errors=True,
                 note="invoices booked to an inactive payment site"),
        ]

    def compute(self, rows: dict[str, list[dict]],
                params: InactiveSiteInvoicesParams) -> dict:
        sups = rows.get("suppliers") or []
        sites = rows.get("sites") or []
        invs = rows.get("invoices") or []

        sup_by_id = {str(s.get("SupplierId") or ""): s for s in sups}

        inactive_sites = []
        for st in sites:
            sid = str(st.get("_parent") or "")
            sup = sup_by_id.get(sid) or {}
            inactive_sites.append({
                "supplier": sup.get("Supplier") or "",
                "supplier_number": sup.get("SupplierNumber") or "",
                "site": st.get("SupplierSite"),
                "status": st.get("Status"),
                "inactive_date": st.get("InactiveDate"),
            })

        out = []
        for i in invs[: max(1, params.limit)]:
            out.append({
                "invoice": i.get("InvoiceNumber"),
                "supplier": i.get("Supplier"),
                "site": i.get("SupplierSite"),
                "amount": money(dec(i.get("InvoiceAmount"))),
                "invoice_date": i.get("InvoiceDate"),
                "accounting_status": i.get("AccountingStatus"),
            })

        facts = {
            "suppliers_scanned": len(sups),
            "inactive_payment_sites": len(inactive_sites),
            "inactive_sites": inactive_sites[:20],
            "invoices": out,
            "invoice_count": len(invs),
        }
        if inactive_sites:
            s0 = inactive_sites[0]
            facts["example_site"] = (f"{s0['supplier']} — site {s0['site']} "
                                     f"({s0['status'] or 'inactive'}"
                                     + (f", inactive since {s0['inactive_date']}"
                                        if s0["inactive_date"] else "") + ")")
        if out:
            e = out[0]
            facts["example_invoice"] = (f"invoice {e['invoice']} ({e['supplier']}, site "
                                        f"{e['site']}) {e['amount']} on {e['invoice_date']}")
        return facts

    def answer_template(self, facts: dict) -> str:
        sites = facts.get("inactive_payment_sites", 0)
        scanned = facts.get("suppliers_scanned", 0)
        if not sites:
            return (f"Scanned {scanned:,} supplier(s) and found no inactive payment site, "
                    f"so no AP invoice is associated with one.")
        n = facts.get("invoice_count", 0)
        base = (f"Found {sites} inactive payment site(s) across {scanned:,} supplier(s); "
                f"{n:,} AP invoice(s) are booked against them.")
        if facts.get("example_site"):
            base += f" Site example: {facts['example_site']}."
        if facts.get("example_invoice"):
            base += f" Invoice example: {facts['example_invoice']}."
        return base
