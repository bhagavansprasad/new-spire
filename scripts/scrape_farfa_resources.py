#!/usr/bin/env python3
"""Merge one Financials module's REST endpoint groups into its dossier."""
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "docs" / "fusion_applications" / "dossiers" / "financials"
INDEX_URL = "https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html"
RELEASE = "26D"
BOOK = "REST API for Oracle Fusion Cloud Financials (farfa)"
DOC_ID = "G57900-01"

# Modules whose REST roots are NOT a single name prefix (Window 06, Payables).
# The 26D farfa index groups Payables under `invoices` / `invoiceHolds` /
# `interimDocumentsPayables` / `withholdingTax*` as well as the `payables*`
# prefix, so the root set is authored and checked against /describe
# (evidence/w06_describe_status.tsv: 29 of 30 roots HTTP 200).  `payables`
# itself is the ERP Document IO group (/api/erp/integrations/...), not an
# fscmRestApi resource.
MODULE_ROOT_SETS: dict[str, set[str]] = {
    "Payables": {
        "invoices", "invoiceHolds", "invoiceApprovalsAndNotificationsHistory",
        "interimDocumentsPayables", "withholdingTaxLines", "withholdingTaxGroupsLOV",
        "payeeBankAccountsLOV", "payablesAndProcurementOptions",
        "payablesCalendarTypes", "payablesCalendarTypesLOV", "payablesDistributionSets",
        "payablesDistributionSetsLOV", "payablesIncomeTaxRegions",
        "payablesIncomeTaxRegionsLOV", "payablesIncomeTaxTypes",
        "payablesIncomeTaxTypesLOV", "payablesInterfaceInvoices",
        "payablesInterfaceRejectionsLOV", "payablesInvoiceHolds",
        "payablesInvoiceHoldsLOV", "payablesInvoiceTolerances",
        "payablesInvoiceTolerancesLOV", "payablesInvoicesInSupplierPortal",
        "payablesOptions", "payablesPaymentTerms", "payablesPaymentTermsLOV",
        "payablesPayments", "payablesTaxReportingEntities",
        "payablesTaxReportingEntitiesLOV",
    },
    # Window 07 (2026-12-20), Payments (chapter 19).  The farfa book groups
    # the Payments resources under several names (paymentProcessRequests,
    # paymentsExternalPayees, payablesPayments and the payment LOVs), not one
    # prefix.  payablesPayments and payablesPaymentTerms are Payables-chapter
    # objects; payablesPaymentTerms stays in Payables; paymentTermsLOV is a
    # Receivables LOV; buyerInitiatedEarlyPaymentOffers joins AP_DISCOUNT_OFFERS
    # (Payables chapter) and the federal/lease roots belong to other modules.
    "Payments": {
        "payablesPayments", "paymentProcessRequests", "paymentsExternalPayees",
        "paymentCodesLOV", "disbursementPaymentMethodsLOV",
        "paymentProcessProfilesLOV", "payeeBankAccountsLOV",
    },
    # Window 07 (2026-12-20), Receivables (chapter 20).  The farfa book titles
    # the Receivables surface across Receivables/Receipt/Customer Account
    # groups; `paymentTermsLOV` is the Receivables payment-terms LOV (the
    # Payments note on payablesPaymentTerms records the same split), and
    # `nettingAgreements` belongs to the Netting module (its group title is
    # "Netting Agreements/Receivables Transaction Types"), so it is excluded.
    "Receivables": {
        "receivablesInvoices", "receivablesAdjustments",
        "receivablesCreditMemos", "receivablesCustomerAccountActivities",
        "receivablesCustomerAccountSiteActivities", "receivablesDisputes",
        "receivablesBusinessUnitsLOV", "standardReceipts", "receiptMethods",
        "receiptMethodAssignments", "transactionSourcesLOV",
        "transactionTypesLOV", "paymentTermsLOV", "memoLinesLOV",
        "customerAccountSitesLOV",
    },
    # Window 07 (2026-12-20), Revenue Management (chapter 21).  The 26D farfa
    # book does NOT group Revenue Management under a `revenue` prefix the way
    # the other Financials modules are grouped — the Revenue surface is three
    # fscmRestApi roots (`revenueContracts` with its `performanceObligations`
    # child, and the `revenueSchedulingRulesLOV` LOV) plus two Oracle
    # `/api/boss/.../erpCore/revenueManagement/v1` objects
    # (`revenueContractStandaloneSellingPrices`,
    # `revenueSourceDocumentAdditionalSublines`) that are NOT fscmRestApi
    # resources at all.  The boss objects have no fscmRestApi path, so they
    # cannot appear as a root here — they are recorded in the dossier as a
    # REST-surface finding instead.
    "RevenueManagement": {
        "revenueContracts", "revenueSchedulingRulesLOV",
    },
    # Window 08 (2026-12-20), Advanced Collections (chapter 2).  The farfa
    # book groups the collections surface under "Collection Promises",
    # "Collections Delinquencies", "Collections Strategies" (with its
    # strategyTemplateTasks / strategyExecutionTasks / strategyUserTasks
    # child collections) and the creditAndCollectionsDataPoints root.
    # `receivablesDisputes` belongs to the Receivables module (Window 07) and
    # is not part of this set.
    "Advanced Collections": {
        "collectionPromises", "collectionStrategies",
        "collectionsDelinquencies", "creditAndCollectionsDataPoints",
    },
    # Window 09 (2026-12-20), Bill Management (chapter 4).  The farfa book
    # publishes exactly ONE Bill Management root — `billManagementUsers`
    # ("used to enroll users for bill management": POST create, GET collection,
    # GET keyed).  The ARB_* chapter-4 tables have no REST resource.
    "Bill Management": {
        "billManagementUsers",
    },
    # Window 09 (2026-12-20), General Ledger (chapter 13).  The farfa book
    # publishes the GL surface under "Journal Batches" (with all its child
    # groups — Journal Headers, Journal Lines, Errors, Action Logs, DFFs),
    # "Ledger Balances", "Chart of Accounts Filters" and the List of Values
    # groups (account combinations, accounting periods + status, chart of
    # accounts, currency conversion types, data access set ledgers, journal
    # categories, journal sources, ledgers).  Subledger Accounting roots
    # (accountingSetupAccountRules / accountingSetupMappingSets /
    # subledgerApplicationsLOV) belong to the Subledger Accounting module.
    "General Ledger": {
        "journalBatches", "ledgerBalances", "chartOfAccountsFilters",
        "accountCombinationsLOV", "accountCombinationsShorthandAliasesLOV",
        "accountingPeriodStatusLOV", "accountingPeriodsLOV",
        "chartOfAccountsLOV", "currencyConversionTypesLOV",
        "dataAccessSetLedgersLOV", "journalCategoriesLOV",
        "journalSourcesLOV", "ledgersLOV",
    },
    # Window 09 (2026-12-21), Subledger Accounting (chapter 22).  The 26D farfa
    # book publishes the SLA surface under four titled groups — "Subledger
    # Accounting Account Rules" (root accountingSetupAccountRules + Account
    # Rule Details), "Subledger Accounting Mapping Sets" (root
    # accountingSetupMappingSets + Flavors / Mapping Set Values / Inputs),
    # "Attribute Derivation Mapping Sets" (root attributeDerivationMappingSets
    # + Input Sources / Target Attribute Value Sets / Mappings) and "Attribute
    # Derivation Rules" — plus the three SLA List of Values roots
    # (subledgerApplicationsLOV, accountingEventClassesLOV,
    # accountingEventTypesLOV).  `accountingHubApplications` belongs to the
    # Accounting Hub module and the jointVenture* / carriedInterestSLADistributions
    # roots belong to Joint Venture Management (their titles say "Joint
    # Venture ... Subledger ..."), so neither is part of this set.
    "Subledger Accounting": {
        "accountingSetupAccountRules", "accountingSetupMappingSets",
        "attributeDerivationMappingSets", "attributeDerivationRules",
        "subledgerApplicationsLOV", "accountingEventClassesLOV",
        "accountingEventTypesLOV",
    },
    # Window 09 (2026-12-21), Financials Common Module (chapter 8).  The 26D
    # farfa book publishes NO group titled "Financials Common Module" (0 of
    # 315 roots) — the FCM rows are the intercompany roots, the lease
    # accounting payment items and the attribute-derivation LOVs, all of which
    # read FUN_ / FLA_ chapter-8 tables.  Measured with
    # evidence/podcurl.py on each root 2026-12-21.
    "Financials Common Module": {
        "intercompanyAgreements", "intercompanyAgreementsLOV",
        "intercompanyOrganizationsLOV", "intercompanyCustomerSuppliersLOV",
        "intercompanyTransactionTypesLOV",
        "intercompanyTransferAuthorizationsLOV",
        "intercompanyTransactionSourceDocuments",
        "leaseAccountingPaymentItems",
        "attributeDerivationTargetAttributes",
        "attributeDerivationSourceAttributes",
        "attributeDerivationEntityObjects",
        "attributeDerivationMappingSets", "attributeDerivationRules",
        "attributeDerivationValueSetValues", "attributeDerivationConditions",
    },
    # Window 09 (2026-12-21), Legal Entity Configurator (chapter 15).  The 26D
    # farfa book publishes NO group titled "Legal Entity Configurator" (0 of
    # 315 roots) and no group mentions "Configurator" — the LEC rows are the
    # three legal-entity LOVs, which read the XLE_ chapter-15 tables.  The
    # other legal-entity roots in the index belong to other modules and are
    # excluded: nettingLegalEntitiesLOV (Netting) and
    # purchaseToPayLegalEntitiesLOV (Procurement).  Measured with
    # evidence/podcurl.py on each root 2026-12-21 (439 / 460 / 463 rows).
    "Legal Entity Configurator": {
        "legalEntitiesLOV", "legalJurisdictionsLOV",
        "legalReportingUnitsLOV",
    },
    # Window 10 (2026-12-21), Joint Venture Management (chapter 14).  The 26D
    # farfa book publishes 42 jointVenture* roots (the farfa group has no
    # title — the roots are named for the resource).  All 42 described 200 on
    # dev37; 16 answered a row page 200, 24 answered HTTP 403, and 2
    # (jointVentureCostCenters, jointVentureDFF) are 404 — measured
    # 2026-12-21 with evidence/w10_jvm_probe.py.
    "Joint Venture Management": {
        "jointVentures",
        "jointVentureAccountSets", "jointVentureAccountSetsLOV",
        "jointVentureAccountingHeaders",
        "jointVentureApprovalCounts",
        "jointVentureAssignmentRules",
        "jointVentureBasicGLDistributions",
        "jointVentureBasicGeneratedDistributions",
        "jointVentureBasicOverheadDistributions",
        "jointVentureBasicSLADistributions",
        "jointVentureContributionRequests",
        "jointVentureContributions",
        "jointVentureCostCenters",
        "jointVentureDFF",
        "jointVentureDistributions",
        "jointVentureGLDistributionTotals",
        "jointVentureGLDistributions",
        "jointVentureGLTransactionTotals",
        "jointVentureGLTransactions",
        "jointVentureGeneratedDistributions",
        "jointVentureGeneratedTransactions",
        "jointVentureInvoicingPartners", "jointVentureInvoicingPartnersLOV",
        "jointVentureMeasureTypes",
        "jointVentureOperationalMeasures",
        "jointVentureOperationalStates",
        "jointVentureOptions",
        "jointVentureOverheadDistributions",
        "jointVentureOverheadMethods",
        "jointVentureOverheadTransactions",
        "jointVenturePeriodicAdjustmentFactors",
        "jointVentureProjectSets",
        "jointVentureSLADateReferencesLOV",
        "jointVentureSLADistributionTotals",
        "jointVentureSLADistributions",
        "jointVentureSLASupportingReferencesLOV",
        "jointVentureSLATransactionTotals",
        "jointVentureSLATransactions",
        "jointVentureSourceTransactions",
        "jointVentureStakeholdersLOV",
        "jointVentureStatusCounts",
        "jointVentureTransactions",
    },
    # Window 10 (2026-12-21), Tax (chapter 23).  The 26D farfa index names 27
    # tax-named roots; 19 are Tax-owned (measured against the index
    # 2026-12-21) and 8 belong to Payables and are excluded: the income-tax
    # setup roots (payablesIncomeTaxRegions/LOV, payablesIncomeTaxTypes/LOV),
    # the tax-reporting-entity roots (payablesTaxReportingEntities/LOV) and
    # the withholding roots (withholdingTaxLines, withholdingTaxGroupsLOV).
    # Those 8 are already Payables-modelled; the Tax module does NOT duplicate
    # them or the supplier TaxRegistration / receivables tax-line entities.
    "Tax": {
        "taxRegimesLOV", "taxRatesLOV", "taxRegistrations",
        "taxClassifications", "taxAuthorityProfiles", "taxExemptions",
        "taxIntendedUses", "taxIntendedUsesLOV", "taxPartnerRegistrations",
        "taxPayerIdentifiers", "taxProductCategories",
        "taxTransactionBusinessCategories", "transactionTaxLines",
        "inputTaxClassificationsLOV", "outputTaxClassificationsLOV",
        "partyTaxProfiles", "thirdPartyTaxReportingCodeAssociations",
        "thirdPartySiteTaxReportingCodeAssociations",
        "validateTaxConfigurations",
    },
    # Window 10 continued (2026-12-21), Budgetary Control (chapter 5).  The
    # 26D farfa index publishes six budgetary-control roots — two Lists of
    # Values (controlBudgetsLOV, controlBudgetPeriodsLOV) and the four
    # budgetaryControl* validation-result roots.  The fed* budget roots
    # (fedBudgetExecutionControls, fedControlBudgetsLOV, fedLevelControlBudgets,
    # fedBudgetTransactionTypes, fedBudgetControlTreesLOV …) belong to
    # Oracle Fusion U.S. Federal Financials and are NOT part of this set.
    "Budgetary Control": {
        "controlBudgetsLOV", "controlBudgetPeriodsLOV",
        "budgetaryControlResults", "budgetaryControlResultsBudgetImpacts",
        "budgetaryControlResultsBudgetTransactions",
        "budgetaryControlBudgetTransactions",
    },
    # Window 11 (2026-12-21), the five Financials localization / shared-
    # extension chapters.  The 26D farfa index publishes NO roots for four of
    # them (0 of the 728 index resources; the /describe probes of three
    # candidate names each answer 404) and exactly ONE for Financials for
    # Regional Localizations — localizationDocumentSequenceDerivations
    # (/describe HTTP 200, 28 attributes, usage BusinessObject; the collection
    # answers HTTP 200 with totalResults 0 — VISIBLE-0).  An empty authored set
    # is a measured zero, not a missing entry.
    "Financials for Asia/Pacific": set(),
    "Financials for EMEA": set(),
    "Financials for Regional Localizations": {
        "localizationDocumentSequenceDerivations",
    },
    "Financials for the Americas": set(),
    "Oracle Middleware Extensions for Applications": set(),
}


