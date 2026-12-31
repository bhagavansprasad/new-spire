#!/usr/bin/env python3
"""probe_holistic_queries.py — test the holistic claim on the 24 family A/B refusals.

The claim under test
--------------------
Spire's refusals are not caused by missing schema; they are caused by a
closed, hand-written list of query SHAPES. If that is true, the 24 most
common refusals (family A = operation not declared 14, family B = filter
owned by another entity 10) should be expressible as ordinary predicates
and aggregations over the GENERATED schema — with no new code, only:

  * L1 schema   : resources + attributes + types (from the OpenAPI catalogue)
  * L2 vocabulary: the status VALUES on the pod (measured here)
  * L3 paths    : generated joins from FKs + child collections
  * L4 operators: filter / sum / avg / count / group_by / rank / bucket /
                  ratio / period_over_period / derived_duration / having
  * L5 metrics  : declared business definitions (aging_bucket, outstanding, ...)

For every probe this script records:
  1. the expression (resource, where-clause, measure, group-by)
  2. whether every identifier it uses exists AND is queryable in the catalogue
  3. whether the REST q= clause compiles on the pod (HTTP 200) and its count
  4. the verdict:
        expressible  — no new code; an operator over existing attributes
        curated      — needs a DECLARED metric (definition, signed once)
        path         — needs a join path (generated from FK / child collection)
        blocked      — a data path the REST API does not expose

Run:  /home/bhagavan/virtenv/spire/bin/python scripts/probe_holistic_queries.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data" / "catalogue.json"
FUSION_ROOT = "/fscmRestApi/resources/11.13.18.05"


# ---------------------------------------------------------------------------
# The 24 probes: 14 family A + 10 family B, from
# docs/design/FIX_PLAN_FRAMEWORK.md §11 (the 72-row mapping table).
# ---------------------------------------------------------------------------
PROBES: list[dict] = [
    # ---------------- Family A — operation / metric not declared (14) -------
    dict(id="98.11", family="A", resource="receivablesInvoices",
         prompt="Can you generate a report showing customer balances across four aging buckets?",
         where=None,
         measure="sum(InvoiceBalanceAmount)",
         group_by="bucket(DueDate, [30,60,90,+inf])",
         needs="operator `bucket` + metric `aging_bucket` (boundaries + date field)",
         verdict="curated",
         identifiers=["InvoiceBalanceAmount", "DueDate"]),
    dict(id="98.14", family="A", resource="receivablesInvoices",
         prompt="Can you provide an aging analysis using a common currency?",
         where=None,
         measure="sum(convert(InvoiceBalanceAmount, InvoiceCurrencyCode -> reporting currency))",
         group_by="bucket(DueDate, [30,60,90,+inf])",
         needs="metric `aging_bucket` + declared currency-rate source (currencyRates)",
         verdict="curated",
         identifiers=["InvoiceBalanceAmount", "DueDate", "InvoiceCurrencyCode"]),
    dict(id="99.1", family="A", resource="invoices",
         prompt="What is the total outstanding liability in Accounts Payable?",
         where="PaidStatus<>'Paid'",
         measure="sum(InvoiceAmount - AmountPaid)",
         group_by=None,
         needs="operator `sum` + metric `outstanding`",
         verdict="expressible",
         identifiers=["InvoiceAmount", "AmountPaid", "PaidStatus"]),
    dict(id="99.6", family="A", resource="invoices",
         prompt="Which suppliers have the highest average invoice values?",
         where=None,
         measure="avg(InvoiceAmount)",
         group_by="Supplier, order by avg(InvoiceAmount) desc, top N",
         needs="operator `avg` + `group_by` + `rank`",
         verdict="expressible",
         identifiers=["InvoiceAmount", "Supplier"]),
    dict(id="99.7", family="A", resource="invoices + invoiceApprovalsAndNotificationsHistory",
         prompt="What is the average time taken to process an invoice from creation to approval?",
         where=None,
         measure="avg(date(approval.CreationDate) - date(invoice.CreationDate))",
         group_by=None,
         needs="operator `derived_duration` + path invoice→approval history (InvoiceId)",
         verdict="curated",
         identifiers=["CreationDate"]),
    dict(id="99.10", family="A", resource="invoices",
         prompt="Which suppliers have experienced the highest increase in invoice value compared with the previous period?",
         where=None,
         measure="sum(InvoiceAmount) per period(InvoiceDate, month) -> delta vs previous",
         group_by="Supplier, order by delta desc",
         needs="operator `period_over_period` + declared period definition",
         verdict="curated",
         identifiers=["InvoiceAmount", "InvoiceDate", "Supplier"]),
    dict(id="99.11", family="A", resource="invoices + payablesPayments",
         prompt="What percentage of invoices were paid before their due dates?",
         where="PaidStatus='Paid'",
         measure="count(payment.PaymentDate <= invoice.DueDate) / count(*)",
         group_by=None,
         needs="operator `ratio` + metric `paid_before_due_rate` + path invoice→payment date",
         verdict="curated",
         identifiers=["PaidStatus", "DueDate"]),
    dict(id="99.12", family="A", resource="invoices",
         prompt="Which payment terms are associated with the highest outstanding liabilities?",
         where="PaidStatus<>'Paid'",
         measure="sum(InvoiceAmount - AmountPaid)",
         group_by="PaymentTerms, order by sum desc",
         needs="operator `sum` + `group_by` + `rank`",
         verdict="expressible",
         identifiers=["InvoiceAmount", "AmountPaid", "PaidStatus", "PaymentTerms"]),
    dict(id="99.13", family="A", resource="invoices",
         prompt="What is the monthly trend in invoice processing volume?",
         where=None,
         measure="count(*)",
         group_by="period(InvoiceDate, month)",
         needs="operator `group_by` on a date period",
         verdict="expressible",
         identifiers=["InvoiceDate"]),
    dict(id="99.15", family="A", resource="invoices",
         prompt="What is the distribution of AP liabilities across different currencies?",
         where="PaidStatus<>'Paid'",
         measure="sum(InvoiceAmount - AmountPaid)",
         group_by="InvoiceCurrency",
         needs="operator `sum` + `group_by`",
         verdict="expressible",
         identifiers=["InvoiceAmount", "AmountPaid", "PaidStatus", "InvoiceCurrency"]),
    dict(id="99.18", family="A", resource="invoices",
         prompt="Which suppliers have the highest number of invoices awaiting payment?",
         where="PaidStatus<>'Paid'",
         measure="count(*)",
         group_by="Supplier, order by count desc",
         needs="operator `count` + `group_by` + `rank`",
         verdict="expressible",
         identifiers=["PaidStatus", "Supplier"]),
    dict(id="100.9", family="A", resource="invoices -> invoiceLines -> invoiceDistributions",
         prompt="Summarize AP liability balances by General Ledger liability account.",
         where=None,
         measure="sum(DistributionAmount)",
         group_by="DistributionCombination (AccountType='L')",
         needs="data path: invoiceDistributions is reachable only via the line's opaque links[0].href",
         verdict="blocked",
         identifiers=["DistributionAmount", "DistributionCombination"]),
    dict(id="100.10", family="A", resource="invoices",
         prompt="Which accounting periods contain AP invoices that have not been fully accounted?",
         where="AccountingStatus<>'Accounted'",
         measure="count(*)",
         group_by="period(AccountingDate)",
         needs="operator `group_by` on a date period",
         verdict="expressible",
         identifiers=["AccountingStatus", "AccountingDate"]),
    dict(id="100.14", family="A", resource="payablesPayments",
         prompt="Summarize outstanding AP payments by payment bank account and currency.",
         where="PaymentStatus<>'Cleared'",
         measure="sum(PaymentAmount)",
         group_by="DisbursementBankAccountName, PaymentCurrency",
         needs="operator `sum` + `group_by` (two dimensions)",
         verdict="expressible",
         identifiers=["PaymentAmount", "PaymentStatus", "DisbursementBankAccountName", "PaymentCurrency"]),

    # ---------------- Family B — filter owned by another entity (10) --------
    dict(id="99.8", family="B", resource="invoices",
         prompt="Which invoices have been approved but are not yet paid?",
         where="ApprovalStatus<>'Required';PaidStatus<>'Paid'",
         measure="count(*)",
         group_by=None,
         needs="two predicates on existing columns (composition + AND)",
         verdict="expressible",
         identifiers=["ApprovalStatus", "PaidStatus"]),
    dict(id="99.9", family="B+A", resource="invoices",
         prompt="What is the total value of invoices rejected during approval?",
         where="ApprovalStatus='Rejected'",
         measure="sum(InvoiceAmount)",
         group_by=None,
         needs="predicate on ApprovalStatus + operator `sum`",
         verdict="expressible",
         identifiers=["ApprovalStatus", "InvoiceAmount"]),
    dict(id="99.14", family="B", resource="invoices",
         prompt="Which suppliers have invoices pending for an unusually long time?",
         where="ApprovalStatus='Required';InvoiceDate<'2026-09-01'",
         measure="count(*)",
         group_by="Supplier",
         needs="predicate on ApprovalStatus + a declared age window + `group_by`",
         verdict="expressible",
         identifiers=["ApprovalStatus", "InvoiceDate", "Supplier"]),
    dict(id="99.17", family="B+A", resource="invoices",
         prompt="What is the total value of invoices that have not yet entered the approval process?",
         where="ApprovalStatus='Not required'",
         measure="sum(InvoiceAmount)",
         group_by=None,
         needs="value mapping ('not yet entered approval' -> a declared ApprovalStatus value) + `sum`",
         verdict="expressible",
         identifiers=["ApprovalStatus", "InvoiceAmount"]),
    dict(id="99.22", family="B", resource="invoices",
         prompt="Display invoice number, supplier name, invoice date, due date, and days overdue for outstanding invoices.",
         where="PaidStatus<>'Paid'",
         measure="derived days_overdue = today - DueDate",
         group_by=None,
         needs="predicate + derived column (a computed field)",
         verdict="expressible",
         identifiers=["InvoiceNumber", "Supplier", "InvoiceDate", "DueDate", "PaidStatus"]),
    dict(id="100.4", family="B", resource="invoices -> invoiceLines vs purchaseOrders -> lines -> schedules",
         prompt="Identify invoices where the invoiced quantity exceeds the quantity received against the purchase order.",
         where="invoiced qty > received qty (per PO line)",
         measure="sum(invoiceLines.Quantity) vs sum(schedules.ReceivedQuantity)",
         group_by="PurchaseOrderNumber, LineNumber",
         needs="path invoiceLines <-> PO schedules (join on PurchaseOrderNumber + LineNumber)",
         verdict="path",
         identifiers=["PurchaseOrderNumber", "Quantity", "ReceivedQuantity"]),
    dict(id="100.5", family="B", resource="purchaseOrders -> lines -> schedules vs invoices",
         prompt="Which purchase orders have received goods or services but have no corresponding supplier invoice?",
         where="schedules.ReceivedQuantity>0 AND NOT EXISTS invoice on same PurchaseOrderNumber",
         measure="count(*)",
         group_by=None,
         needs="path PO -> schedules + anti-join PO number -> invoices",
         verdict="path",
         identifiers=["OrderNumber", "ReceivedQuantity", "PurchaseOrderNumber"]),
    dict(id="100.8", family="B", resource="invoices",
         prompt="Identify AP invoices that have been validated but are not yet transferred to General Ledger.",
         where="ValidationStatus='Validated';AccountingStatus<>'Accounted'",
         measure="count(*)",
         group_by=None,
         needs="two predicates on existing columns (composition + AND)",
         verdict="expressible",
         identifiers=["ValidationStatus", "AccountingStatus"]),
    dict(id="100.16", family="B", resource="suppliers -> sites -> invoices",
         prompt="Show AP invoices associated with suppliers whose payment sites are inactive.",
         where="sites.SitePurposePayFlag=true AND sites.Status<>'ACTIVE'",
         measure="count(*)",
         group_by=None,
         needs="path supplier -> sites child + filter on site status",
         verdict="path",
         identifiers=["SitePurposePayFlag", "Status", "SupplierSite"]),
    dict(id="100.18", family="B", resource="suppliers -> sites (having count > 1)",
         prompt="Which suppliers have multiple active payment sites associated with AP transactions?",
         where="count(active sites) > 1 AND EXISTS invoice",
         measure="count(*)",
         group_by="Supplier",
         needs="path supplier -> sites + operator `having` (count > 1)",
         verdict="path",
         identifiers=["Status", "Supplier"]),
]


# ---------------------------------------------------------------------------
def _creds() -> tuple[str, str, str]:
    base = os.environ.get("IKS_FUSION_BASE_URL", "").rstrip("/")
    user = os.environ.get("IKS_FUSION_USERNAME", "")
    pw = os.environ.get("IKS_FUSION_PASSWORD", "")
    if not (base and user and pw):
        raise SystemExit("IKS_FUSION_BASE_URL / USERNAME / PASSWORD not set")
    return base, user, pw


def _resources(probe: dict) -> list[str]:
    """All resource names mentioned in the probe's `resource` string."""
    raw = re.split(r"\s*(?:->|\+|vs)\s*", probe["resource"])
    out = []
    for part in raw:
        part = part.strip()
        for name in re.split(r"\s+", part):
            name = name.strip("()")
            if name and name in CAT_NAMES:
                out.append(name)
    return out or [probe["resource"].strip()]


