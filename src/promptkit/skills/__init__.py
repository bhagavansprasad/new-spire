"""Skill registry — the pluggable business computations.

Add a capability: create a module here, subclass `Skill`, add it to `all_skills()`.
The runtime (catalogue, MCP tools, REST paging, LLM prompts) stays unchanged.
"""
from __future__ import annotations

from .base import Skill, SkillError, Step
from .compare_ordered_invoiced import CompareOrderedInvoiced
from .resource_lookup import ResourceLookup
from .po_invoice_differences import PoInvoiceDifferences
from .invoice_po_receipts import InvoicePoReceipts
from .invoice_accounting_details import InvoiceAccountingDetails
from .payment_details import PaymentDetails
from .unreconciled_payments import UnreconciledPayments
from .invoice_gl_comparison import InvoiceGlComparison
from .gl_liability_balances import GlLiabilityBalances
from .payment_bank_match import PaymentBankMatch
from .inactive_site_invoices import InactiveSiteInvoices


def all_skills() -> list[Skill]:
    return [
        CompareOrderedInvoiced(),
        ResourceLookup(),
        PoInvoiceDifferences(),
        InvoicePoReceipts(),
        InvoiceAccountingDetails(),
        PaymentDetails(),
        UnreconciledPayments(),
        InvoiceGlComparison(),
        GlLiabilityBalances(),
        PaymentBankMatch(),
        InactiveSiteInvoices(),
    ]


def get_skill(name: str) -> Skill | None:
    for s in all_skills():
        if s.name == name:
            return s
    return None


def skills_prompt_block() -> str:
    """The skill catalogue text for the interpreter prompt."""
    blocks = []
    for s in all_skills():
        schema = s.params_schema()
        props = schema.get("properties", {})
        lines = [f"- {s.name}: {s.description}"]
        for pname, pdef in props.items():
            desc = pdef.get("description", "")
            lines.append(f"    param {pname} ({pdef.get('type', '')}): {desc}")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)