def _root_matches(module: str, prefix: str, root: str) -> bool:
    roots = MODULE_ROOT_SETS.get(module)
    if roots is not None:
        return root in roots
    return root.casefold().startswith(prefix.casefold())


class _IndexParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.groups: list[dict] = []
        self.group: dict | None = None
        self.operation: dict | None = None
        self.details: dict | None = None
        self.capture: str | None = None
        self.buffer: list[str] = []
        self.div_depth = 0
        self.body_depth: int | None = None
        self.capture_depth: int | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()

        if tag == "div":
            self.div_depth += 1
            if "heading-title" in classes:
                self.capture = "heading"
                self.capture_depth = self.div_depth
                self.buffer = []
            elif "panel-body" in classes:
                self.body_depth = self.div_depth
            elif self.body_depth is not None and self.div_depth == self.body_depth + 1:
                if self.group is not None and not self.group["description"]:
                    self.capture = "description"
                    self.capture_depth = self.div_depth
                    self.buffer = []
            return

        if self.group is None:
            return
        if tag == "dt":
            self.operation = {"name": "", "method": "", "path": "", "doc_url": ""}
        elif tag == "a" and self.operation is not None:
            self.operation["doc_url"] = urljoin(INDEX_URL, attributes.get("href") or "")
            self.capture = "operation"
            self.buffer = []
        elif tag == "dd":
            self.details = {"method": "", "path": ""}
        elif tag == "span" and self.details is not None and any(
            value.startswith("l-") for value in classes
        ):
            self.capture = "method"
            self.buffer = []
        elif tag == "code" and self.details is not None:
            self.capture = "path"
            self.buffer = []

    def handle_data(self, data: str) -> None:
        if self.capture is not None:
            self.buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.capture == "heading" and tag == "div" and self.capture_depth == self.div_depth:
            title = " ".join(" ".join(self.buffer).split())
            self.group = {"title": title, "description": "", "operations": []}
            self.groups.append(self.group)
            self.capture = None
            self.capture_depth = None
            self.buffer = []
        elif self.capture == "description" and tag == "div" and self.capture_depth == self.div_depth:
            if self.group is not None:
                self.group["description"] = " ".join(" ".join(self.buffer).split())
            self.capture = None
            self.capture_depth = None
            self.buffer = []
        elif self.capture == "operation" and tag == "a" and self.operation is not None:
            self.operation["name"] = " ".join(" ".join(self.buffer).split())
            self.capture = None
            self.buffer = []
        elif self.capture == "method" and tag == "span" and self.details is not None:
            self.details["method"] = " ".join(self.buffer).strip().upper()
            self.capture = None
            self.buffer = []
        elif self.capture == "path" and tag == "code" and self.details is not None:
            self.details["path"] = " ".join(" ".join(self.buffer).split())
            self.capture = None
            self.buffer = []

        if tag == "dd" and self.group is not None and self.operation is not None and self.details is not None:
            self.group["operations"].append({**self.operation, **self.details})
            self.operation = None
            self.details = None

        if tag == "div" and self.div_depth:
            if self.body_depth == self.div_depth:
                self.body_depth = None
            self.div_depth -= 1


