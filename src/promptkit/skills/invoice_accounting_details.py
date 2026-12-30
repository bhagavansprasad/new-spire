"""Skill: supplier invoices with accounting period, ledger, account combination, status.

Covers "Show supplier invoices with their accounting period, ledger name, account
combination, and accounting status."

Where each field comes from (verified on the pod):

    invoices.AccountingStatus / AccountingDate / LegalEntity / InvoiceAmount
    invoiceLines (child)  -> DistributionCombination    (the GL account combination)
    contractLegalEntityLedgers -> LegalEntityName -> LedgerName, PeriodSetName
    accountingPeriodsLOV       -> PeriodSetNameId -> PeriodNameId, StartDate, EndDate

`contractLegalEntityLedgers` is not documented in the 26D farfa OpenAPI but the
endpoint answers on the pod (200, 293 rows); the read is done by path.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money


class InvoiceAccountingDetailsParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier name — limits the invoices to that supplier.")
    limit: int = Field(default=15, description="How many supplier invoices to show.")


class InvoiceAccountingDetails(Skill):
    name = "invoice_accounting_details"
    description = (
        "Show supplier invoices with their accounting period, ledger name, account "
        "combination, and accounting status."
    )
    result_key = "invoices"
    params_model = InvoiceAccountingDetailsParams

    INV_FIELDS = ["InvoiceId", "InvoiceNumber", "Supplier", "InvoiceAmount",
                  "AccountingStatus", "AccountingDate", "LegalEntity"]
    LINE_FIELDS = ["LineNumber", "LineAmount", "DistributionCombination"]
    LEDGER_FIELDS = ["LegalEntityName", "LedgerName", "PeriodSetName", "CurrencyCode"]
    PERIOD_FIELDS = ["PeriodNameId", "PeriodSetNameId", "StartDate", "EndDate",
                     "AdjustmentPeriodFlag"]

    def plan(self, params: InvoiceAccountingDetailsParams) -> list[Step]:
        q = f"Supplier='{params.supplier.strip()}'" if params.supplier else None
        limit = max(1, params.limit)
        return [
            Step("invoices", "invoices", q=q, fields=list(self.INV_FIELDS), limit=limit),
            Step("invoice_lines", "invoices",
                 path="/invoices/{invoicesUniqID}/child/invoiceLines",
                 fanout_from="invoices", fanout_field="InvoiceId",
                 fanout_param="invoicesUniqID",
                 fields=list(self.LINE_FIELDS), max_parents=limit,
                 tolerate_errors=True,
                 note="account combination of each invoice (distribution combination)"),
            Step("ledgers", "contractLegalEntityLedgers",
                 path="/contractLegalEntityLedgers",
                 fields=list(self.LEDGER_FIELDS), fetch_all=True,
                 note="legal entity -> ledger name / period set"),
            Step("periods", "accountingPeriodsLOV", fields=list(self.PERIOD_FIELDS),
                 fetch_all=True, note="period name for an accounting date"),
        ]

    @staticmethod
    def _period_for(periods: list[dict], date: str) -> str:
        if not date:
            return ""
        for p in periods:
            start = str(p.get("StartDate") or "")
            end = str(p.get("EndDate") or "")
            if start and end and start <= date <= end and not p.get("AdjustmentPeriodFlag"):
                return str(p.get("PeriodNameId") or "")
        return ""

    def compute(self, rows: dict[str, list[dict]],
                params: InvoiceAccountingDetailsParams) -> dict:
        invs = rows.get("invoices") or []
        lines = rows.get("invoice_lines") or []
        ledgers = rows.get("ledgers") or []
        periods = rows.get("periods") or []

        ledger_by_le: dict[str, dict] = {}
        for l in ledgers:
            le = l.get("LegalEntityName")
            if le and le not in ledger_by_le:
                ledger_by_le[le] = l

        periods_by_set: dict[str, list[dict]] = {}
        for p in periods:
            periods_by_set.setdefault(str(p.get("PeriodSetNameId") or ""), []).append(p)

        combos_by_inv: dict[str, set] = {}
        for ln in lines:
            parent = str(ln.get("_parent") or "")
            combo = ln.get("DistributionCombination")
            if combo:
                combos_by_inv.setdefault(parent, set()).add(combo)

        out = []
        for i in invs:
            le = i.get("LegalEntity") or ""
            led = ledger_by_le.get(le) or {}
            ledger_name = led.get("LedgerName") or ""
            pset = led.get("PeriodSetName") or ""
            period = self._period_for(periods_by_set.get(pset, []), str(i.get("AccountingDate") or ""))
            combos = sorted(combos_by_inv.get(str(i.get("InvoiceId") or ""), set()))
            out.append({
                "invoice": i.get("InvoiceNumber"),
                "supplier": i.get("Supplier"),
                "invoice_amount": money(dec(i.get("InvoiceAmount"))),
                "accounting_status": i.get("AccountingStatus"),
                "accounting_date": i.get("AccountingDate"),
                "accounting_period": period,
                "ledger": ledger_name,
                "legal_entity": le,
                "account_combinations": combos,
            })

        facts = {"invoices": out, "count": len(out), "supplier": params.supplier or ""}
        if out:
            e = out[0]
            facts["example"] = (
                f"invoice {e['invoice']} ({e['supplier']}): accounting status "
                f"{e['accounting_status']}, period {e['accounting_period'] or 'n/a'} "
                f"({e['accounting_date']}), ledger {e['ledger'] or 'n/a'}, account "
                f"combination {', '.join(e['account_combinations'][:3]) or 'n/a'}")
        return facts

    def answer_template(self, facts: dict) -> str:
        n = facts.get("count", 0)
        if not n:
            return "No supplier invoice matched."
        base = (f"Showing {n:,} supplier invoice(s) with accounting period, ledger name, "
                f"account combination and accounting status.")
        if facts.get("example"):
            base += f" Example: {facts['example']}."
        return base
