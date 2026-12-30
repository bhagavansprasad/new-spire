"""Skill: AP liability balances summarised by General Ledger liability account.

Covers "Summarize AP liability balances by General Ledger liability account."

Approach (the only one the REST surface supports end to end):

    invoices (accounted)  ->  invoiceLines (distribution combination + LineAmount)
    accountCombinationsLOV, AccountType='L'   -> which combinations are liability accounts

The invoice's accounting lines carry the GL account combination and the amount,
so the AP balance per liability account is the sum of `LineAmount` grouped by
`DistributionCombination`.  Liabilities are identified by AccountType 'L' in the
Chart-of-Accounts LOV (the LOV exposes its segments as `_Company`, `_LoB`,
`_Account`, `_Cost__Center`, `_Intercompany`, `_Product`).
"""
from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from .base import Skill, Step
from .util import dec, money

_SEGMENTS = ("_Company", "_LoB", "_Account", "_Cost__Center", "_Intercompany", "_Product")


def _combo_key(text: str) -> str:
    """Normalise a combination to digits-only so `.` vs `-` separators do not matter."""
    return "".join(ch for ch in str(text or "") if ch.isdigit())


class GlLiabilityBalancesParams(BaseModel):
    supplier: str | None = Field(
        default=None, description="Supplier name — limits the balance to that supplier.")
    limit: int = Field(default=20, description="How many liability accounts to show.")
    invoice_limit: int = Field(
        default=200, description="How many accounted invoices to sample for the summary.")


class GlLiabilityBalances(Skill):
    name = "gl_liability_balances"
    description = (
        "Summarize AP liability balances by General Ledger liability account (account "
        "combination), using the invoice accounting lines grouped by liability account "
        "combination."
    )
    result_key = "accounts"
    params_model = GlLiabilityBalancesParams

    INV_FIELDS = ["InvoiceId", "Supplier", "InvoiceAmount", "AccountingStatus"]
    LINE_FIELDS = ["LineNumber", "LineAmount", "DistributionCombination"]

    def plan(self, params: GlLiabilityBalancesParams) -> list[Step]:
        q = "AccountingStatus='Accounted'"
        if params.supplier:
            q = f"Supplier='{params.supplier.strip()}'"
        limit = max(1, params.invoice_limit)
        return [
            Step("invoices", "invoices", q=q, fields=list(self.INV_FIELDS), limit=limit),
            Step("invoice_lines", "invoices",
                 path="/invoices/{invoicesUniqID}/child/invoiceLines",
                 fanout_from="invoices", fanout_field="InvoiceId",
                 fanout_param="invoicesUniqID", fields=list(self.LINE_FIELDS),
                 max_parents=limit, tolerate_errors=True),
            Step("liability_combinations", "accountCombinationsLOV",
                 q="AccountType='L'", fetch_all=True,
                 note="Chart of Accounts combinations whose AccountType is L (liability)"),
        ]

    def compute(self, rows: dict[str, list[dict]],
                params: GlLiabilityBalancesParams) -> dict:
        invs = rows.get("invoices") or []
        lines = rows.get("invoice_lines") or []
        combos = rows.get("liability_combinations") or []

        liability: dict[str, dict] = {}
        for c in combos:
            raw = ".".join(str(c.get(s) or "") for s in _SEGMENTS)
            key = _combo_key(raw)
            if key:
                liability[key] = {
                    "account_combination": raw,
                    "financial_category": c.get("FinancialCategory") or "",
                }

        balances: dict[str, Decimal] = {}
        matched_lines = 0
        for ln in lines:
            combo = str(ln.get("DistributionCombination") or "")
            key = _combo_key(combo)
            if key in liability:
                balances[key] = balances.get(key, Decimal("0")) + dec(ln.get("LineAmount"))
                matched_lines += 1

        accounts = []
        total = Decimal("0")
        for key, amount in balances.items():
            total += amount
            accounts.append({
                "account_combination": liability[key]["account_combination"],
                "financial_category": liability[key]["financial_category"],
                "balance": money(amount),
            })
        accounts.sort(key=lambda a: abs(float(a["balance"].replace(",", ""))), reverse=True)

        return {
            "invoices_sampled": len(invs),
            "accounting_lines": len(lines),
            "liability_lines": matched_lines,
            "liability_accounts": len(accounts),
            "total_balance": money(total),
            "accounts": accounts[: max(1, params.limit)],
            "basis": ("sum of invoice accounting-line amounts (invoiceLines.LineAmount) grouped "
                      "by the line's GL account combination where the combination is a liability "
                      "account (AccountType 'L')"),
        }

    def answer_template(self, facts: dict) -> str:
        n = facts.get("invoices_sampled", 0)
        accts = facts.get("accounts") or []
        if not n:
            return "No accounted invoice was found for the liability summary."
        if not accts:
            return (f"Read {n:,} accounted invoice(s) and {facts.get('accounting_lines', 0):,} "
                    f"accounting line(s), but none fell on a liability account combination "
                    f"(AccountType 'L').")
        top = accts[0]
        base = (f"AP liability balances across {n:,} accounted invoice(s) "
                f"({facts['accounting_lines']:,} accounting lines): {facts['liability_accounts']} "
                f"liability account(s), total {facts['total_balance']}. Largest: "
                f"{top['account_combination']} — {top['balance']}.")
        if len(accts) > 1:
            base += " Next: " + "; ".join(
                f"{a['account_combination']} {a['balance']}" for a in accts[1:4]) + "."
        base += f" Basis: {facts['basis']}."
        return base