CAT_NAMES: set[str] = set()


def _catalogue_checks(cat: dict, probe: dict) -> list[str]:
    """Return the list of identifier problems for this probe."""
    problems: list[str] = []
    res = _resources(probe)
    if not res:
        return [f"resource `{probe['resource']}` not in catalogue"]
    # attribute lookup: the primary resource wins, then other resources,
    # then child collections (a child must never mask a parent's flag).
    attrs: dict[str, dict] = {}
    for name in res:
        r = cat.get(name) or {}
        for k, v in (r.get("attributes") or {}).items():
            attrs.setdefault(k, v)
    for name in res:
        r = cat.get(name) or {}
        for ch in r.get("children_detail") or []:
            for k, v in (ch.get("attributes") or {}).items():
                attrs.setdefault(k, v)
    for ident in probe["identifiers"]:
        if ident in attrs:
            if not attrs[ident].get("queryable"):
                problems.append(f"{ident} present but NOT queryable")
        else:
            problems.append(f"{ident} NOT in catalogue")
    return problems


def _pod_check(cl: httpx.Client, root: str, probe: dict) -> dict:
    """Run the probe's where-clause against the pod. Returns status/count."""
    if probe.get("where") is None or probe.get("verdict") in ("path", "blocked"):
        return {"status": "n/a", "count": None}
    res = _resources(probe)
    resource = probe.get("pod_resource") or (res[0] if res else None)
    if resource is None:
        return {"status": "n/a (no resource)", "count": None}
    q = probe["where"]
    try:
        r = cl.get(f"{root}/{resource}",
                   params={"limit": 1, "q": q, "totalResults": "true",
                           "onlyData": "true"})
    except Exception as exc:                                   # noqa: BLE001
        return {"status": f"error {type(exc).__name__}", "count": None}
    if r.status_code != 200:
        return {"status": f"HTTP {r.status_code}", "count": None,
                "sample": r.text[:120].replace("\n", " ")}
    return {"status": "200", "count": r.json().get("totalResults")}