def _root_resource(path: str) -> str | None:
    match = re.search(r"/resources/[^/]+/([^/?]+)", path)
    return match.group(1) if match else None


def _resource_name(group: dict, root: str) -> str:
    paths = [op["path"] for op in group["operations"] if op["path"]]
    collection_paths = [
        path for path in paths
        if "{" not in path and "/action/" not in path and "/enclosure/" not in path
    ]
    path = min(collection_paths or paths, key=len) if paths else ""
    parts = [part for part in path.split("/") if part]
    children = [index for index, part in enumerate(parts[:-1]) if part.casefold() == "child"]
    if children:
        return parts[children[-1] + 1]
    return root


def _module_entries(groups: list[dict], module: str, prefix: str) -> tuple[list[dict], set[str]]:
    selected: list[dict] = []
    roots: set[str] = set()
    for group in groups:
        operations = group["operations"]
        roots_for_group = {
            root for operation in operations
            if (root := _root_resource(operation["path"])) is not None
            and _root_matches(module, prefix, root)
        }
        for root in sorted(roots_for_group):
            roots.add(root)
            module_operations = [
                {key: value for key, value in operation.items() if key != "root_resource"}
                for operation in operations
                if _root_resource(operation["path"]) == root
            ]
            if not module_operations:
                continue
            selected.append({
                "title": group["title"],
                "resource": _resource_name({"operations": module_operations}, root),
                "description": group["description"],
                "operations": module_operations,
                "sub_categories": [],
                "attributes": [],
                "module": module,
            })
    return selected, roots