def main() -> int:
    cat = json.load(open(CATALOGUE))["resources"]
    CAT_NAMES.update(cat)
    base, user, pw = _creds()
    root = base + FUSION_ROOT

    rows = []
    with httpx.Client(auth=(user, pw), timeout=120, verify=False) as cl:
        for p in PROBES:
            problems = _catalogue_checks(cat, p)
            pod = _pod_check(cl, root, p)
            rows.append({"probe": p, "problems": problems, "pod": pod})

    # ---- report -----------------------------------------------------------
    print(f"{'id':<7} {'fam':<4} {'verdict':<12} {'cat':<6} {'pod':<10} {'count':>8}  resource")
    print("-" * 110)
    ok_cat = 0
    for r in rows:
        p, prob, pod = r["probe"], r["problems"], r["pod"]
        cat_ok = "OK" if not prob else "MISS"
        if not prob:
            ok_cat += 1
        print(f"{p['id']:<7} {p['family']:<4} {p['verdict']:<12} {cat_ok:<6} "
              f"{pod['status']:<10} {str(pod['count']):>8}  {p['resource']}")

    print()
    from collections import Counter
    verdicts = Counter(r["probe"]["verdict"] for r in rows)
    print("verdicts:", dict(verdicts))
    print(f"catalogue identifiers OK: {ok_cat}/{len(rows)}")
    bad = [r for r in rows if r["problems"]]
    if bad:
        print("\ncatalogue problems:")
        for r in bad:
            print(f"  {r['probe']['id']}: {', '.join(r['problems'])}")

    out = ROOT / "docs" / "design" / "probe_holistic_results.json"
    out.write_text(json.dumps(
        [{"id": r["probe"]["id"], "family": r["probe"]["family"],
          "prompt": r["probe"]["prompt"], "resource": r["probe"]["resource"],
          "where": r["probe"]["where"], "measure": r["probe"]["measure"],
          "group_by": r["probe"]["group_by"], "needs": r["probe"]["needs"],
          "verdict": r["probe"]["verdict"], "catalogue_problems": r["problems"],
          "pod": r["pod"]} for r in rows], indent=1))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