def merge_resources(path: Path, module: str, prefix: str, html: str) -> tuple[int, int, int, list[str]]:
    parser = _IndexParser()
    parser.feed(html)
    entries, roots = _module_entries(parser.groups, module, prefix)
    # Window 11 (2026-12-21): an authored empty root set (or a module whose
    # authored set has no matching entry) is a MEASURED ZERO — the five
    # localization chapters publish 0 (or 1) farfa roots.  Only an un-authored
    # module whose prefix matched nothing is an error.
    if not entries and module not in MODULE_ROOT_SETS:
        raise ValueError(f"No REST endpoint groups matched root prefix {prefix!r}")

    data = json.loads(path.read_text(encoding="utf-8"))
    resources = data.setdefault("resources", [])
    resources[:] = [
        row for row in resources
        if not (row.get("module", "Assets") == module)
    ] + entries
    meta = data.setdefault("meta", {})
    meta.update({
        "application": "Financials",
        "release": RELEASE,
        "book": BOOK,
        "doc_id": DOC_ID,
        "index_url": INDEX_URL,
        "fetched": date.today().isoformat(),
        "total_resources_in_index": 728,
    })
    modules = meta.setdefault("modules", [])
    if module not in modules:
        modules.append(module)
    counts = meta.setdefault("counts_by_module", {})
    counts[module] = len(entries)
    meta[f"root_resource_count_for_{module.casefold()}"] = len(roots)
    meta["resource_count_for_expenses"] = len(entries) if module == "Expenses" else meta.get("resource_count_for_expenses")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    word = module.casefold()
    title_matches = sum(word in row["title"].casefold() for row in entries)
    exceptions = sorted(row["title"] for row in entries if word not in row["title"].casefold())
    return len(entries), len(roots), title_matches, exceptions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", required=True)
    parser.add_argument("--root-prefix", default=None)
    parser.add_argument("--dossier", type=Path, default=DOSSIER / "rest_resources.json")
    args = parser.parse_args()
    default_prefix = "expense" if args.module == "Expenses" else args.module.casefold()
    prefix = args.root_prefix or default_prefix
    request = urllib.request.Request(INDEX_URL, headers={"User-Agent": "spire-farfa-scraper/1.0"})
    with urllib.request.urlopen(request) as response:
        html = response.read().decode("utf-8", "replace")
    count, root_count, title_count, exceptions = merge_resources(args.dossier, args.module, prefix, html)
    print(f"module={args.module} endpoint_groups={count} root_resources={root_count}")
    print(f"groups_with_module_in_title={title_count} title_exceptions={exceptions}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())