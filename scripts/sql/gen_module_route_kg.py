#!/usr/bin/env python3
"""Generate the KG *route map* + *demand families* seed for one Fusion module.

Phase 2 of `docs/fusion_applications/plans/PHASED_PLAN_ASSETS_REFUSALS.md`.

For every object of the module dictionary (kg_module_object) the route map
answers: which allowed interface reaches it — REST resource, SOAP operation,
erpintegrations handle — or NONE with a measured reason.

Row shape (kg_module_route):
  (object_name, scope) — scope '*' is the default for the object's columns;
  a column name overrides it for that column.
  route  REST | SOAP | HANDLE | NONE
  reach  LIST (listable / population) | KEYED (single row by key) | NULL

For every Oracle report layout of the module (reports.json, subtype
'Report Layout') one kg_demand_family row records the gate verdict: COVERED by
a route, or GAP with the measured reason.

Sources (tracked files only — no DB, no network):
  * docs/fusion_applications/dossiers/<app>/tables.json / views.json
  * docs/fusion_applications/dossiers/<app>/pod_handles.json   (handle replies)
  * docs/fusion_applications/dossiers/<app>/soap_operations.json (oeswf + pod)
  * docs/fusion_applications/dossiers/<app>/reports.json       (report layouts)

Output: scripts/sql/modules/<app>/<module>_routes.sql (loaded by rebuild_kg.sh
after the dictionary seed; the file sorts after <module>.sql).

Authored decisions (the only judgement in this file — every one cites the
measurement behind it):
  * which REST attributes map to which dictionary column (name-normalised and
    value-compared: `fixedAssetBooksLOV.BookTypeCode` = FA_BOOK_CONTROLS.
    BOOK_TYPE_CODE; `fixedAssetBooksLOV.Name` is NOT BOOK_TYPE_NAME — it is
    GL_LEDGERS.NAME, measured AU CORP -> 'Australia Primary Ledger');
  * which objects each erpintegrations handle partly serves. The handle is a
    use-case API, not a table contract: only the reply fields whose NAME
    matches a column of a chosen target object become KEYED column rows, and
    the mapping basis is written into the reason.

Usage:
  python scripts/sql/gen_module_route_kg.py --application Financials --module Assets
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------- REST routes
# /describe attribute -> (object, column). Every pair was checked against the
# oedmf column list and the probe values (evidence/w03_describe_*.json,
# evidence/w03_metrics_fixedAssetBooksLOV.json, runsql compare 2026-12-18).
REST_RESOURCES: dict[str, dict] = {
    "fixedAssetBooksLOV": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/fixedAssetBooksLOV",
        "rows": 52,
        "evidence": "w03_describe_fixedAssetBooksLOV.json",
        "attributes": {
            "BookTypeCode": ("FA_BOOK_CONTROLS", "BOOK_TYPE_CODE"),
            "BookClass": ("FA_BOOK_CONTROLS", "BOOK_CLASS"),
            "DeprnCalendar": ("FA_BOOK_CONTROLS", "DEPRN_CALENDAR"),
            "GlPostingAllowedFlag": ("FA_BOOK_CONTROLS", "GL_POSTING_ALLOWED_FLAG"),
            "AllowPhysicalInventoryFlag": ("FA_BOOK_CONTROLS", "ALLOW_PHYSICAL_INVENTORY_FLAG"),
            "DateIneffective": ("FA_BOOK_CONTROLS", "DATE_INEFFECTIVE"),
        },
        # Attributes that are NOT a column of the object — recorded, not mapped.
        "joined": {
            "Name": "GL_LEDGERS.NAME via FA_BOOK_CONTROLS.SET_OF_BOOKS_ID = GL_LEDGERS.LEDGER_ID",
            "CurrencyCode": "GL_LEDGERS.CURRENCY_CODE via SET_OF_BOOKS_ID",
        },
    },
    "fixedAssetCategoriesLOV": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/fixedAssetCategoriesLOV",
        "rows": 79,
        "evidence": "w03_describe_fixedAssetCategoriesLOV.json",
        "attributes": {
            "StartDateActive": ("FA_CATEGORIES_B", "START_DATE_ACTIVE"),
            "EndDateActive": ("FA_CATEGORIES_B", "END_DATE_ACTIVE"),
            "EnabledFlag": ("FA_CATEGORIES_B", "ENABLED_FLAG"),
            "_CATEGORY_ID": ("FA_CATEGORIES_B", "CATEGORY_ID"),
            "_STRUCTURE_INSTANCE_NUMBER": ("FA_CATEGORIES_B", "STRUCTURE_INSTANCE_NUMBER"),
        },
        "joined": {},
        "note": "Category Flexfield (FND_ACFF KFF_FA_CAT_23_CAT_23_FA_5FCATEGORIES_5FB); "
                "_CATEGORY_ID / _STRUCTURE_INSTANCE_NUMBER are the KFF key attributes",
    },
}

# -------------------------------------------------------------- handle routes
# handle -> the objects it partly serves. Only the reply fields whose name
# matches a column of a target object become KEYED column rows.
HANDLE_TARGETS: dict[str, list[str]] = {
    "getAssetInformation": ["FA_ADDITIONS_B", "FA_BOOKS", "FA_BOOKS_SUMMARY", "FA_DEPRN_SUMMARY"],
    "getAssetTransactionHistory": ["FA_TRANSACTION_HEADERS"],
    "getAssetRetirementHistory": ["FA_RETIREMENTS"],
    "getAssetBookInformation": ["FA_DEPRN_PERIODS"],
    "getMassAddition": ["FA_MASS_ADDITIONS"],
}

HANDLE_ENDPOINT = "/fscmRestApi/resources/11.13.18.05/erpintegrations"

# ------------------------------------------------------------ demand families
# Measured populations behind specific families (root-cause doc §1.4,
# runsql 2026-12-17). Keyed by report-layout name fragment.
FAMILY_NOTES: list[tuple[str, str]] = [
    ("Additions", "data exists in FA_BOOKS.DATE_PLACED_IN_SERVICE: 370 rows in 2026"),
    ("CIP", "data exists in FA_ADDITIONS_B.ASSET_TYPE='CIP' x FA_BOOKS: 7 rows in 2026"),
    ("Form 4562", "data exists in FA_DEPRN_SUMMARY (PERIOD_COUNTER, DEPRN_AMOUNT, YTD_DEPRN, DEPRN_RESERVE): 41,220 rows for US CORP"),
    ("Journal Entry Reserve Ledger", "data exists in FA_DEPRN_SUMMARY: 41,220 rows for US CORP"),
    ("Reserve", "data exists in FA_DEPRN_SUMMARY: 41,220 rows for US CORP"),
    ("Asset Transaction History", "data exists in FA_TRANSACTION_HEADERS: 368 rows entered in 2013"),
    ("Asset Transfers", "data exists in FA_TRANSACTION_HEADERS: 368 rows entered in 2013"),
    ("Cost Adjustment", "data exists in FA_ADJUSTMENTS (ADJUSTMENT_AMOUNT, ADJUSTMENT_TYPE, BOOK_TYPE_CODE): 2,686 rows in 2014"),
    ("Retirement", "data exists in FA_RETIREMENTS (GAIN_LOSS_AMOUNT, PROCEEDS_OF_SALE, GAIN_LOSS_TYPE_CODE): 30+ rows DATE_RETIRED in 2012"),
]

GAP_REASON_BASE = (
    "GAP - population-level report; the measured Assets surface has no listable "
    "route: REST is LOV-only (fixedAssetBooksLOV 52 rows, fixedAssetCategoriesLOV "
    "79 rows), the 5 erpintegrations handles read one row by key, and the SOAP "
    "service AddAssetService is write-only (addAsset)."
)

NO_ROUTE_REASON = (
    "no REST resource, no erpintegrations read handle and no SOAP read operation "
    "reaches this object (Assets surface measured 2026-12-18: 2 REST LOVs, 5 keyed "
    "handles, SOAP AddAssetService write-only)"
)

ROUTE_COLS = ("object_name", "scope", "route", "reach", "endpoint", "operation",
              "verified", "reason", "evidence")
FAMILY_COLS = ("family", "application", "module", "report_subtype", "description",
               "source_row", "verdict", "covered_by", "reason")


# ============================================================ Cash Management
# Window 04 (2026-12-18): the Cash Management module is NOT LOV-only — seven
# listable REST resources plus seven child resources are published and live.
# Attribute -> column matches are name-normalised (CamelCase -> UPPER_SNAKE)
# against the dictionary; the describe evidence is evidence/w04_describe_*.json.
# Each entry: resource -> endpoint (relative), rows (measured totalResults),
# evidence file, the dictionary target object and its matched columns.
CM_REST: dict[str, dict] = {
    "cashBankAccounts": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccounts",
        "rows": 139, "evidence": "w04_describe_cashBankAccounts.json",
        "object": "CE_BANK_ACCOUNTS", "kind": "LIST",
        "cols": ["ACCOUNT_HOLDER_NAME", "ACCOUNT_HOLDER_NAME_ALT", "ACCOUNT_SUFFIX",
                 "AGENCY_LOCATION_CODE", "AP_USE_ALLOWED_FLAG", "AR_USE_ALLOWED_FLAG",
                 "BANK_ACCOUNT_ID", "BANK_ACCOUNT_NAME", "BANK_ACCOUNT_NAME_ALT",
                 "BANK_EXCHANGE_RATE_TYPE", "CASH_CCID_FIXED_SEGMENTS", "CHECK_DIGITS",
                 "CREATED_BY", "CREATION_DATE", "CURRENCY_CODE", "DATA_SECURITY_FLAG",
                 "DESCRIPTION", "END_DATE", "GL_RECON_START_DATE", "LAST_UPDATED_BY",
                 "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN", "MULTI_CASH_RECON_ENABLED_FLAG",
                 "MULTI_CURRENCY_ALLOWED_FLAG", "PAY_USE_ALLOWED_FLAG", "POOLED_FLAG",
                 "RECON_START_DATE", "SECONDARY_ACCOUNT_REFERENCE", "TARGET_BALANCE",
                 "ZERO_AMOUNT_ALLOWED"],
    },
    "cashBanks": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBanks",
        "rows": 99, "evidence": "w04_describe_cashBanks.json",
        "object": "CE_BANKS_V", "kind": "LIST",
        "cols": ["BANK_NAME", "BANK_NAME_ALT", "BANK_NUMBER", "BANK_PARTY_ID",
                 "BANK_PARTY_NUMBER", "COUNTRY_NAME", "CREATED_BY", "CREATION_DATE",
                 "DESCRIPTION", "LAST_UPDATED_BY", "LAST_UPDATE_DATE",
                 "LAST_UPDATE_LOGIN", "TAX_REGISTRATION_NUMBER"],
    },
    "cashBankBranches": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankBranches",
        "rows": 143, "evidence": "w04_describe_cashBankBranches.json",
        "object": "CE_BANK_BRANCHES_V", "kind": "LIST",
        "cols": ["BANK_BRANCH_NAME", "BANK_BRANCH_NAME_ALT", "BANK_BRANCH_TYPE",
                 "BANK_NAME", "BANK_NAME_ALT", "BANK_NUMBER", "BANK_PARTY_NUMBER",
                 "BRANCH_NUMBER", "BRANCH_PARTY_ID", "BRANCH_PARTY_NUMBER",
                 "COUNTRY_NAME", "CREATED_BY", "CREATION_DATE", "DESCRIPTION",
                 "LAST_UPDATED_BY", "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN"],
    },
    "cashBankAccountTransfers": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccountTransfers",
        "rows": 13, "evidence": "w04_describe_cashBankAccountTransfers.json",
        "object": "CE_BAT_TRANSFERS", "kind": "LIST",
        "cols": ["CREATED_BY", "CREATION_DATE", "FROM_AMOUNT", "FROM_CURRENCY_CODE",
                 "FROM_EXTERNAL_TRX_ID", "IS_SETTLED_WITH_IBY_FLAG", "LAST_UPDATED_BY",
                 "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN", "MEMO", "PAYMENT_AMOUNT",
                 "PAYMENT_CURRENCY_CODE", "PAYMENT_REQUEST_ID", "TO_EXTERNAL_TRX_ID",
                 "TRANSACTION_DATE"],
    },
    "cashExternalTransactions": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashExternalTransactions",
        "rows": 591, "evidence": "w04_describe_cashExternalTransactions.json",
        "object": "CE_EXTERNAL_TRANSACTIONS", "kind": "LIST",
        "cols": ["ACCOUNTING_FLAG", "AMOUNT", "BANK_CONVERSION_RATE",
                 "BANK_CONVERSION_RATE_TYPE", "CLEARED_DATE", "CREATED_BY",
                 "CREATION_DATE", "CURRENCY_CODE", "DESCRIPTION",
                 "EXTERNAL_TRANSACTION_ID", "LAST_UPDATED_BY", "LAST_UPDATE_DATE",
                 "LAST_UPDATE_LOGIN", "REFERENCE_TEXT", "SOURCE", "STATUS",
                 "TRANSACTION_DATE", "TRANSACTION_ID", "TRANSACTION_TYPE",
                 "TRANSFER_ID", "VALUE_DATE"],
        "note": "SOAP ExternalTransactionServiceService (active on the pod) also "
                "exposes findExternalTransactions / getExternalTransaction / "
                "findExternalTransactionFindByTransactionId (read) plus create/update",
    },
    "bankAccountUserRules": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/bankAccountUserRules",
        "rows": 1687, "evidence": "w04_describe_bankAccountUserRules.json",
        "object": "CE_CTRY_SPECIFIC_UI_RULES", "kind": "LIST",
        "cols": ["COUNTRY_CODE", "CREATED_BY", "CREATION_DATE", "DISPLAY_FLAG",
                 "LABEL_CODE", "LAST_UPDATED_BY", "LAST_UPDATE_DATE",
                 "LAST_UPDATE_LOGIN", "OBJECT_VERSION_NUMBER", "PAGE_NAME",
                 "REQUIRED_FLAG", "SEEDED_FLAG", "SEED_DATA_SOURCE"],
        "note": "returns 0 rows unfiltered (totalResults 1,687); q=CountryCode='US' "
                "is required to page a real subset (measured 2026-12-14)",
    },
    "cashPools": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashPools",
        "rows": 2, "evidence": "w04_describe_cashPools.json",
        "object": "CE_CASH_POOLS", "kind": "LIST",
        "cols": ["CASH_POOL_ID", "CASH_POOL_NAME", "CREATED_BY", "CREATION_DATE",
                 "CURRENCY_CODE", "ENABLED_FLAG", "LAST_UPDATED_BY",
                 "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN"],
    },
    "cashPoolMembers": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashPools/{id}/child/cashPoolMembers",
        "rows": None, "evidence": "w04_describe_cashPoolMembers.json",
        "object": "CE_CASH_POOL_MEMBERS", "kind": "CHILD",
        "cols": ["CASH_POOL_MEMBER_ID", "CREATED_BY", "CREATION_DATE",
                 "LAST_UPDATED_BY", "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN"],
    },
    "bankAccountGrants": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountGrants",
        "rows": None, "evidence": "w04_describe_bankAccountGrants.json",
        "object": "CE_BANK_ACCOUNT_GRANTS", "kind": "CHILD",
        "cols": ["CREATED_BY", "CREATION_DATE", "END_DATE", "GRANT_ID",
                 "LAST_UPDATED_BY", "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN",
                 "START_DATE", "USER_ROLE_NAME"],
    },
    "bankAccountPaymentDocuments": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountPaymentDocuments",
        "rows": None, "evidence": "w04_describe_bankAccountPaymentDocuments.json",
        "object": "CE_PAYMENT_DOCUMENTS", "kind": "CHILD",
        "cols": ["ATTACHED_REMITTANCE_STUB_FLAG", "CREATED_BY", "CREATION_DATE",
                 "INACTIVE_DATE", "LAST_AVAILABLE_DOCUMENT_NUMBER",
                 "LAST_ISSUED_DOCUMENT_NUMBER", "LAST_UPDATED_BY",
                 "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN",
                 "MANUAL_PAYMENTS_ONLY_FLAG", "NUMBER_OF_SETUP_DOCUMENTS",
                 "PAPER_STOCK_TYPE", "PAYMENT_DOCUMENT_ID", "PAYMENT_DOCUMENT_NAME"],
    },
    "bankAccountTransactionCreationRules": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{id}/child/bankAccountTransactionCreationRules",
        "rows": None, "evidence": "w04_describe_bankAccountTransactionCreationRules.json",
        "object": "CE_ACCT_TRX_CREAT_RULES", "kind": "CHILD",
        "cols": ["CREATED_BY", "CREATION_DATE", "LAST_UPDATED_BY",
                 "LAST_UPDATE_DATE", "LAST_UPDATE_LOGIN", "SEQUENCE_NUMBER"],
    },
}

# LOV resources (read-only lookups): only columns not already claimed by a
# business resource are added as column-level rows.
CM_LOVS: dict[str, dict] = {
    "cashBankAccountsLOV": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankAccountsLOV",
        "evidence": "w04_describe_cashBankAccountsLOV.json",
        "object": "CE_BANK_ACCOUNTS",
        "cols": ["BANK_ACCOUNT_ID", "BANK_ACCOUNT_NAME"],
    },
    "cashBankBranchesLOV": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBankBranchesLOV",
        "evidence": "w04_describe_cashBankBranchesLOV.json",
        "object": "CE_BANK_BRANCHES_V",
        "cols": ["BANK_BRANCH_NAME", "BANK_NAME", "BANK_NUMBER", "BRANCH_NUMBER",
                 "BRANCH_PARTY_ID"],
    },
    "cashBanksLOV": {
        "endpoint": "/fscmRestApi/resources/11.13.18.05/cashBanksLOV",
        "evidence": "w04_describe_cashBanksLOV.json",
        "object": "CE_BANKS_V",
        "cols": ["BANK_NAME", "BANK_NUMBER", "BANK_PARTY_ID"],
    },
}

# Child resources whose attributes do not name-match a dictionary column
# (recorded so the verdict is not silent).
CM_UNMAPPED_CHILDREN = {
    "bankAccountUses": "child of cashBankAccounts: 14 attributes (BankAccountUseId, "
                       "CashAccountCombination, BusinessUnitName, ...) none name-match a "
                       "column of any Cash Management dictionary object (CE_BANK_ACCT_USES_ALL "
                       "carries BANK_ACCT_USE_ID / ORG_ID, not these names)",
    "cashBankAccountDFF": "child of cashBankAccounts: 3 flexfield attributes (BankAccountId, "
                          "__FLEX_Context, __FLEX_Context_DisplayValue) — no dictionary column match",
    "cashBankAccountGlobalDFF": "child of cashBankAccounts: 3 flexfield attributes — no "
                                "dictionary column match",
}

CM_NO_ROUTE_REASON = (
    "no REST resource, no SOAP read operation and no erpintegrations handle reaches "
    "this object (Cash Management surface measured 2026-12-18: 7 listable REST "
    "resources + 7 child resources + 4 LOVs; SOAP CashPositionService and "
    "ExternalTransactionServiceService active — the External Cash Transaction "
    "service reads CE_EXTERNAL_TRANSACTIONS)"
)

CM_SOAP_SURFACE = (
    "SOAP on this pod: CashPositionService "
    "({http://xmlns.oracle.com/apps/financials/cashManagement/cashPosition/inquiry/"
    "cashPositionService/}CashPositionService, Active) and "
    "ExternalTransactionServiceService ({.../cashManagement/cashTransactions/service/}"
    "ExternalTransactionServiceService, Active; operations findExternalTransactions, "
    "getExternalTransaction, create/update)"
)

CM_FAMILIES: dict[str, dict] = {
    "Bank Statement ISO Processing Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "template used by the Bank Statement Processing program to process ISO 20022 "
                  "bank statements — it cannot be submitted as a standalone report; no bank "
                  "statement REST resource exists on this pod (/cashBankStatements, "
                  "/cashStatementHeaders, /bankStatements, /cashBankStatementHeaders = HTTP 404, "
                  "measured 2026-12-12 and re-probed 2026-12-18)",
    },
    "Bank Statement Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "displays bank statement balance and transaction information; the statement "
                  "tables CE_STATEMENT_HEADERS / CE_STATEMENT_LINES are in the dictionary but no "
                  "REST resource lists them (/cashBankStatements, /cashStatementHeaders, "
                  "/bankStatements, /cashBankStatementHeaders = HTTP 404, 2026-12-18). "
                  "cashExternalTransactions are TRANSACTIONS, not statements",
    },
    "Cash in Transit Report": {
        "verdict": "COVERED", "covered_by": "CE_EXTERNAL_TRANSACTIONS",
        "reason": "cashExternalTransactions (REST /cashExternalTransactions, CE_EXTERNAL_TRANSACTIONS, "
                  "591 rows) carries BankAccountName, Status (REC/VOID/UNR), ClearedDate and "
                  "Amount — the uncleared transactions per bank account this layout lists",
    },
    "Cash to General Ledger Reconciliation Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "compares bank statement transactions with general ledger accounting entries; "
                  "no bank statement resource exists on this pod (HTTP 404) and GL accounting "
                  "entries are not exposed by the Cash Management module",
    },
}


# ============================================================ Expenses
# Window 05 (2026-12-19): Expenses has 30 business REST roots (all /describe
# 200, evidence/w05_describe_*.json). 18 collections list visible rows; 8 are
# VISIBLE-0 to this connection (data security - SQL carriers populated); 3
# return 400 on the collection GET (finder-only request APIs); 1 returns 403.
# Attribute -> column matches are name-normalised (CamelCase -> UPPER_SNAKE)
# against the tracked rest_resources.json describe attributes, the same rule
# the Cash Management branch uses. Rows/status are the measured 2026-12-19
# probes in evidence/w05_metrics.json.
EXP_REST_TARGETS: dict[str, dict] = {
    "expenseAccommodationsPolicies": {"object": "EXM_ACCOM_POLICIES", "rows": 2,
                                      "reach": "LIST", "status": 200},
    "expenseAirfarePolicies": {"object": "EXM_AIRFARE_POLICIES", "rows": 1,
                               "reach": "LIST", "status": 200},
    "expenseCashAdvances": {"object": "EXM_CASH_ADVANCES", "rows": 0,
                            "reach": "LIST", "status": 200,
                            "note": "VISIBLE-0 to this connection; SQL EXM_CASH_ADVANCES = 2 rows"},
    "expenseCreditCardTransactions": {"object": "EXM_CREDIT_CARD_TRXNS", "rows": 192,
                                      "reach": "LIST", "status": 200},
    "expenseDelegations": {"object": "EXM_DELEGATIONS", "rows": 0,
                           "reach": "LIST", "status": 200,
                           "note": "VISIBLE-0 to this connection; SQL EXM_DELEGATIONS = 4 rows"},
    "expenseDistributions": {"object": "EXM_EXPENSE_DISTS", "rows": 109583,
                             "reach": "LIST", "status": 200},
    "expenseEntertainmentPolicies": {"object": "EXM_ENTERTAINMENT_POLICIES", "rows": 12,
                                     "reach": "LIST", "status": 200},
    "expenseLocations": {"object": "EXM_LOCATIONS", "rows": 673230,
                         "reach": "LIST", "status": 200},
    "expenseMealsPolicies": {"object": "EXM_MEALS_POLICIES", "rows": 10,
                             "reach": "LIST", "status": 200},
    "expenseMileagePolicies": {"object": "EXM_MILEAGE_POLICIES", "rows": 7,
                               "reach": "LIST", "status": 200},
    "expenseMiscPolicies": {"object": "EXM_MISC_POLICIES", "rows": 4,
                            "reach": "LIST", "status": 200},
    "expenseOrganizationSettings": {"object": "EXM_ORG_SETTINGS", "rows": 59,
                                    "reach": "LIST", "status": 200},
    "expensePerDiemPolicies": {"object": "EXM_PERDIEM_POLICIES", "rows": 7,
                               "reach": "LIST", "status": 200},
    "expensePreferences": {"object": "EXM_PREFERENCES", "rows": 0,
                           "reach": "LIST", "status": 200,
                           "note": "VISIBLE-0 to this connection; SQL EXM_PREFERENCES = 197 rows"},
    "expenseReports": {"object": "EXM_EXPENSE_REPORTS", "rows": 0,
                       "reach": "LIST", "status": 200,
                       "note": "VISIBLE-0 to this connection; SQL EXM_EXPENSE_REPORTS = 11,735 rows"},
    "expenseSetupOptions": {"object": "EXM_SETUP_OPTIONS", "rows": 40,
                            "reach": "LIST", "status": 200},
    "expenseSpendAuthorizations": {"object": "EXM_SPEND_AUTHORIZATIONS", "rows": 0,
                                   "reach": "LIST", "status": 200,
                                   "note": "VISIBLE-0 to this connection; SQL EXM_SPEND_AUTHORIZATIONS = 4 rows"},
    "expenseTemplates": {"object": "EXM_EXPENSE_TEMPLATES", "rows": 27,
                         "reach": "LIST", "status": 200},
    "expenseTypes": {"object": "EXM_EXPENSE_TYPES", "rows": 395,
                     "reach": "LIST", "status": 200,
                     "note": "395 rows with 361 distinct ExpenseTypeId (34 identical duplicates); SQL EXM_EXPENSE_TYPES = 361"},
    "expenseTravelItineraries": {"object": "EXM_TRAVEL_ITINERARIES", "rows": None,
                                 "reach": "KEYED", "status": 403,
                                 "note": "describe 200; collection GET 403 for this connection; PrimaryKey finder requires TravelItineraryId; SQL EXM_TRAVEL_ITINERARIES = 977 rows"},
    "expenses": {"object": "EXM_EXPENSES", "rows": 0, "reach": "LIST", "status": 200,
                 "note": "VISIBLE-0 to this connection; SQL EXM_EXPENSES = 103,959 rows"},
}

# Expenses REST resources with no dictionary object match (recorded, not silent).
EXP_UNMAPPED: dict[str, str] = {
    "expenseAuditPredictions": "collection GET 400 (describe 200): request object with only "
                               "caller + expenseReportId; no dictionary object match",
    "expenseDffContexts": "FND descriptive-flexfield context catalog (common features), not an "
                          "EXM table; VISIBLE-0 to this connection",
    "expenseDffSegments": "FND descriptive-flexfield segment catalog (common features), not an "
                          "EXM table; returns 3 rows",
    "expensePerDiemCalculations": "collection GET 400 (describe 200): calculation request with "
                                  "19 finder parameters (Username, BusinessUnit, ...); no direct "
                                  "dictionary object match",
    "expensePersons": "computed person context (PersonId + HCM person fields); no EXM table "
                      "holds these attributes",
    "expensePreferredTypes": "computed preference result (ResultType, MerchantName, MatchScore); "
                             "VISIBLE-0 to this connection; no dictionary object match",
    "expenseProfileAttributes": "computed person profile (PersonId + HCM setup fields, no "
                                "PrimaryKey finder); no dictionary object match",
    "expenseScanImages": "collection GET 400 (describe 200): document upload API "
                         "(DocumentId, ScannedOutput, Image); no dictionary object match",
}

EXP_NO_ROUTE_REASON = (
    "no listable Expenses REST resource maps this object (Expenses surface measured "
    "2026-12-19: 30 business REST roots, 21 name-match an EXM dictionary object, "
    "8 unmapped resources, 1 deprecated write-heavy SOAP service)"
)

EXP_SOAP_SURFACE = (
    "SOAP ExpenseService ({http://xmlns.oracle.com/apps/financials/expenses/shared/"
    "common/expenseExternalService/}ExpenseService, lifecycle Deprecated, 17 "
    "operations: getExpense/findExpense/getExpenseReport/findExpenseReport reads + "
    "create/update/delete/merge/process writes)"
)

EXP_FAMILIES: dict[str, dict] = {
    "Printable Expense Report Format": {
        "verdict": "GAP", "covered_by": None,
        "reason": "layout generates the printable page for an expense report; no REST resource "
                  "returns this layout. expenseReports and expenses REST roots exist but are "
                  "VISIBLE-0 to this connection (SQL EXM_EXPENSE_REPORTS = 11,735, "
                  "EXM_EXPENSES = 103,959 rows), and the printable layout itself is a BI "
                  "Publisher template, not published data",
    },
}

_EXP_SNAKE = re.compile(r"(?<!^)(?=[A-Z])")


def _exp_snake(name: str) -> str:
    """CamelCase -> UPPER_SNAKE (attribute name normalisation)."""
    return _EXP_SNAKE.sub("_", name).upper()


def build_exp_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Expenses: REST targets, column rows, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Expenses" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(EXP_REST_TARGETS.items()):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(f"Expenses resource {res!r} has no described attributes")
        cols = []
        for attr in rec.get("attributes", []):
            col = _exp_snake(attr["name"])
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(f"Expenses resource {res!r}: no attribute name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = f"w05_describe_{res}.json; w05_metrics.json"
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute name "
                           f"normalised to the column)"
                           + (f"; {note}" if note and spec["reach"] == "KEYED" else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column here"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE", "reach": None,
                "endpoint": None, "operation": None, "verified": "Y",
                "reason": EXP_NO_ROUTE_REASON + " | " + EXP_SOAP_SURFACE,
                "evidence": "w05_describe_*.json; w05_metrics.json; soap_operations.json",
            })
    rows.sort(key=lambda r: (r["object_name"], "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_exp_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = EXP_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(f"Expenses demand family {name!r} has no verdict authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ============================================================ Payables
# Window 06 (2026-12-19): 30 candidate REST roots (29 /describe 200, the
# 30th -- `payables` -- is the ERP Document IO group at /api/erp/... and
# 404s on fscmRestApi). 17 roots name-match a Payables dictionary object and
# are routed; 4 child resources reach four more objects by KEYED path.
# Attribute -> column matching is name-normalised (CamelCase -> UPPER_SNAKE),
# the same rule the Cash Management and Expenses branches use. Rows/status
# are the measured 2026-12-19 probes in evidence/w06_metrics.json and
# w06_probe_behaviors.json.
PAY_REST_TARGETS: dict[str, dict] = {
    "invoices": {"object": "AP_INVOICES_ALL", "rows": 49170, "reach": "LIST", "status": 200},
    "invoiceHolds": {"object": "AP_HOLDS_ALL", "rows": 14624, "reach": "LIST", "status": 200},
    "invoiceApprovalsAndNotificationsHistory": {
        "object": "AP_INV_APRVL_HIST_ALL", "rows": 4555, "reach": "LIST", "status": 200},
    "payablesPayments": {"object": "AP_CHECKS_ALL", "rows": 8487, "reach": "LIST", "status": 200},
    "payablesPaymentTerms": {"object": "AP_TERMS_VL", "rows": 114, "reach": "LIST", "status": 200},
    "payablesDistributionSets": {
        "object": "AP_DISTRIBUTION_SETS_ALL", "rows": 86, "reach": "LIST", "status": 200},
    "payablesCalendarTypes": {
        "object": "AP_OTHER_PERIOD_TYPES", "rows": 13, "reach": "LIST", "status": 200},
    "payablesIncomeTaxRegions": {
        "object": "AP_INCOME_TAX_REGIONS", "rows": 56, "reach": "LIST", "status": 200},
    "payablesIncomeTaxTypes": {
        "object": "AP_INCOME_TAX_TYPES", "rows": 51, "reach": "LIST", "status": 200},
    "payablesInvoiceHolds": {
        "object": "AP_HOLD_CODES", "rows": 114, "reach": "LIST", "status": 200},
    "payablesInvoiceTolerances": {
        "object": "AP_TOLERANCE_TEMPLATES", "rows": 5, "reach": "LIST", "status": 200},
    "payablesOptions": {
        "object": "AP_SYSTEM_PARAMETERS_ALL", "rows": 210, "reach": "LIST", "status": 200},
    "payablesAndProcurementOptions": {
        "object": "FINANCIALS_SYSTEM_PARAMS_ALL", "rows": 210, "reach": "LIST", "status": 200},
    "payablesTaxReportingEntities": {
        "object": "AP_REPORTING_ENTITIES_ALL", "rows": 4, "reach": "LIST", "status": 200},
    "interimDocumentsPayables": {
        "object": "AP_DOCUMENTS_PAYABLE", "rows": 0, "reach": "LIST", "status": 200,
        "note": "VISIBLE-0 to this connection (describe 200, 120 attributes)"},
    "payablesInterfaceInvoices": {
        "object": "AP_INVOICES_INTERFACE", "rows": None, "reach": "KEYED", "status": 400,
        "note": "describe 200 (192 attributes); collection GET 400 (finder-only request "
                "API: PrimaryKey InvoiceId + LoadRequestId)"},
    "withholdingTaxGroupsLOV": {
        "object": "AP_AWT_GROUPS", "rows": 9, "reach": "LIST", "status": 200,
        "note": "LOV resource (read-only)"},
}

# Child resources reached by KEYED path on a parent (the parent's describe
# carries the child attributes; the route map records the object-level row).
PAY_CHILD_TARGETS: dict[str, dict] = {
    "invoiceLines": {
        "object": "AP_INVOICE_LINES_ALL",
        "endpoint": "/fscmRestApi/resources/11.13.18.05/invoices/{InvoiceId}/child/invoiceLines"},
    "invoiceDistributions": {
        "object": "AP_INVOICE_DISTRIBUTIONS_ALL",
        "endpoint": "/fscmRestApi/resources/11.13.18.05/invoices/{InvoiceId}/child/"
                    "invoiceLines/{LineNumber}/child/invoiceDistributions"},
    "invoiceInstallments": {
        "object": "AP_PAYMENT_SCHEDULES_ALL",
        "endpoint": "/fscmRestApi/resources/11.13.18.05/invoices/{InvoiceId}/child/"
                    "invoiceInstallments"},
    "relatedInvoices": {
        "object": "AP_INVOICE_PAYMENTS_ALL",
        "endpoint": "/fscmRestApi/resources/11.13.18.05/payablesPayments/{CheckId}/child/"
                    "relatedInvoices"},
}

# Payables REST roots with no dictionary object match (recorded, not silent).
PAY_UNMAPPED: dict[str, str] = {
    "payablesCalendarTypesLOV": "LOV duplicate of payablesCalendarTypes (AP_OTHER_PERIOD_TYPES); collection GET 403 to this connection",
    "payablesDistributionSetsLOV": "LOV duplicate of payablesDistributionSets (AP_DISTRIBUTION_SETS_ALL); 86 rows",
    "payablesIncomeTaxRegionsLOV": "LOV duplicate of payablesIncomeTaxRegions (AP_INCOME_TAX_REGIONS); collection GET 403",
    "payablesIncomeTaxTypesLOV": "LOV duplicate of payablesIncomeTaxTypes (AP_INCOME_TAX_TYPES); 51 rows",
    "payablesInvoiceHoldsLOV": "LOV duplicate of payablesInvoiceHolds (AP_HOLD_CODES); 114 rows",
    "payablesInvoiceTolerancesLOV": "LOV duplicate of payablesInvoiceTolerances (AP_TOLERANCE_TEMPLATES); collection GET 403",
    "payablesPaymentTermsLOV": "LOV duplicate of payablesPaymentTerms (AP_TERMS_VL); 114 rows",
    "payablesTaxReportingEntitiesLOV": "LOV duplicate of payablesTaxReportingEntities (AP_REPORTING_ENTITIES_ALL); collection GET 403",
    "payablesInterfaceRejectionsLOV": "17 rows (RejectionCode, RejectionReason): no AP dictionary object exposes these column names "
                                       "(AP_INTERFACE_REJECTIONS holds REJECT_LOOKUP_CODE / REJECTION_MESSAGE) - unmapped",
    "payablesInvoicesInSupplierPortal": "Supplier Portal Payables Invoices: describe 200 (46 attrs), collection GET 403 "
                                        "(permission denied to this connection); AP_INVOICES_ALL is reached by invoices",
    "withholdingTaxLines": "Withholding Tax Lines (6,852 rows, 31 attributes: TaxLineId, TaxRegimeCode, TaxRate...) - "
                           "the ZX tax-lines tables are not in the Payables dictionary chapter (Tax module)",
    "payeeBankAccountsLOV": "Payee Bank Accounts LOV: describe 200 (22 attrs), collection GET 400; the IBY bank-account "
                            "tables are not in the Payables dictionary chapter",
    "payables": "ERP Document IO group (paths under /api/erp/integrations/resources/v1/payables/...) - 404 on the "
                "fscmRestApi base; request-status GETs by id, no list operation",
}

PAY_NO_ROUTE_REASON = (
    "no listable Payables REST resource maps this object (Payables surface measured "
    "2026-12-19: 30 candidate roots, 17 name-match a dictionary object, 4 child "
    "resources reach 4 more objects by keyed path, 13 roots unmapped)"
)

PAY_SOAP_SURFACE = (
    "SOAP InvoiceService (getInvoiceStatus/findInvoiceStatus/getInvoiceInstallments reads "
    "+ writes) and InvoiceInterfaceService (getSupplierRejections/getInvoiceInterface/"
    "findInvoiceInterface reads); not used as routes"
)

PAY_FAMILIES: dict[str, dict] = {
    "Close Payables Accounting Period": {
        "verdict": "GAP", "covered_by": None,
        "reason": "period-close exceptions live in AP_PERIOD_CLOSE_EXCPS_GT; no Payables REST "
                  "resource maps that object (route NONE)"},
    "Import Payables Invoices": {
        "verdict": "GAP", "covered_by": None,
        "reason": "the import is a batch process over AP_INVOICES_INTERFACE; the interface rows are "
                  "readable only by KEYED path (payablesInterfaceInvoices collection GET 400)"},
    "Payables Cash Requirement Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "forecast over unpaid invoices and their payment schedules; invoices (AP_INVOICES_ALL) "
                  "is a LIST route"},
    "Payables Discounts Taken and Lost Report": {
        "verdict": "COVERED", "covered_by": "AP_CHECKS_ALL",
        "reason": "payments with discount amounts; payablesPayments (AP_CHECKS_ALL) is a LIST route"},
    "Payables Invoice Aging Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "unpaid invoices by aging period; invoices (AP_INVOICES_ALL) carries DueDate and "
                  "PaidStatus"},
    "Payables Invoice Register": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "invoice header detail; invoices (AP_INVOICES_ALL) is a LIST route (49,170 rows)"},
    "Payables Key Indicators Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "invoice/payment counts; invoices (AP_INVOICES_ALL) and payablesPayments "
                  "(AP_CHECKS_ALL) are LIST routes"},
    "Payables Matched and Modified Receipts Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "receipt matching data lives in the Purchasing/Receiving tables outside the "
                  "Payables dictionary; no Payables REST resource returns it"},
    "Payables Matching Detail Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICE_DISTRIBUTIONS_ALL",
        "reason": "invoice/PO/receipt match columns; invoiceDistributions child route reaches "
                  "AP_INVOICE_DISTRIBUTIONS_ALL by KEYED path"},
    "Payables Matching Hold Detail Report": {
        "verdict": "COVERED", "covered_by": "AP_HOLDS_ALL",
        "reason": "matching holds and release detail; invoiceHolds (AP_HOLDS_ALL) is a LIST route"},
    "Payables Open Items Revaluation Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "unpaid invoices and credit memos; invoices (AP_INVOICES_ALL) is a LIST route"},
    "Payables Payment Register": {
        "verdict": "COVERED", "covered_by": "AP_CHECKS_ALL",
        "reason": "payment detail; payablesPayments (AP_CHECKS_ALL) is a LIST route (8,487 rows)"},
    "Payables Period Close Exceptions Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "AP_PERIOD_CLOSE_EXCPS_GT has no route"},
    "Payables Selected Installments Selection Report": {
        "verdict": "COVERED", "covered_by": "AP_PAYMENT_SCHEDULES_ALL",
        "reason": "invoice installments; invoiceInstallments child route reaches "
                  "AP_PAYMENT_SCHEDULES_ALL by KEYED path"},
    "Payables Transactions Extract": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "invoice header detail; invoices (AP_INVOICES_ALL) is a LIST route"},
    "Payables Trial Balance Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "AP_TRIAL_BALANCES has no route"},
    "Payables Unaccounted Transactions and Sweep Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "accounting status lives in the Subledger Accounting (XLA) tables outside the "
                  "Payables dictionary; no Payables REST resource exposes it"},
    "Payables Withholding Tax Letter": {
        "verdict": "GAP", "covered_by": None,
        "reason": "withholding letter detail needs AP_AWT_TAX_RATES_ALL / AP_AWT_GROUP_TAXES_ALL "
                  "(no route); withholdingTaxLines is not a dictionary object"},
    "Payment Audit by Voucher Number Report": {
        "verdict": "COVERED", "covered_by": "AP_CHECKS_ALL",
        "reason": "payment voucher numbers; payablesPayments (AP_CHECKS_ALL) is a LIST route"},
    "Payments Extract": {
        "verdict": "COVERED", "covered_by": "AP_CHECKS_ALL",
        "reason": "payment header detail; payablesPayments (AP_CHECKS_ALL) is a LIST route"},
    "Prepayment Remittance Notice": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "prepayment invoices; invoices (AP_INVOICES_ALL) is a LIST route"},
    "Supplier Balance Aging Report": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "unpaid invoices by supplier and aging; invoices (AP_INVOICES_ALL) is a LIST route"},
    "Update and Report Income Tax Details": {
        "verdict": "COVERED", "covered_by": "AP_INCOME_TAX_TYPES",
        "reason": "income tax type/region reference data; payablesIncomeTaxTypes "
                  "(AP_INCOME_TAX_TYPES) is a LIST route"},
    "Update Matured Bills Payable Status": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "invoice status update over bills payable invoices; invoices (AP_INVOICES_ALL) "
                  "is a LIST route"},
    "US 1096 Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1096 summary data in AP_1096_DATA_ALL has no route"},
    "US 1099 Electronic Media Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 tape data in AP_1099_TAPE_DATA_ALL has no route"},
    "US 1099 Forms - Comma Delimited Format": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 data in AP_1099_TAPE_DATA_ALL / AP_1099G_DATA_ALL has no route"},
    "US 1099 Invoice Exceptions Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 income tax data lives in the 1099 tables outside the routed surface"},
    "US 1099 Payments Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 reportable supplier payments need the 1099 tax tables (no route)"},
    "US 1099 Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 tax tables have no route"},
    "US 1099 Supplier Exceptions Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "1099 income tax data lives in the 1099 tables outside the routed surface"},
    "Validate Payables Invoice": {
        "verdict": "COVERED", "covered_by": "AP_INVOICES_ALL",
        "reason": "invoice validation status; invoices (AP_INVOICES_ALL) is a LIST route"},
}

_PAY_SNAKE = re.compile(r"(?<!^)(?=[A-Z])")

# attribute names whose UPPER_SNAKE spelling differs from the column name
# (same word, different spelling only — no semantic renames without a
# value comparison).
PAY_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "payablesPaymentTerms": {
        "termsId": "TERM_ID", "cutoffDay": "DUE_CUTOFF_DAY",
    },
    "payablesDistributionSets": {"distributionSetId": "DISTRIBUTION_SET_ID"},
    "payablesCalendarTypes": {"periodsPERYear": "PERIODS_PER_YEAR"},
}


def _pay_snake(name: str) -> str:
    return _PAY_SNAKE.sub("_", name).upper()


def build_pay_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Payables: REST targets, child routes, column rows, NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Payables" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(PAY_REST_TARGETS.items()):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(f"Payables resource {res!r} has no described attributes")
        alias = PAY_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = alias.get(attr["name"]) or _pay_snake(attr["name"])
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(f"Payables resource {res!r}: no attribute name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = f"w06_describe_{res}.json; w06_metrics.json"
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute name "
                           f"normalised to the column)"
                           + (f"; {note}" if note and spec["reach"] == "KEYED" else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column here"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for res, spec in sorted(PAY_CHILD_TARGETS.items()):
        obj = spec["object"]
        if obj not in columns:
            raise AssertionError(f"Payables child target {obj} is not a dictionary object")
        if obj in object_route:
            continue
        object_route[obj] = {
            "object_name": obj, "scope": "*", "route": "REST", "reach": "KEYED",
            "endpoint": spec["endpoint"], "operation": res, "verified": "Y",
            "reason": (f"REST child resource {res} reached by KEYED path on its parent "
                       f"({spec['endpoint']}) - not listable on its own"),
            "evidence": "w06_describe_invoices.json; w06_describe_payablesPayments.json",
        }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE", "reach": None,
                "endpoint": None, "operation": None, "verified": "Y",
                "reason": PAY_NO_ROUTE_REASON + " | " + PAY_SOAP_SURFACE,
                "evidence": "w06_describe_*.json; w06_metrics.json; soap_operations.json",
            })
    rows.sort(key=lambda r: (r["object_name"], "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_pay_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = PAY_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(f"Payables demand family {name!r} has no verdict authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ---------------------------------------------------------------------------
# Window 07 (2026-12-20). Payments (chapter 19, IBY_*).
# ---------------------------------------------------------------------------
# The Payments REST surface (farfa, 13 endpoint groups / 7 roots) maps onto a
# small part of the chapter-19 dictionary: the payment process requests, the
# external payees, the payment-code / payment-method / payment-process-profile
# LOVs, and the IBY_PAYMENTS_ALL mirror of the AP payment rows.  Every other
# chapter-19 object is recorded NONE with the measured reason.
PAYMENTS_REST_TARGETS: dict[str, dict] = {
    "payablesPayments": {
        "object": "IBY_PAYMENTS_ALL", "rows": 9081, "reach": "LIST", "status": 200,
        "note": "the resource also exposes AP_CHECKS_ALL attributes (Payables "
                "chapter 18 route); 18 exact-name columns here"},
    "paymentProcessRequests": {
        "object": "IBY_PAY_SERVICE_REQUESTS", "rows": 1356, "reach": "LIST", "status": 200,
        "note": "6 attributes; 4 alias to IBY_PAY_SERVICE_REQUESTS columns "
                "(row 22 verified)"},
    "paymentsExternalPayees": {
        "object": "IBY_EXTERNAL_PAYEES_ALL", "rows": 0, "reach": "LIST", "status": 200,
        "note": "VISIBLE-0 to this connection (data-security scope; the table has "
                "2,076 rows); only exact-name attributes mapped, no value comparison"},
    "paymentCodesLOV": {
        "object": "IBY_PAYMENT_CODES_VL", "rows": 349, "reach": "LIST", "status": 200,
        "note": "LOV resource (read-only); DE_01 row verified against SQL"},
    "disbursementPaymentMethodsLOV": {
        "object": "IBY_PAYMENT_METHODS_VL", "rows": 148, "reach": "LIST", "status": 200,
        "note": "LOV resource (read-only); ACH row verified against SQL"},
    "paymentProcessProfilesLOV": {
        "object": "IBY_SYS_PMT_PROFILES_VL", "rows": 177, "reach": "LIST", "status": 200,
        "note": "LOV resource (read-only); CH_ISO20022_V2.0 row verified against SQL"},
}

# attribute names whose UPPER_SNAKE spelling differs from the column name.
# Every alias below was value-compared against SQL (see the dossier); the one
# resource whose collection returns 0 rows (paymentsExternalPayees) carries
# exact-name matches only.
PAYMENTS_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "paymentProcessRequests": {
        "PaymentProcessRequestId": "PAYMENT_SERVICE_REQUEST_ID",
        "SourceApplicationIdentifier": "CALLING_APP_ID",
        "PaymentProcessRequestName": "CALL_APP_PAY_SERVICE_REQ_CODE",
        "PaymentProcessRequestStatusCode": "PAYMENT_SERVICE_REQUEST_STATUS",
    },
    "paymentCodesLOV": {
        "PaymentCodeName": "MEANING",
        "PaymentCodeDescription": "DESCRIPTION",
        "PaymentCodeAlias": "FORMAT_VALUE",
        "Country": "TERRITORY_CODE",
        "FromDate": "START_DATE",
    },
    "disbursementPaymentMethodsLOV": {
        "PaymentMethodDescription": "DESCRIPTION",
        "BillsPayablePaymentMethodIndicator": "SUPPORT_BILLS_PAYABLE_FLAG",
        "MaturityDateOverride": "MATURITY_DATE_OFFSET_DAYS",
    },
    "paymentProcessProfilesLOV": {
        "PaymentProcessProfileCode": "SYSTEM_PROFILE_CODE",
        "PaymentProcessProfileName": "SYSTEM_PROFILE_NAME",
        "PaymentFileFormatCode": "PAYMENT_FORMAT_CODE",
        "SendToFile": "SEND_TO_FILE_FLAG",
        "PrintImmediately": "PRINT_INSTRUCTION_IMMED_FLAG",
        "TransmitImmediately": "TRANSMIT_INSTR_IMMED_FLAG",
    },
}

PAYMENTS_UNMAPPED: dict[str, str] = {
    "payablesPaymentTerms": "Payment Terms (AP_TERMS_VL) is a chapter-18 Payables "
                           "object, already routed by the Payables module and built as "
                           "PaymentTerms",
    "paymentTermsLOV": "Receivables payment terms LOV (37 rows) - Receivables module scope",
    "buyerInitiatedEarlyPaymentOffers": "Early Payment Offers joins AP_DISCOUNT_OFFERS_B/TL "
                                        "(chapter-18 Payables objects), not chapter 19; 1 row",
    "fedPaymentFormatMappings": "Federal Payment Format Mappings (US Federal Financials); "
                                "0 rows to this connection",
    "fedTreasuryConfirmationPayments": "Federal Treasury Confirmation Payments: collection "
                                       "GET 403 to this connection",
    "leaseAccountingPaymentItems": "Lease Accounting Payment Items (308 rows) - Leases "
                                   "module scope, not chapter 19",
    "payeeBankAccountsLOV": "Payee Bank Accounts LOV: describe 200 (22 attributes), "
                            "collection GET 400; not matched to a chapter-19 column",
    "digitalPaymentAccountAssignments": "child of paymentsExternalPayees (39 attributes); "
                                        "the parent collection returns 0 rows to this "
                                        "connection (IBY_DIGITAL_PAYMENT_ACCOUNTS)",
    "externalPartyPaymentMethods": "child of paymentsExternalPayees (10 attributes); the "
                                   "parent collection returns 0 rows to this connection "
                                   "(IBY_EXT_PARTY_PMT_MTHDS)",
    "paymentDff": "descriptive flexfield child of payablesPayments - child-only, no "
                  "chapter-19 dictionary object",
    "paymentGdf": "global descriptive flexfield child of payablesPayments - child-only, "
                  "no chapter-19 dictionary object",
    "relatedInvoices": "child of payablesPayments reached by KEYED path; its object "
                       "AP_INVOICE_PAYMENTS_ALL is a chapter-18 Payables object (routed in "
                       "the Payables module route map)",
    "relatedInvoiceGdf": "global descriptive flexfield child of relatedInvoices - child "
                         "only, no chapter-19 dictionary object",
}

PAYMENTS_NO_ROUTE_REASON = (
    "no listable Payments REST resource maps this object (Payments surface measured "
    "2026-12-20: farfa 13 endpoint groups over 7 root resources; 6 map chapter-19 "
    "objects (4 exact-name roots + 2 Payables-chapter counterparts), the rest are "
    "LOV/other-chapter/federal/lease resources or 403/404)"
)

PAYMENTS_SOAP_SURFACE = (
    "oeswf Payments pages matched by the scraper contain no Payments write/read "
    "service; the captured SOAP pages are Payment Status / Assigned Payment "
    "Instrument / Party-Owned Payment Instrument SDOs and Receivables payment "
    "terms pages - not used as routes"
)

PAYMENTS_FAMILIES: dict[str, dict] = {
    "Disbursement Accompanying Letter Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a payment-file accompanying letter TEMPLATE (layout), not a data "
                  "query; no REST resource returns the letter format"},
    "Disbursement Payment File Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "an EFT/check payment-file FORMAT template (layout); no REST resource "
                  "returns the format definition"},
    "Disbursement Payment File Register Formats": {
        "verdict": "COVERED", "covered_by": "IBY_PAYMENTS_ALL",
        "reason": "payment-file register content is the list of payment rows; "
                  "payablesPayments (IBY_PAYMENTS_ALL) is a LIST route with "
                  "PaymentFileReference and PaymentNumber"},
    "Disbursement Payment Process Request Status Report Formats": {
        "verdict": "COVERED", "covered_by": "IBY_PAY_SERVICE_REQUESTS",
        "reason": "payment process request status; paymentProcessRequests "
                  "(IBY_PAY_SERVICE_REQUESTS) is a LIST route with "
                  "PaymentProcessRequestStatusCode / StatusMeaning"},
    "Disbursement Positive Pay File Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a bank Positive Pay FILE template (layout); no REST resource returns "
                  "the file format"},
    "Disbursement Separate Remittance Advice Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a remittance-advice TEMPLATE (layout); no REST resource returns the "
                  "remittance advice"},
    "Funds Capture Accompanying Letter Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Funds Capture settlement-batch letter TEMPLATE; no Funds Capture REST "
                  "resource is routed for Payments"},
    "Funds Capture Authorization and Settlement Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Funds Capture authorization/settlement FILE FORMAT (layout); no Taxes "
                  "Capture REST route"},
    "Funds Capture Payer Notification Formats": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Funds Capture payer notification TEMPLATE; no Funds Capture REST route",
    },
}

_PAYMENTS_SNAKE = re.compile(r"(?<!^)(?=[A-Z])")


def _payments_snake(name: str) -> str:
    return _PAYMENTS_SNAKE.sub("_", name).upper()


def build_payments_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Payments: REST targets, column rows, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Payments" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(PAYMENTS_REST_TARGETS.items()):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(f"Payments resource {res!r} has no described attributes")
        alias = PAYMENTS_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = alias.get(attr["name"]) or _payments_snake(attr["name"])
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(f"Payments resource {res!r}: no attribute name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = f"w07_describe_{res}.json; w07_metrics.json; w07_probe_behaviors.json"
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute name "
                           f"normalised to the column)"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column here"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE", "reach": None,
                "endpoint": None, "operation": None, "verified": "Y",
                "reason": PAYMENTS_NO_ROUTE_REASON + " | " + PAYMENTS_SOAP_SURFACE,
                "evidence": "w07_describe_*.json; w07_metrics.json; soap_operations.json",
            })
    rows.sort(key=lambda r: (r["object_name"], "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_payments_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = PAYMENTS_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(f"Payments demand family {name!r} has no verdict authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ---------------------------------------------------------------------------
# Window 07 (2026-12-20). Receivables (chapter 20, RA_* / AR_*).
# ---------------------------------------------------------------------------
# The Receivables farfa surface (82 endpoint groups over 15 roots in
# MODULE_ROOT_SETS["Receivables"]) maps onto a small part of the chapter-20
# dictionary: customer transactions (invoices + credit memos), adjustments,
# cash receipts, receipt methods, the customer receipt-method assignment, and
# the transaction-source / transaction-type / payment-terms / memo-line LOVs.
# Every root below was /describe'd and value-compared against SQL
# (evidence/w07b_samples.json); the rest of chapter 20 is recorded NONE with
# the measured reason.
RECEIVABLES_REST_TARGETS: dict[str, dict] = {
    "receivablesInvoices": {
        "object": "RA_CUSTOMER_TRX_ALL", "rows": 173592, "reach": "LIST",
        "status": 200,
        "note": "transactions: invoices, debit memos and chargebacks; 77 "
                "attributes, the key column CUSTOMER_TRX_ID value-verified",
    },
    "receivablesCreditMemos": {
        "object": "RA_CUSTOMER_TRX_ALL", "rows": 2117, "reach": "LIST",
        "status": 200,
        "note": "credit memos are transactions in the same table; 62 "
                "attributes, CreditMemoCurrency aliases INVOICE_CURRENCY_CODE",
    },
    "receivablesAdjustments": {
        "object": "AR_ADJUSTMENTS_ALL", "rows": 66, "reach": "LIST",
        "status": 200,
        "note": "25 attributes; AdjustmentAmount->AMOUNT and "
                "AdjustmentDate->APPLY_DATE value-verified",
    },
    "standardReceipts": {
        "object": "AR_CASH_RECEIPTS_ALL", "rows": 53513, "reach": "LIST",
        "status": 200,
        "note": "51 attributes; StandardReceiptId->CASH_RECEIPT_ID and "
                "Currency->CURRENCY_CODE value-verified",
    },
    "receiptMethods": {
        "object": "AR_RECEIPT_METHODS", "rows": 91, "reach": "LIST",
        "status": 200,
        "note": "91 rows = AR_RECEIPT_METHODS 91; the LOV publishes seed ids "
                "(-4 ..) while the table carries the pod ids, so rows align "
                "by NAME (value-compared)",
    },
    "receiptMethodAssignments": {
        "object": "RA_CUST_RECEIPT_METHODS", "rows": 163, "reach": "LIST",
        "status": 200,
        "note": "163 rows = RA_CUST_RECEIPT_METHODS 163; "
                "CustomerReceiptMethodId->CUST_RECEIPT_METHOD_ID and "
                "Primary->PRIMARY_FLAG value-verified",
    },
    "transactionSourcesLOV": {
        "object": "RA_BATCH_SOURCES_ALL", "rows": 73, "reach": "LIST",
        "status": 200,
        "note": "73 LOV rows vs 75 table rows; the ids differ so the rows "
                "align by NAME (value-compared)",
    },
    "transactionTypesLOV": {
        "object": "RA_CUST_TRX_TYPES_ALL", "rows": 142, "reach": "LIST",
        "status": 200,
        "note": "142 rows; the LOV ids differ from CUST_TRX_TYPE_ID (id 33 is "
                "a different type), so the rows align by NAME (value-compared)",
    },
    "paymentTermsLOV": {
        "object": "RA_TERMS_VL", "rows": 37, "reach": "LIST", "status": 200,
        "note": "37 rows; PaymentTermsId->TERM_ID and Name value-verified",
    },
    "memoLinesLOV": {
        "object": "AR_MEMO_LINES_ALL_VL", "rows": 124, "reach": "LIST",
        "status": 200,
        "note": "124 rows; MemoLineId->MEMO_LINE_ID, Name, TaxCode and "
                "TaxProductCategory value-verified",
    },
}

# Attribute names whose UPPER_SNAKE spelling differs from the column name.
# ONLY aliases that were value-compared against SQL are listed
# (evidence/w07b_samples.json, 2026-12-20).
RECEIVABLES_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "receivablesInvoices": {
        "CustomerTransactionId": "CUSTOMER_TRX_ID",
        "TransactionNumber": "TRX_NUMBER",
        "TransactionDate": "TRX_DATE",
        "ConversionDate": "EXCHANGE_DATE",
        "ConversionRate": "EXCHANGE_RATE",
        "ConversionRateType": "EXCHANGE_RATE_TYPE",
        "CrossReference": "CT_REFERENCE",
        "LegalEntityIdentifier": "LEGAL_ENTITY_ID",
        "FirstPartyRegistrationNumber": "FIRST_PTY_REG_ID",
        "ThirdPartyRegistrationNumber": "THIRD_PTY_REG_ID",
        "InvoicingRule": "INVOICING_RULE_ID",
    },
    "receivablesCreditMemos": {
        "CustomerTransactionId": "CUSTOMER_TRX_ID",
        "TransactionNumber": "TRX_NUMBER",
        "TransactionDate": "TRX_DATE",
        "AccountingDate": "TRX_DATE",
        "CreditMemoCurrency": "INVOICE_CURRENCY_CODE",
    },
    "receivablesAdjustments": {
        "AdjustmentAmount": "AMOUNT",
        "AdjustmentDate": "APPLY_DATE",
        "AccountingDate": "GL_DATE",
        "AccountedAmount": "ACCTD_AMOUNT",
    },
    "standardReceipts": {
        "StandardReceiptId": "CASH_RECEIPT_ID",
        "Currency": "CURRENCY_CODE",
        "RemittanceBankDepositDate": "DEPOSIT_DATE",
    },
    "receiptMethodAssignments": {
        "CustomerReceiptMethodId": "CUST_RECEIPT_METHOD_ID",
        "Primary": "PRIMARY_FLAG",
    },
    "paymentTermsLOV": {"PaymentTermsId": "TERM_ID"},
    "memoLinesLOV": {"MemoLineId": "MEMO_LINE_ID"},
}

RECEIVABLES_UNMAPPED: dict[str, str] = {
    "receivablesCustomerAccountActivities": "458 rows: a customer-account summary "
                                           "(TotalOpenReceivablesForAccount) whose columns live in the "
                                           "Trading Community / HZ customer-account objects, not chapter 20; "
                                           "the nearest chapter-20 object (AR_DOC_TRANSFER_CUSTOMER_EXT) shares "
                                           "only 6 audit columns",
    "receivablesCustomerAccountSiteActivities": "543 rows: the site-level twin of the "
                                                "account summary; same Trading Community columns, no chapter-20 "
                                                "object",
    "receivablesDisputes": "describe 200 (20 attributes) but collection GET 403 to this "
                           "connection; the only chapter-20 near-match AR_DISPUTE_HISTORY carries "
                           "DISPUTE_AMOUNT and no transaction number",
    "receivablesBusinessUnitsLOV": "0 rows to this connection (VISIBLE-0; BusinessUnitId / "
                                   "PrimaryLedgerId are HR / GL objects, not chapter 20)",
    "customerAccountSitesLOV": "1,046 rows: HZ_CUST_ACCT_SITES_ALL / HZ_CUST_SITE_USES_ALL "
                               "(Trading Community) - not a chapter-20 object",
    "autoInvoiceInterfaceLines": "describe 200 (21 attributes) but collection GET 403 to "
                                 "this connection; RA_INTERFACE_LINES_ALL is the table behind it",
    "nettingAgreements": "Netting module resource (farfa group 'Netting Agreements/Receivables "
                         "Transaction Types'), not chapter 20",
}

RECEIVABLES_NO_ROUTE_REASON = (
    "no listable Receivables REST resource maps this object (Receivables surface "
    "measured 2026-12-20: farfa 82 endpoint groups over 15 roots; 10 map "
    "chapter-20 objects (RA_CUSTOMER_TRX_ALL twice, AR_ADJUSTMENTS_ALL, "
    "AR_CASH_RECEIPTS_ALL, AR_RECEIPT_METHODS, RA_CUST_RECEIPT_METHODS, "
    "RA_BATCH_SOURCES_ALL, RA_CUST_TRX_TYPES_ALL, RA_TERMS_VL, "
    "AR_MEMO_LINES_ALL_VL), the rest are LOV/other-chapter/403/404 resources)"
)

RECEIVABLES_SOAP_SURFACE = (
    "oeswf Receivables pages are Standard Receipt / Receipt Application / "
    "Payment Terms services (createStandardReceipt, createApplyReceipt, "
    "findTransactionPaymentTerms ...); they are write APIs over the same rows "
    "and are not used as list routes"
)

RECEIVABLES_FAMILIES: dict[str, dict] = {
    "Automatic Bills Receivable Remittance Execution Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Bills Receivable remittance batch detail; no Bills Receivable "
                  "REST resource is routed for Receivables"},
    "Automatic Bills Receivable Transactions Batch Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Bills Receivable batch creation detail; no Bills Receivable "
                  "REST route"},
    "Automatic Receipt Creation and Remittance Execution Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "automatic receipts and their remittance batches are receipt "
                  "rows; standardReceipts (AR_CASH_RECEIPTS_ALL) is a LIST route "
                  "with RECEIPT_NUMBER / RECEIPT_DATE / AMOUNT / STATUS"},
    "Bad Debt Provision Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "provisioning exposure computed from customer percent-collectible "
                  "credit data that no chapter-20 REST route publishes"},
    "Bank Risk Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "receipts at risk with the remittance bank; standardReceipts "
                  "(AR_CASH_RECEIPTS_ALL) carries the factoring columns "
                  "(SELECTED_FOR_FACTORING_FLAG, FACTOR_DISCOUNT_AMOUNT)"},
    "Billing History Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "transaction history by customer site; receivablesInvoices "
                  "(RA_CUSTOMER_TRX_ALL) is a LIST route with TRX_NUMBER / "
                  "TRX_DATE / BILL_TO_SITE_USE_ID"},
    "Clear Receipts Automatically Execution Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "clearing status of customer receipts; standardReceipts "
                  "(AR_CASH_RECEIPTS_ALL) is the receipt row (STATUS, "
                  "ANTICIPATED_CLEARING_DATE)"},
    "Close Matured Bills Receivable Execution Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "Bills Receivable maturity/close detail; no Bills Receivable "
                  "REST route"},
    "Create Automatic Receipt Write-offs Execution Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "write-offs of unapplied receipt amounts; standardReceipts "
                  "(AR_CASH_RECEIPTS_ALL) is the receipt row being written off"},
    "Create Customer Statements Execution Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "customer statement generation is a print process; the "
                  "statement layout is not a data route"},
    "Customer Account Status Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "open items and balance due per customer account; "
                  "receivablesInvoices (RA_CUSTOMER_TRX_ALL) is the transaction "
                  "row behind open items"},
    "Customer Balances Revaluation Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "revaluation difference between original and revalued customer "
                  "balances is a GL revaluation computation, not a chapter-20 route"},
    "Customer Balances Revaluation Report: Customer Address Information": {
        "verdict": "GAP", "covered_by": None,
        "reason": "layout section of the customer balances revaluation report "
                  "(address detail)"},
    "Customer Balances Revaluation Report: Customer Contact Information": {
        "verdict": "GAP", "covered_by": None,
        "reason": "layout section of the customer balances revaluation report "
                  "(contact detail)"},
    "Customer Balances Revaluation Report: Customer Payment Information": {
        "verdict": "GAP", "covered_by": None,
        "reason": "layout section of the customer balances revaluation report "
                  "(payment detail)"},
    "Customer Balances Revaluation Report: Customer Reference Account Information": {
        "verdict": "GAP", "covered_by": None,
        "reason": "layout section of the customer balances revaluation report "
                  "(reference account detail)"},
    "Document Number Audit Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "document numbers assigned to transactions; "
                  "receivablesInvoices (RA_CUSTOMER_TRX_ALL) carries "
                  "DOC_SEQUENCE_VALUE / TRX_NUMBER per business unit"},
    "Format Automatic Receipts Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout (automatic receipts sent to customers); no REST "
                  "resource returns the layout"},
    "Generate Late Charges Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "late charges on overdue transactions; receivablesInvoices "
                  "(RA_CUSTOMER_TRX_ALL) carries LATE_CHARGES_ASSESSED and "
                  "TERM_DUE_DATE"},
    "Import AutoInvoice Execution Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "AutoInvoice interface line execution; the "
                  "autoInvoiceInterfaceLines resource answers describe 200 but "
                  "its collection GET is 403 to this connection, and no other "
                  "chapter-20 route reads RA_INTERFACE_LINES_ALL"},
    "Invoices Posted to Suspense Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "AutoInvoice suspense-account postings; the interface lines are "
                  "not reachable (autoInvoiceInterfaceLines collection GET 403)"},
    "Potential Reconciling Items Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "journal items that may post to the wrong GL account; a GL "
                  "journal query, not a chapter-20 REST route"},
    "Prepare Receivables to General Ledger Reconciliation Process": {
        "verdict": "GAP", "covered_by": None,
        "reason": "extract summed by the Receivables-to-GL reconciliation report; "
                  "the subledger accounting data is not a chapter-20 REST route"},
    "Print Adjustments Report": {
        "verdict": "COVERED", "covered_by": "AR_ADJUSTMENTS_ALL",
        "reason": "adjustments by business unit, adjustment number and "
                  "transaction; receivablesAdjustments (AR_ADJUSTMENTS_ALL) is a "
                  "LIST route with ADJUSTMENT_NUMBER / CUSTOMER_TRX_ID"},
    "Print Bills Receivable Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "bills receivable detail; no Bills Receivable REST route"},
    "Print Chargebacks Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for chargebacks sent to customers; the layout "
                  "itself is not a data route"},
    "Print Credit Memos Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for credit memos sent to customers"},
    "Print Debit Memos Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for debit memos sent to customers"},
    "Print Detailed Balance Forward Bills Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for balance-forward bills sent to customers"},
    "Print Invoices Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for invoices sent to customers"},
    "Print Summary Balance Forward Bills Template": {
        "verdict": "GAP", "covered_by": None,
        "reason": "a PRINT layout for summary balance-forward bills sent to "
                  "customers"},
    "Process Receipts Through Lockbox Execution Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "receipts created from lockbox transmissions; standardReceipts "
                  "(AR_CASH_RECEIPTS_ALL) is the receipt row (RECEIPT_NUMBER, "
                  "RECEIPT_BATCH_ID)"},
    "Receipts Awaiting Bank Clearance Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "receipts waiting for the remittance bank to clear; "
                  "standardReceipts (AR_CASH_RECEIPTS_ALL) carries STATUS and "
                  "ANTICIPATED_CLEARING_DATE"},
    "Receipts Awaiting Remittance Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "receipts waiting to be remitted; standardReceipts "
                  "(AR_CASH_RECEIPTS_ALL) carries the remittance bank account "
                  "and maturity columns"},
    "Receipts Days Late Analysis Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "weighted average days late per customer is payment date minus "
                  "due date; receivablesInvoices (RA_CUSTOMER_TRX_ALL) carries "
                  "TERM_DUE_DATE and the transaction amount"},
    "Receivables Aging by General Ledger Account Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "outstanding receivable balances by GL account as of a date; "
                  "receivablesInvoices (RA_CUSTOMER_TRX_ALL) is the transaction "
                  "row behind open balances"},
    "Receivables Open Items Revaluation Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "GL revaluation adjustment of open items; a GL computation, not "
                  "a chapter-20 REST route"},
    "Receivables Projected Gains and Losses Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "projected unrealised gain/loss on foreign-currency transactions; "
                  "a revaluation computation"},
    "Recognize Revenue Execution Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "revenue recognition distributions from invoicing rules; the "
                  "revenue distribution rows are not a chapter-20 REST route"},
    "Reversal Status Report": {
        "verdict": "COVERED", "covered_by": "AR_CASH_RECEIPTS_ALL",
        "reason": "automatic receipt reversal status per settlement batch; "
                  "standardReceipts (AR_CASH_RECEIPTS_ALL) carries "
                  "REVERSAL_CATEGORY / REVERSAL_DATE / REVERSAL_COMMENTS"},
    "Transaction Details Report": {
        "verdict": "COVERED", "covered_by": "RA_CUSTOMER_TRX_ALL",
        "reason": "invoices, credit memos, debit memos and chargebacks with header "
                  "detail; receivablesInvoices and receivablesCreditMemos "
                  "(RA_CUSTOMER_TRX_ALL) are LIST routes"},
}

_RECEIVABLES_SNAKE = re.compile(r"(?<!^)(?=[A-Z])")


def _receivables_snake(name: str) -> str:
    return _RECEIVABLES_SNAKE.sub("_", name).upper()


def build_receivables_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Receivables: REST targets, column rows, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Receivables" and rec.get("attributes"):
            described[rec["resource"]] = rec

    # Largest collection first: an object reached by two resources (e.g.
    # RA_CUSTOMER_TRX_ALL via receivablesInvoices 173,592 rows and via
    # receivablesCreditMemos 2,117) names its PRIMARY resource on the
    # object-level row, and that has to be the big one.
    for res, spec in sorted(RECEIVABLES_REST_TARGETS.items(),
                            key=lambda kv: (-(kv[1].get("rows") or 0), kv[0])):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Receivables resource {res!r} has no described attributes")
        alias = RECEIVABLES_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = alias.get(attr["name"]) or _receivables_snake(attr["name"])
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(
                f"Receivables resource {res!r}: no attribute name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = ("w07b_describe_%s.json; w07b_metrics.json; "
                    "w07b_samples.json" % res)
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute "
                           f"name normalised to the column)"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column "
                           f"here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": RECEIVABLES_NO_ROUTE_REASON + " | "
                          + RECEIVABLES_SOAP_SURFACE,
                "evidence": ("w07b_describe_*.json; w07b_metrics.json; "
                             "soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_receivables_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(
            f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = RECEIVABLES_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(
                f"Receivables demand family {name!r} has no verdict authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ── Window 07, module 3 (2026-12-20): Revenue Management (chapter 21) ────────
#
# The smallest Financials surface measured in this window: farfa publishes 9
# endpoint groups over TWO fscmRestApi roots, and the rest of the Revenue
# Management surface is a child chain under a single contract header.  Measured
# 2026-12-20 (evidence/w07c_metrics.json, w07c_describe_*.json,
# w07c_probe_behaviors.json, w07c_probe_VERDICT.md).
REVENUEMANAGEMENT_REST_TARGETS: dict[str, dict] = {
    "revenueContracts": {
        "object": "VRM_CUSTOMER_CONTRACT_HEADERS", "rows": 50, "reach": "LIST",
        "status": 200,
        "note": "50 rows = VRM_CUSTOMER_CONTRACT_HEADERS 50; 24 attributes; "
                "fields= answers HTTP 400 on this root so rows are fetched "
                "whole and projected client-side",
    },
    "revenueSchedulingRulesLOV": {
        "object": "VRM_REVENUE_RULES", "rows": 44, "reach": "LIST",
        "status": 200,
        "note": "44 LOV rows vs VRM_REVENUE_RULES 18: the LOV returns the "
                "seeded system rules (negative RuleId, e.g. -3 'In Arrears') "
                "plus the customer's own, so the LOV is the picker population "
                "and the table is the customer share",
    },
}

# Attribute names whose UPPER_SNAKE spelling differs from the column name.
# ONLY aliases that were value-compared against SQL are listed.
REVENUEMANAGEMENT_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "revenueContracts": {
        "CustomerContractHeaderId": "CUSTOMER_CONTRACT_HEADER_ID",
    },
    "revenueSchedulingRulesLOV": {
        "RuleId": "REVENUE_RULE_ID",
    },
}

REVENUEMANAGEMENT_UNMAPPED: dict[str, str] = {
    "VRM_STANDALONE_SALES":
        "0 rows on the pod; the farfa index exposes standalone selling prices "
        "only as an Oracle Boss data object "
        "(/api/boss/data/objects/ora/erpCore/revenueManagement/v1/"
        "revenueContractStandaloneSellingPrices), which answers HTTP 401 to "
        "this connection and is not an fscmRestApi resource",
    "VRM_PERF_OBLIGATION_LINES":
        "148 rows; reaction only through the Boss path "
        "revenueSourceDocumentAdditionalSublines (HTTP 401) or the deep child "
        "chain revenueContracts/{id}/child/performanceObligations/child/"
        "sourceDocuments/... — one request per contract per level, which this "
        "module does not walk",
}

REVENUEMANAGEMENT_NO_ROUTE_REASON = (
    "no listable Revenue Management REST resource maps this object (the "
    "Revenue Management surface measured 2026-12-20 is farfa 9 endpoint "
    "groups over 2 fscmRestApi roots — revenueContracts and "
    "revenueSchedulingRulesLOV — plus a child chain under one contract "
    "header; the chapter-21 dictionary is 206 tables and 71 views)"
)

REVENUEMANAGEMENT_SOAP_SURFACE = (
    "oeswf Revenue Management services are write APIs over the same contract "
    "rows (create/update revenue contract, allocate transaction price) and "
    "are not used as list routes"
)

# One Report Layout row exists for this module in the Financials report
# inventory (rows 572-574: a dashboard, a data model and one report layout).
REVENUEMANAGEMENT_FAMILIES: dict[str, dict] = {
    "Revenue Contract Account Activities Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "revenue contract account balances by performance "
                  "obligation, extracted from Oracle Revenue Management AND "
                  "Oracle Subledger Accounting; the report layout is GAP even "
                  "though revenueContracts (VRM_CUSTOMER_CONTRACT_HEADERS 50) "
                  "and its performanceObligations child (VRM_PERF_OBLIGATIONS "
                  "132) are readable, because the account-activity balances "
                  "themselves sit in the Subledger Accounting tables and not "
                  "on the contract or obligation row",
    },
}


def _revenuemanagement_snake(name: str) -> str:
    return _RECEIVABLES_SNAKE.sub("_", name).upper()


def build_revenuemanagement_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Revenue Management: REST targets, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "RevenueManagement" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(REVENUEMANAGEMENT_REST_TARGETS.items(),
                            key=lambda kv: (-(kv[1].get("rows") or 0), kv[0])):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Revenue Management resource {res!r} has no described "
                "attributes")
        alias = REVENUEMANAGEMENT_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = (alias.get(attr["name"])
                   or _revenuemanagement_snake(attr["name"]))
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(
                f"Revenue Management resource {res!r}: no attribute "
                f"name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = ("w07c_describe_%s.json; w07c_metrics.json; "
                    "w07c_probe_behaviors.json" % res)
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute "
                           f"name normalised to the column)"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column "
                           f"here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": REVENUEMANAGEMENT_NO_ROUTE_REASON + " | "
                          + REVENUEMANAGEMENT_SOAP_SURFACE,
                "evidence": ("w07c_describe_*.json; w07c_metrics.json; "
                             "soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_revenuemanagement_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(
            f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = REVENUEMANAGEMENT_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(
                f"Revenue Management demand family {name!r} has no verdict "
                "authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ── Window 08 (2026-12-20): Advanced Collections (chapter 2) ────────────────
#
# farfa publishes 8 endpoint groups over FOUR fscmRestApi roots
# (collectionPromises, collectionStrategies, collectionsDelinquencies and
# creditAndCollectionsDataPoints).  Probed 2026-12-20
# (evidence/w08_describe_*.json, w08_metrics.json, w08_probe_behaviours2.json):
#
#   collectionStrategies       200, 222 rows = IEX_STRATEGIES 222
#   creditAndCollectionsDataPoints 200, 288 rows = AR_CMGT_DATA_POINTS_B 300
#                              (the 288 ENABLED_FLAG='Y' rows) — an
#                              OUT-OF-CHAPTER object (chapter 20 Receivables)
#   collectionPromises         200, 0 visible rows; IEX_PROMISE_DETAILS holds 8
#   collectionsDelinquencies   200, 0 visible rows; IEX_DELINQUENCIES_ALL
#                              holds 91,627
#
# The two VISIBLE-0 roots are recorded as REST routes with the visibility gap
# disclosed; the data-points root reads a Receivables-chapter object and is
# therefore not object-level routed in this module's map (recorded in the
# dossier, and named in tests/test_advancedcollections_module.py
# `_BUILT_NOT_ROUTED`).
ADVANCEDCOLLECTIONS_REST_TARGETS: dict[str, dict] = {
    "collectionStrategies": {
        "object": "IEX_STRATEGIES", "rows": 222, "reach": "LIST",
        "status": 200,
        "note": "222 REST rows = IEX_STRATEGIES 222; StrategyStatus values "
                "Open 104 / Closed 112 / Canceled 4 / On Hold 2. String "
                "equality q= answers 400 (StrategyStatus/BusinessUnit not "
                "queryable); numerics and q=StrategyId>0 / Score>50 work",
    },
    "collectionPromises": {
        "object": "IEX_PROMISE_DETAILS", "rows": 0, "reach": "LIST",
        "status": 200,
        "note": "VISIBLE-0: 0 rows for this connection (200, totalResults 0); "
                "IEX_PROMISE_DETAILS holds 8 rows (SQL probe 2026-12-20)",
    },
    "collectionsDelinquencies": {
        "object": "IEX_DELINQUENCIES_ALL", "rows": 0, "reach": "LIST",
        "status": 200,
        "note": "VISIBLE-0: 0 rows for this connection (200, totalResults 0); "
                "IEX_DELINQUENCIES_ALL holds 91,627 rows (SQL probe "
                "2026-12-20)",
    },
}

# Attribute names whose UPPER_SNAKE spelling differs from the column name.
# collectionStrategies aliases were value-compared against SQL on real rows
# (evidence/w08_samples.json + runsql probe 2026-12-20).  The promise and
# delinquency collections answer 0 rows to REST, so their aliases are derived
# from the describe attribute titles and the SQL column names (which agree
# one-for-one) — recorded as a VISIBLE-0 limitation in the dossier.
ADVANCEDCOLLECTIONS_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "collectionStrategies": {
        "StrategyId": "STRATEGY_ID",
        "Score": "SCORE_VALUE",
        "CreatedBy": "CREATED_BY",
        "CreationDate": "CREATION_DATE",
        "LastUpdateDate": "LAST_UPDATE_DATE",
        "LastUpdatedBy": "LAST_UPDATED_BY",
    },
    "collectionPromises": {
        "PromiseDetailId": "PROMISE_DETAIL_ID",
        "PromiseDate": "PROMISE_DATE",
        "PromiseAmount": "PROMISE_AMOUNT",
        "Currency": "CURRENCY_CODE",
        "PaymentMethod": "PROMISE_PAYMENT_METHOD",
        "PaymentAccount": "ACCOUNT",
        "PromiseItemNumber": "PROMISE_ITEM_NUMBER",
        "PromiseBalanceAmount": "AMOUNT_DUE_REMAINING",
        "PromiseMadeBy": "PROMISE_MADE_BY",
        "CreatedBy": "CREATED_BY",
        "CreationDate": "CREATION_DATE",
        "LastUpdateDate": "LAST_UPDATE_DATE",
        "LastUpdatedBy": "LAST_UPDATED_BY",
    },
    "collectionsDelinquencies": {
        "DelinquencyId": "DELINQUENCY_ID",
        "CreatedBy": "CREATED_BY",
        "CreationDate": "CREATION_DATE",
        "LastUpdateDate": "LAST_UPDATE_DATE",
        "LastUpdatedBy": "LAST_UPDATED_BY",
        "LastUpdateLogin": "LAST_UPDATE_LOGIN",
        "UnpaidReason": "UNPAID_REASON_CODE",
        "Status": "STATUS",
        "PaymentScheduleId": "PAYMENT_SCHEDULE_ID",
    },
}

ADVANCEDCOLLECTIONS_NO_ROUTE_REASON = (
    "no listable Advanced Collections REST resource maps this object (the "
    "Advanced Collections surface measured 2026-12-20 is farfa 8 endpoint "
    "groups over 4 fscmRestApi roots — collectionStrategies, "
    "collectionPromises, collectionsDelinquencies and "
    "creditAndCollectionsDataPoints — while the chapter-2 dictionary is 65 "
    "tables and 16 views: aging buckets, dunning, disputes, score components "
    "and strategy work items have no REST collection on the pod)"
)

ADVANCEDCOLLECTIONS_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Advanced Collections (0 services, 0 "
    "SDOs — scripts/scrape_oeswf_soap.py --module 'Advanced Collections', "
    "2026-12-20), so SOAP is not a route for this module"
)

# 11 Report Layout rows in the Financials report inventory (rows 79-100).
ADVANCEDCOLLECTIONS_FAMILIES: dict[str, dict] = {
    "Aging by Common Currency Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "open transactions converted to one currency and bucketed by "
                  "the 7-bucket aging method; the chapter-2 aging tables "
                  "(AR_AGING_BUCKETS, AR_AGING_BUCKET_LINES_B) have no REST "
                  "route and the open-item amounts sit in Receivables "
                  "transactions, not on any Advanced Collections root",
    },
    "Collections Adjustment Confirmation Delivery": {
        "verdict": "GAP", "covered_by": None,
        "reason": "delivery letter for a submitted adjustment (adjustment "
                  "number, requested amount, creation date); no Advanced "
                  "Collections REST root publishes an adjustment — "
                  "receivablesAdjustments belongs to the Receivables module",
    },
    "Collections Aging 4 Bucket Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "customer open-transaction aging by the 4-bucket method; "
                  "the aging buckets (AR_AGING_BUCKETS 12 rows) have no REST "
                  "route",
    },
    "Collections Aging 7 Bucket Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "customer open-transaction aging by the 7-bucket method; "
                  "the aging buckets have no REST route",
    },
    "Collections Aging by Collector 7 Bucket Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "open-transaction aging grouped by collector; AR_COLLECTORS "
                  "holds 63 rows but no Advanced Collections REST root "
                  "exposes collectors, and the aging buckets have no route",
    },
    "Collections Dispute Confirmation Delivery": {
        "verdict": "GAP", "covered_by": None,
        "reason": "delivery letter for a submitted dispute; the dispute views "
                  "IEX_DISPUTES_V / IEX_DISPUTE_LINES_V are not fscmRestApi "
                  "resources and receivablesDisputes belongs to the "
                  "Receivables module (and answers 403 on this connection)",
    },
    "Collections Payment Confirmation Delivery": {
        "verdict": "GAP", "covered_by": None,
        "reason": "delivery letter for a submitted payment (payment number, "
                  "amount, date paid); IEX_PAYMENTS_V is not an fscmRestApi "
                  "resource and receipts belong to the Receivables module",
    },
    "Collections Promise Confirmation Delivery": {
        "verdict": "COVERED", "covered_by": "IEX_PROMISE_DETAILS",
        "reason": "promise amount and promise date; collectionPromises "
                  "(IEX_PROMISE_DETAILS) is a REST LIST route carrying "
                  "PromiseAmount / PromiseDate per promise (0 rows visible to "
                  "this connection — VISIBLE-0, 8 rows in the table)",
    },
    "Promise Reconciliation Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "promise information BY COLLECTOR reconciled against the "
                  "payments received; AR_COLLECTORS has no REST route and the "
                  "payments received sit in Receivables (AR_CASH_RECEIPTS_ALL), "
                  "so the report cannot be composed from the module's roots",
    },
    "Send Dunning Letters": {
        "verdict": "GAP", "covered_by": None,
        "reason": "dunning program that sends aged/staged dunning letters; "
                  "dunning rows (IEX_DUNNINGS 3,715) and dunning plans "
                  "(IEX_DUNNING_PLANS_B 2) have no REST route",
    },
    "Validate Customer Dunning Setup Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "customer dunning setup validation (missing e-mail, fax or "
                  "contact name); dunning plans (IEX_DUNNING_PLANS_B 2) have "
                  "no REST route and customer contacts belong to the Trading "
                  "Community module",
    },
}


def _advancedcollections_snake(name: str) -> str:
    return _RECEIVABLES_SNAKE.sub("_", name).upper()


def build_advancedcollections_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Advanced Collections: REST targets, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Advanced Collections" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(ADVANCEDCOLLECTIONS_REST_TARGETS.items(),
                            key=lambda kv: (-(kv[1].get("rows") or 0), kv[0])):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Advanced Collections resource {res!r} has no described "
                "attributes")
        alias = ADVANCEDCOLLECTIONS_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = (alias.get(attr["name"])
                   or _advancedcollections_snake(attr["name"]))
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(
                f"Advanced Collections resource {res!r}: no attribute "
                f"name-matches {obj}")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = ("w08_describe_%s.json; w08_metrics.json; "
                    "w08_probe_behaviours2.json" % res)
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute "
                           f"name normalised to the column)"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                           f"{len(cols)} of its attributes name-match a column "
                           f"here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": ADVANCEDCOLLECTIONS_NO_ROUTE_REASON + " | "
                          + ADVANCEDCOLLECTIONS_SOAP_SURFACE,
                "evidence": ("w08_describe_*.json; w08_metrics.json; "
                             "soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_advancedcollections_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(
            f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = ADVANCEDCOLLECTIONS_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(
                f"Advanced Collections demand family {name!r} has no verdict "
                "authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ============================================================ Bill Management
# Window 09 (2026-12-20). Bill Management (chapter 4) is a REST SINGLE-ROOT
# module: the farfa book publishes exactly one resource — billManagementUsers
# ("used to enroll users for bill management"; 12 rows on dev37), which reads
# ARB_REG_ACCESS_REQUESTS (12) joined to ARB_REG_USER_PROFILES (8). The other
# 13 chapter-4 objects have no REST resource, no erpintegrations read handle
# and no SOAP operation.
BILLMANAGEMENT_REST_TARGETS: dict[str, dict] = {
    "billManagementUsers": {
        "objects": {
            "ARB_REG_ACCESS_REQUESTS": {
                "reach": "LIST",
                "rows": 12,
                "status": 200,
                "note": "12 REST rows = ARB_REG_ACCESS_REQUESTS 12 "
                        "(REG_ACCESS_REQ_ID = BillManagementUserRegistrationId; "
                        "REQ_STATUS ORA_REGISTERED on all 12)",
                "columns": {
                    "BillManagementUserRegistrationId": "REG_ACCESS_REQ_ID",
                    "RegistrationStatus": "REQ_STATUS",
                    "CreationDate": "CREATION_DATE",
                    "CreatedBy": "CREATED_BY",
                    "LastUpdateDate": "LAST_UPDATE_DATE",
                    "LastUpdatedBy": "LAST_UPDATED_BY",
                },
            },
            "ARB_REG_USER_PROFILES": {
                "reach": "LIST",
                "rows": 8,
                "status": 200,
                "note": "read through the billManagementUsers join (8 profiles "
                        "back the 12 registration rows; Name = FIRST_NAME || ' ' "
                        "|| LAST_NAME, EmailAddress = EMAIL_ADDRESS, "
                        "RegistrationStatus joins REG_STATUS); AccountNumber / "
                        "CustomerName come from the customer account "
                        "(ARB_REG_ACCESS_DETAILS.CUST_ACCOUNT_ID)",
                "columns": {
                    "EmailAddress": "EMAIL_ADDRESS",
                },
            },
        },
    },
}

BILLMANAGEMENT_NO_ROUTE_REASON = (
    "no listable Bill Management REST resource maps this object (the Bill "
    "Management surface measured 2026-12-20 is farfa 1 endpoint group over 1 "
    "fscmRestApi root — billManagementUsers, reading "
    "ARB_REG_ACCESS_REQUESTS / ARB_REG_USER_PROFILES — while the chapter-4 "
    "dictionary is 12 tables and 3 views: payment audit, preferences, LDAP / "
    "role / access-detail registrations, system parameters, lookups and "
    "customer-account sites have no REST collection on the pod)"
)

BILLMANAGEMENT_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Bill Management (0 services, 0 SDOs — "
    "scripts/scrape_oeswf_soap.py --module 'Bill Management', 2026-12-20), so "
    "SOAP is not a route for this module"
)

# The Financials prebuilt report inventory publishes NO Bill Management report
# layout (financials-reports.xls 591 rows, security-reports.xls,
# setup-reports.xls; analyze-and-report.html links no Bill Management report
# book). One demand-family row records the measured absence so the coverage
# gate is never vacuous (gate check 3).
BILLMANAGEMENT_ABSENCE_FAMILY = "Bill Management (no published report layout)"
BILLMANAGEMENT_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Bill "
    "Management report layouts (financials-reports.xls sheet 'Reports and "
    "Analyses', 591 rows: no 'Bill Management' product family; "
    "security-reports.xls and setup-reports.xls: 0 rows; analyze-and-report."
    "html links no Bill Management report book). The /Financials/Receivables/"
    "Bill Presentment catalog locations belong to the Receivables product "
    "family. The module's demand baseline is therefore its chapter-4 object "
    "list (12 tables / 3 views); only ARB_REG_ACCESS_REQUESTS (12 rows) and "
    "ARB_REG_USER_PROFILES (8) are reachable through billManagementUsers "
    "while ARB_PAYMENT_AUDIT (9 rows) and ARB_LOOKUPS (38) have no route"
)


def build_billmanagement_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Bill Management: the one REST root, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Bill Management" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(BILLMANAGEMENT_REST_TARGETS.items()):
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Bill Management resource {res!r} has no described attributes")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w09_describe_%s.json; w09_metrics.json; w09_probe_behaviors.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr in rec.get("attributes", []):
                col = alias.get(attr["name"])
                if col and col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr["name"], col))
            if not cols:
                raise AssertionError(
                    f"Bill Management resource {res!r}: no attribute maps a "
                    f"column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column (attribute "
                               f"name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": BILLMANAGEMENT_NO_ROUTE_REASON + " | "
                          + BILLMANAGEMENT_SOAP_SURFACE,
                "evidence": ("w09_describe_billManagementUsers.json; "
                             "w09_metrics.json; soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_billmanagement_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Bill Management now has {len(layouts)} report layouts in "
            "reports.json — author demand-family verdicts")
    return [{
        "family": BILLMANAGEMENT_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Bill Management report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": BILLMANAGEMENT_ABSENCE_REASON,
    }]


# ============================================================ General Ledger
# Window 09 (2026-12-20). General Ledger (chapter 13, 294 tables / 34 views)
# is a RECONCILED existing module: the 11 entities were built in Windows
# 24-36 and are untouched here. The route map below records what the farfa
# surface + the pod probes measured (evidence/w09_gl_metrics.json,
# evidence/w09_gl_describe_*.json, evidence/w09_gl_probe.log).
GENERALLEDGER_REST_TARGETS: dict[str, dict] = {
    "journalBatches": {
        "object": "GL_JE_BATCHES", "rows": 54016, "reach": "LIST",
        "status": 200, "endpoint": "/fscmRestApi/resources/11.13.18.05/journalBatches",
        "note": "54,016 rows on dev37 (the Window-24 description recorded "
                "53,881 — the collection has grown); Status P posted / U+u "
                "unposted / M validation error / V unapproved; q= is "
                "server-queryable; orderBy PascalCase only",
    },
    "journalHeaders": {
        "object": "GL_JE_HEADERS", "rows": None, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/journalBatches/{JeBatchId}/child/journalHeaders",
        "note": "CHILD path only (no flat /journalHeaders collection, HTTP "
                "404); 36 described attributes; identity is JournalName",
    },
    "journalLines": {
        "object": "GL_JE_LINES", "rows": None, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/journalBatches/{JeBatchId}/child/journalHeaders/{journalHeadersUniqID}/child/journalLines",
        "note": "CHILD path only below journalHeaders below journalBatches; "
                "identity is JeLineNumber within its entry",
    },
    "accountCombinationsLOV": {
        "object": "GL_CODE_COMBINATIONS", "rows": 59778, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountCombinationsLOV",
        "note": "59,778 rows on dev37; /accountCombinations itself is HTTP "
                "403 for this integration user, so the LOV is the only read",
    },
    "codeCombinationsLOV": {
        "object": "GL_CODE_COMBINATIONS", "rows": 613463, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/codeCombinationsLOV",
        "note": "pod-only root (not in the farfa 26D book): the segment "
                "fields accept q=Account= and resolves an account",
    },
    "currencyConversionTypesLOV": {
        "object": "GL_DAILY_CONVERSION_TYPES", "rows": 9, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/currencyConversionTypesLOV",
        "note": "9 rows; 3 attributes only; no status/enabled column",
    },
    "journalSourcesLOV": {
        "object": "GL_JE_SOURCES", "rows": 56, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/journalSourcesLOV",
        "note": "56 rows; three columns only; no status / enabled / date",
    },
    "journalCategoriesLOV": {
        "object": "GL_JE_CATEGORIES", "rows": 162, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/journalCategoriesLOV",
        "note": "162 rows; four attributes",
    },
    "accountingPeriodStatusLOV": {
        "object": "GL_PERIOD_STATUSES", "rows": 116270, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingPeriodStatusLOV",
        "note": "ClosingStatus N/O/C/P per ledger; 116,270 rows on dev37 "
                "this re-probe (the Window-24 description recorded 648 paged "
                "rows — the collection grew; paging is capped at 500)",
    },
    "accountingPeriodsLOV": {
        "object": "GL_PERIODS", "rows": 5452, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingPeriodsLOV",
        "note": "5,452 rows on dev37 this re-probe; the plain calendar "
                "carries NO closing status",
    },
    "ledgersLOV": {
        "object": "GL_LEDGERS", "rows": 317, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/ledgersLOV",
        "note": "317 rows on dev37 this re-probe",
    },
    "contractLegalEntityLedgers": {
        "object": "GL_LEDGERS", "rows": 293, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/contractLegalEntityLedgers",
        "note": "pod-only root (not in the farfa 26D book): ledger paired "
                "with its legal entity; 293 rows",
    },
    "dataAccessSetLedgersLOV": {
        "object": "GL_ACCESS_SET_LEDGERS", "rows": 415, "reach": "LIST",
        "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/dataAccessSetLedgersLOV",
        "note": "415 rows; access set x ledger pairs",
    },
    "ledgerBalances": {
        "object": "GL_BALANCES", "rows": None, "reach": "KEYED",
        "status": 400,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/ledgerBalances",
        "note": "FINDER-ONLY: a bare GET answers HTTP 400 'use one of "
                "supported finders: AccountBalanceFinder or "
                "AccountGroupBalanceFinder'; one account combination per "
                "call, period in MM-YY form",
    },
}

# Attribute names whose UPPER_SNAKE spelling differs from the column name
# (the snake rule turns 'JeBatchId' into JE_BATCH_ID already; these are the
# rest, each checked against the oedmf column list).
GENERALLEDGER_ATTR_ALIASES: dict[str, dict[str, str]] = {
    "journalBatches": {
        "BatchName": "NAME",
        "BatchDescription": "DESCRIPTION",
    },
    "journalHeaders": {
        "JournalName": "NAME",
        "JournalDescription": "DESCRIPTION",
    },
    "journalLines": {
        "JeLineNumber": "JE_LINE_NUM",
    },
    "accountCombinationsLOV": {
        "_CODE_COMBINATION_ID": "CODE_COMBINATION_ID",
        "_CHART_OF_ACCOUNTS_ID": "CHART_OF_ACCOUNTS_ID",
    },
    "currencyConversionTypesLOV": {
        "ConversionTypeId": "CONVERSION_TYPE",
    },
    "accountingPeriodStatusLOV": {
        "PeriodNameId": "PERIOD_NAME",
        "EffectivePeriodNumber": "EFFECTIVE_PERIOD_NUM",
        "PeriodNumber": "PERIOD_NUM",
    },
    "accountingPeriodsLOV": {
        "PeriodNameId": "PERIOD_NAME",
        "PeriodSetNameId": "PERIOD_SET_NAME",
        "PeriodNumber": "PERIOD_NUM",
    },
    "ledgerBalances": {
        "PeriodName": "PERIOD_NAME",
        "Currency": "CURRENCY_CODE",
    },
}

GENERALLEDGER_NO_ROUTE_REASON = (
    "no listable General Ledger REST resource maps this object (the General "
    "Ledger surface measured 2026-12-20 is farfa 13 root resources — "
    "journalBatches with the journalHeaders/journalLines children, "
    "ledgerBalances, chartOfAccountsFilters and the 10 List-of-Values roots "
    "— plus the two pod-only roots codeCombinationsLOV and "
    "contractLegalEntityLedgers: the chapter-13 dictionary is 294 tables and "
    "34 views — budgets, encumbrances, allocations, security, reconciliation "
    "and the other GL_* tables have no REST collection on the pod)"
)

GENERALLEDGER_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for General Ledger (0 services, 0 SDOs — "
    "scripts/scrape_oeswf_soap.py --module 'General Ledger', 2026-12-20), so "
    "SOAP is not a route for this module"
)

# 21 Report Layout rows for General Ledger in the Financials report inventory.
GENERALLEDGER_FAMILIES: dict[str, dict] = {
    "Account Analysis for Contra Account Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "contra-account balances by natural-account and "
                  "balancing-segment value; balances are finder-only (one "
                  "account combination per call on /ledgerBalances) and no "
                  "REST resource maps a contra account",
    },
    "Accounting Automation Exception Analysis Report Email": {
        "verdict": "GAP", "covered_by": None,
        "reason": "accounting-automation processed data and errors; the "
                  "automation tables (GL_ACCOUNTING_AUTOMATION_*) have no "
                  "REST resource on this pod",
    },
    "Average Balance Audit Account Analysis Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "average balances and the activity behind them; "
                  "GL_BALANCES carries the *_ADB columns but /ledgerBalances "
                  "is finder-only (one combination per call) — no "
                  "collection-wide average-balance list",
    },
    "Balancing Segment Value Assignment Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "primary balancing segment value assignment to legal "
                  "entities and ledgers; no REST resource exposes the "
                  "segment-value-to-legal-entity mapping on this pod",
    },
    "Chart of Accounts Mapping Rules Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "chart-of-accounts mapping rules; /chartOfAccountsLOV "
                  "publishes 6 attributes (no mapping rules) and no other "
                  "chart-mapping REST root exists on this pod",
    },
    "Enterprise Structures Setup Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "chart of accounts structures, segments, value sets and "
                  "ledgers setup; /chartOfAccounts is HTTP 404 and "
                  "/valueSetsLOV, /accountStructures and "
                  "/chartOfAccountsStructureInstances are all HTTP 404 "
                  "(measured Window 24, re-confirmed in the entity "
                  "description)",
    },
    "General Ledger Account Details Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_LINES",
        "reason": "periodic journal activity per account: journal lines are "
                  "readable through the journalBatches -> journalHeaders -> "
                  "journalLines child path (child LIST route), and the "
                  "account combination rides on the line; the opening "
                  "balance is a separate finder-only read",
    },
    "General Ledger and Subledger Accounting by Journal Lines Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "GL and Subledger Accounting journal lines side by side; "
                  "the SLA journal tables belong to the Subledger "
                  "Accounting module (chapter 22) and are not in this "
                  "module's route map",
    },
    "General Ledger Journal and Balance Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "journal entries AND account balances together; the "
                  "balance leg is finder-only (AccountBalanceFinder, one "
                  "combination per call on /ledgerBalances) so a "
                  "population-level report cannot be composed over REST",
    },
    "General Ledger Journal Entry Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_HEADERS",
        "reason": "journal activity by period or date range: journal "
                  "entries are readable through the journalBatches -> "
                  "journalHeaders child path (child LIST route, 36 "
                  "attributes; identity is JournalName)",
    },
    "General Ledger Trial Balance Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "detailed/summary actual balances by ledger and "
                  "balancing-segment value; /ledgerBalances answers 400 "
                  "without a finder and the AccountBalanceFinder takes ONE "
                  "account combination per call — no collection-wide "
                  "balance list",
    },
    "Journals Batch Summary Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_BATCHES",
        "reason": "posted journal batches (ledger, currency, balancing "
                  "segment, totals): /journalBatches is a REST LIST route "
                  "returning 54,016 rows",
    },
    "Journals Day Book Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_LINES",
        "reason": "posted journal details by accounting date: journal lines "
                  "are readable through the journalBatches -> journalHeaders "
                  "-> journalLines child path",
    },
    "Journals Details Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_LINES",
        "reason": "journal details of the selected posting status: lines "
                  "through the journalBatches -> journalHeaders -> "
                  "journalLines child path and the batch Status",
    },
    "Journals Extract": {
        "verdict": "COVERED", "covered_by": "GL_JE_LINES",
        "reason": "journal details (ledger, accounting date, posting date, "
                  "source, currency): GL_JE_LINES through the child path",
    },
    "Journals Report": {
        "verdict": "COVERED", "covered_by": "GL_JE_HEADERS",
        "reason": "journal activity (ledger, accounting date, posting date, "
                  "source, currency): GL_JE_HEADERS through the "
                  "journalBatches -> journalHeaders child path",
    },
    "Reconciled Transactions Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "reconciled clearing-account journal lines; the "
                  "reconciliation data sits in GL_JE_LINES_RECON, which has "
                  "no REST resource on this pod",
    },
    "Trial Balance - Average Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "ending balances and period/quarter/year average-to-date "
                  "balances; balances are finder-only (one combination per "
                  "call on /ledgerBalances)",
    },
    "Trial Balance Extract": {
        "verdict": "GAP", "covered_by": None,
        "reason": "period debits and credits with beginning/ending "
                  "balances; the balance leg is finder-only (one "
                  "combination per call)",
    },
    "Trial Balance Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "period debits, credits and beginning/ending balances per "
                  "ledger; /ledgerBalances is finder-only",
    },
    "Unreconciled Transactions Report": {
        "verdict": "GAP", "covered_by": None,
        "reason": "unreconciled clearing-account journal lines; "
                  "GL_JE_LINES_RECON has no REST resource on this pod",
    },
}

# The one GL REST root whose backing object is NOT a chapter-13 dictionary
# object: chartOfAccountsLOV reads the common-features chart structure
# (FND_ID_FLEX_STRUCTURES), outside the 294 + 34 chapter-13 dictionary.
GENERALLEDGER_OUT_OF_DICTIONARY = {
    "chartOfAccountsLOV": (
        "chartOfAccountsLOV carries StructureInstanceId / "
        "StructureInstanceNumber / StructureInstanceCode — the chart "
        "structure is a common-features object (FND_ID_FLEX_STRUCTURES), not "
        "a chapter-13 dictionary object; 6 attributes, no segments, no "
        "value sets (measured 2026-12-20: 136 rows)",
        "w09_gl_describe_chartOfAccountsLOV.json; w09_gl_metrics.json",
    ),
}


def _generalledger_snake(name: str) -> str:
    return _RECEIVABLES_SNAKE.sub("_", name).upper()


def build_generalledger_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for General Ledger: REST targets, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_routes: dict[str, dict] = {}

    described: dict[str, dict] = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "General Ledger" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(GENERALLEDGER_REST_TARGETS.items(),
                            key=lambda kv: (-(kv[1].get("rows") or 0), kv[0])):
        obj = spec["object"]
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"General Ledger resource {res!r} has no described attributes")
        alias = GENERALLEDGER_ATTR_ALIASES.get(res, {})
        cols = []
        for attr in rec.get("attributes", []):
            col = (alias.get(attr["name"])
                   or _generalledger_snake(attr["name"]))
            if col in columns.get(obj, set()) and (obj, col) not in claimed:
                claimed.add((obj, col))
                cols.append((attr["name"], col))
        if not cols:
            raise AssertionError(
                f"General Ledger resource {res!r}: no attribute name-matches "
                f"{obj}")
        endpoint = spec["endpoint"]
        evidence = ("w09_gl_describe_%s.json; w09_gl_metrics.json"
                    % (res if res != "journalHeaders" else "journalHeaders"))
        note = spec.get("note")
        for attr_name, col in cols:
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"{res}.{attr_name} returns this column (attribute "
                           f"name normalised to the column)"
                           + (f"; {note}" if note else "")),
                "evidence": evidence,
            })
        rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                     else "keyed access only")
        obj_reason = (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                      f"{len(cols)} of its attributes name-match a column here"
                      + (f"; {note}" if note else ""))
        if obj not in object_routes:
            object_routes[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": spec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y", "reason": obj_reason, "evidence": evidence,
            }
        else:
            # a second root reaches the same object (e.g. ledgersLOV and
            # contractLegalEntityLedgers both read GL_LEDGERS)
            object_routes[obj]["reason"] += f" | also reached by {obj_reason}"

    # chartOfAccountsLOV reaches a common-features object, not a chapter-13
    # one: record it in a synthetic string-valued row via the reason of
    # nothing — the dictionary has no row to attach it to, so the dossier
    # carries the measurement (GENERALLEDGER_OUT_OF_DICTIONARY).
    for obj in sorted(columns):
        if obj in object_routes:
            rows.append(object_routes[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": GENERALLEDGER_NO_ROUTE_REASON + " | "
                          + GENERALLEDGER_SOAP_SURFACE,
                "evidence": ("w09_gl_describe_*.json; w09_gl_metrics.json; "
                             "soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_generalledger_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(
            f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = GENERALLEDGER_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(
                f"General Ledger demand family {name!r} has no verdict "
                "authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


# ============================================================ Subledger Accounting
# Window 09 (2026-12-21). Subledger Accounting (chapter 22, 206 tables / 48
# views) is a NEW module. The farfa 26D book publishes 7 fscmRestApi roots over
# 14 endpoint groups, and the pod probes measured each one
# (evidence/w09_sla_metrics.json, evidence/w09_sla_describe_*.json,
# evidence/w09_sla_probe.log, evidence/w09_sla_child_behaviours.json,
# evidence/w09_sla_child_values.json).
SUBLEDGERACCOUNTING_REST_TARGETS: dict[str, dict] = {
    "accountingSetupAccountRules": {
        "rows": 1637, "reach": "LIST", "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingSetupAccountRules",
        "note": "Subledger Accounting Account Rules; 1,637 rows on dev37, 12 "
                "described attributes; q=ApplicationId>0 and "
                "q=SegmentRuleCode='X' both answer 200; the child collection "
                "accountingSetupAccountRules/{SegmentRuleId}/child/"
                "XlaAcctgAccountRuleDetail answered 200 (3 rows on the first "
                "rule, key field SegmentRuleId)",
        "objects": {
            "XLA_SEG_RULES_VL": {
                "columns": {
                    "ApplicationId": "APPLICATION_ID",
                    "SegmentRuleCode": "SEGMENT_RULE_CODE",
                    "Name": "NAME",
                    "Description": "DESCRIPTION",
                    "TransactionCOAId": "TRANSACTION_COA_ID",
                    "SegmentRuleTypeCode": "SEGMENT_RULE_TYPE_CODE",
                    "AccountingCOAId": "ACCOUNTING_COA_ID",
                    "SegmentRuleId": "SEGMENT_RULE_ID",
                    "FlexfieldSegmentCode": "FLEXFIELD_SEGMENT_CODE",
                    "FlexfieldAssignModeCode": "FLEXFIELD_ASSIGN_MODE_CODE",
                    "FlexValueSetId": "FLEX_VALUE_SET_ID",
                    "EnabledFlag": "ENABLED_FLAG",
                },
                "note": "the rule header view (application, rule code, name, "
                        "description, the two charts of accounts, the flexfield "
                        "segment and assignment mode, the value set and the "
                        "enabled flag)",
            },
            "XLA_SEG_RULE_DETAILS": {
                "columns": {
                    "SegmentRuleDetailId": "SEGMENT_RULE_DETAIL_ID",
                    "SegmentRuleSequence": "USER_SEQUENCE",
                    "InputSourceApplicationId": "INPUT_SOURCE_APPLICATION_ID",
                    "InputSourceTypeCode": "INPUT_SOURCE_TYPE_CODE",
                    "InputSourceCode": "INPUT_SOURCE_CODE",
                    "ValueSourceApplicationId": "VALUE_SOURCE_APPLICATION_ID",
                    "ValueSourceTypeCode": "VALUE_SOURCE_TYPE_CODE",
                    "ValueSourceCode": "VALUE_SOURCE_CODE",
                    "ValueSourceOriginCode": "VALUE_SOURCE_ORIGIN_CODE",
                    "ValueConstant": "VALUE_CONSTANT",
                    "ValueCodeCombinationId": "VALUE_CODE_COMBINATION_ID",
                    "ValueMappingSetCode": "VALUE_MAPPING_SET_CODE",
                    "ValueFlexfieldSegmentCode": "VALUE_FLEXFIELD_SEGMENT_CODE",
                    "ValueSegmentRuleApplId": "VALUE_SEGMENT_RULE_APPL_ID",
                    "ValueSegmentRuleTypeCode": "VALUE_SEGMENT_RULE_TYPE_CODE",
                    "ValueSegmentRuleCode": "VALUE_SEGMENT_RULE_CODE",
                },
                "note": "the rule detail lines, reached only through the "
                        "XlaAcctgAccountRuleDetail child collection of one "
                        "segment rule (no flat collection)",
            },
        },
    },
    "accountingSetupMappingSets": {
        "rows": 382, "reach": "LIST", "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingSetupMappingSets",
        "note": "Subledger Accounting Mapping Sets; 382 rows on dev37, 17 "
                "described attributes (OutputType and Source1..Source10 are "
                "not columns of the dictionary view); three child collections "
                "answered 200 on MappingSetId 300000058804021: "
                "XlaAcctgMappingSetFlavor (1 row), XlaAcctgMappingSetInput "
                "(1), and XlaAcctgMappingSetValue below the flavor (5)",
        "objects": {
            "XLA_MAPPING_SETS_VL": {
                "columns": {
                    "ApplicationId": "APPLICATION_ID",
                    "MappingSetCode": "MAPPING_SET_CODE",
                    "MappingSetId": "MAPPING_SET_ID",
                    "Name": "NAME",
                    "Description": "DESCRIPTION",
                    "NumberInputs": "NUM_INPUTS",
                },
                "note": "the mapping set header view (application, set code, "
                        "name, description, number of inputs)",
            },
            "XLA_MAPPING_SET_FLAVORS": {
                "columns": {
                    "MappingSetFlavorId": "MAPPING_SET_FLAVOR_ID",
                    "MappingSetCode": "MAPPING_SET_CODE",
                    "StripeId": "STRIPE_ID",
                    "DefaultConstant": "DEFAULT_CONSTANT",
                    "DefaultCcid": "DEFAULT_CCID",
                },
                "note": "mapping set flavors, reached through the "
                        "XlaAcctgMappingSetFlavor child collection; the "
                        "attribute ValueSetCode is not a column here "
                        "(the flavor carries FLEXFIELD_SEGMENT_CODE)",
            },
            "XLA_MAPPING_SET_INPUTS": {
                "columns": {
                    "MappingSetInputId": "MAPPING_SET_INPUT_ID",
                    "MappingSetCode": "MAPPING_SET_CODE",
                    "InputSequence": "INPUT_SEQ",
                    "SourceOriginCode": "SOURCE_ORIGIN_CODE",
                    "SourceApplicationId": "SOURCE_APPLICATION_ID",
                    "SourceTypeCode": "SOURCE_TYPE_CODE",
                    "SourceCode": "SOURCE_CODE",
                    "FlexSegment": "FLEX_SEGMENT",
                    "LookupType": "LOOKUP_TYPE",
                    "ValueSetId": "VALUE_SET_ID",
                },
                "note": "mapping set inputs, reached through the "
                        "XlaAcctgMappingSetInput child collection",
            },
            "XLA_MAPPING_SET_VALUES": {
                "columns": {
                    "MappingSetValueId": "MAPPING_SET_VALUE_ID",
                    "MappingSetCode": "MAPPING_SET_CODE",
                    "MappingSetFlavorId": "MAPPING_SET_FLAVOR_ID",
                    "StripeId": "STRIPE_ID",
                    "ValueConstant": "VALUE_CONSTANT",
                    "ValueCodeCombinationId": "VALUE_CODE_COMBINATION_ID",
                    "TransactionCOAId": "TRANSACTION_COA_ID",
                    "InputValueConstant1": "INPUT_VALUE_CONSTANT1",
                    "Enabled": "ENABLED_FLAG",
                    "EffectiveStartDate": "EFFECTIVE_START_DATE",
                    "EffectiveEndDate": "EFFECTIVE_END_DATE",
                },
                "note": "mapping set values, reached only through the "
                        "XlaAcctgMappingSetValue grandchild collection below a "
                        "mapping set flavor (5 rows on the first flavor)",
            },
        },
    },
    "accountingEventTypesLOV": {
        "rows": 652, "reach": "LIST", "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingEventTypesLOV",
        "note": "List of Values / Event Types List of Values; 652 rows on "
                "dev37, 5 attributes; q=EventClassCode='X' answers 200",
        "objects": {
            "XLA_EVENT_TYPES_VL": {
                "columns": {
                    "ApplicationId": "APPLICATION_ID",
                    "EventClassCode": "EVENT_CLASS_CODE",
                    "EventTypeCode": "EVENT_TYPE_CODE",
                    "EventTypeName": "NAME",
                },
                "note": "the event-type view; the LOV publishes no entity "
                        "code and no flags",
            },
        },
    },
    "accountingEventClassesLOV": {
        "rows": 207, "reach": "LIST", "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV",
        "note": "List of Values / Event Classes List of Values; 207 rows on "
                "dev37, 5 attributes; q=EventClassName>0 answers 400 and "
                "q=ApplicationId='X' answers 500 (the LOV is only filterable "
                "on its own text attributes)",
        "objects": {
            "XLA_EVENT_CLASSES_VL": {
                "columns": {
                    "ApplicationId": "APPLICATION_ID",
                    "EventClassCode": "EVENT_CLASS_CODE",
                    "EventClassName": "NAME",
                },
                "note": "the event-class view; the LOV attribute "
                        "ProcessCategoryCode is not a column of "
                        "XLA_EVENT_CLASSES_VL",
            },
        },
    },
    "subledgerApplicationsLOV": {
        "rows": 35, "reach": "LIST", "status": 200,
        "endpoint": "/fscmRestApi/resources/11.13.18.05/subledgerApplicationsLOV",
        "note": "List of Values / Subledger Applications List of Values; 35 "
                "rows on dev37, 4 attributes, all four name-match a column",
        "objects": {
            "XLA_SUBLEDGERS_VL": {
                "columns": {
                    "ApplicationId": "APPLICATION_ID",
                    "ApplicationName": "APPLICATION_NAME",
                    "ApplicationShortName": "APPLICATION_SHORT_NAME",
                    "Description": "DESCRIPTION",
                },
                "note": "the subledger application view (35 applications)",
            },
        },
    },
}

# Two SLA REST roots read chapter-8 Financials Common Module tables
# (FUN_ADM_MAPPING_SETS_* / FUN_ADM_ATTRIBUTE_RULES), so they map no
# chapter-22 dictionary object. Recorded rather than dropped.
SUBLEDGERACCOUNTING_OUT_OF_DICTIONARY = {
    "attributeDerivationMappingSets": (
        "Attribute Derivation Mapping Sets — 2 rows on dev37, 17 attributes; "
        "the backing tables (FUN_ADM_MAPPING_SET*, child "
        "FunAdmMappingSetInput / FunAdmMappingSetFlavor, both 200) are "
        "Financials Common Module chapter-8 objects, not chapter-22 ones",
        "w09_sla_describe_attributeDerivationMappingSets.json; "
        "w09_sla_metrics.json; w09_sla_child_behaviours.json",
    ),
    "attributeDerivationRules": (
        "Attribute Derivation Rules — 0 rows on dev37 (empty collection, "
        "HTTP 200); the backing table is a Financials Common Module "
        "chapter-8 object, not a chapter-22 dictionary object",
        "w09_sla_describe_attributeDerivationRules.json; w09_sla_metrics.json",
    ),
}

SUBLEDGERACCOUNTING_NO_ROUTE_REASON = (
    "no listable Subledger Accounting REST resource maps this object (the SLA "
    "surface measured 2026-12-21 is farfa 7 root resources over 14 endpoint "
    "groups — accountingSetupAccountRules with its XlaAcctgAccountRuleDetail "
    "child, accountingSetupMappingSets with the XlaAcctgMappingSetFlavor / "
    "Value / Input children, the two attribute-derivation roots that read "
    "chapter-8 tables, and the three List-of-Values roots — while the "
    "chapter-22 dictionary is 206 tables and 48 views: the accounting-event, "
    "transaction, journal-entry-rule, analytical, formula, balance and "
    "extract tables have no REST collection on the pod)"
)

SUBLEDGERACCOUNTING_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Subledger Accounting (0 services, 0 "
    "SDOs — scripts/scrape_oeswf_soap.py --module 'Subledger Accounting', "
    "2026-12-21), so SOAP is not a route for this module"
)

# The Financials prebuilt report inventory publishes NO Subledger Accounting
# report layout (financials-reports.xls sheet 'Reports and Analyses': 0 rows
# with Product = 'Subledger Accounting'; the one report whose NAME mentions
# Subledger Accounting — 'General Ledger and Subledger Accounting by Journal
# Lines Report' — is a General Ledger product row). One demand-family row
# records the measured absence so the coverage gate is never vacuous.
SUBLEDGERACCOUNTING_ABSENCE_FAMILY = (
    "Subledger Accounting (no published report layout)"
)
SUBLEDGERACCOUNTING_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Subledger "
    "Accounting report layouts (financials-reports.xls sheet 'Reports and "
    "Analyses', 591 rows: no 'Subledger Accounting' product family; the 7 "
    "'Accounting Hub' rows belong to Accounting Hub, the 3 'Financials for "
    "Asia/Pacific' and 1 'Financials for EMEA' rows to their localisations, "
    "and 'General Ledger and Subledger Accounting by Journal Lines Report' "
    "to the General Ledger family). The module's demand baseline is therefore "
    "its chapter-22 object list (206 tables / 48 views); the reachable part "
    "is XLA_SEG_RULES_VL (1,637 rows), XLA_MAPPING_SETS_VL (382), "
    "XLA_EVENT_TYPES_VL (652), XLA_EVENT_CLASSES_VL (207) and "
    "XLA_SUBLEDGERS_VL (35) plus their child collections, while the "
    "accounting-event, transaction and journal-entry-rule tables have no "
    "route"
)


def _subledgeraccounting_snake(name: str) -> str:
    return _RECEIVABLES_SNAKE.sub("_", name).upper()


def build_subledgeraccounting_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Subledger Accounting: the 5 REST roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_routes: dict[str, dict] = {}

    described: dict[str, dict] = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Subledger Accounting" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(SUBLEDGERACCOUNTING_REST_TARGETS.items(),
                            key=lambda kv: (-(kv[1].get("rows") or 0), kv[0])):
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Subledger Accounting resource {res!r} has no described "
                "attributes")
        endpoint = spec["endpoint"]
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols: list[tuple[str, str]] = []
            for attr_name, col in alias.items():
                if col not in columns.get(obj, set()):
                    raise AssertionError(
                        f"Subledger Accounting resource {res!r}: "
                        f"{obj}.{col} is not a dictionary column")
                if (obj, col) in claimed:
                    continue
                claimed.add((obj, col))
                cols.append((attr_name, col))
            if not cols:
                raise AssertionError(
                    f"Subledger Accounting resource {res!r}: no attribute maps "
                    f"a column of {obj}")
            note = ospec.get("note")
            evidence = ("w09_sla_describe_%s.json; w09_sla_metrics.json"
                        % res)
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": spec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               "(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "keyed access only")
            obj_reason = (f"REST {res} ({rows_desc}, HTTP {spec['status']}): "
                          f"{len(cols)} of its attributes name-match a column "
                          "here" + (f"; {note}" if note else ""))
            if obj not in object_routes:
                object_routes[obj] = {
                    "object_name": obj, "scope": "*", "route": "REST",
                    "reach": spec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y", "reason": obj_reason,
                    "evidence": evidence,
                }
            else:
                object_routes[obj]["reason"] += f" | also reached by {obj_reason}"

    for obj in sorted(columns):
        if obj in object_routes:
            rows.append(object_routes[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": SUBLEDGERACCOUNTING_NO_ROUTE_REASON + " | "
                          + SUBLEDGERACCOUNTING_SOAP_SURFACE,
                "evidence": ("w09_sla_describe_*.json; w09_sla_metrics.json; "
                             "soap_operations.json"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_subledgeraccounting_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Subledger Accounting now has {len(layouts)} report layouts in "
            "reports.json — author demand-family verdicts")
    return [{
        "family": SUBLEDGERACCOUNTING_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Subledger Accounting report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": SUBLEDGERACCOUNTING_ABSENCE_REASON,
    }]


# ================================================ Financials Common Module
# Window 09 (2026-12-21). Financials Common Module (chapter 8, 406 tables /
# 98 views). NEW module key `financialscommonmodule`.
#
# Measured 2026-12-21 (evidence/w09_fcm_probe.log, w09_fcm_describe_*.json,
# w09_fcm_counts.txt): the farfa 26D REST index publishes NO FCM-titled group
# (315 roots, 0 titled "Financials Common Module") — the FCM data reachable
# over REST is the intercompany LOV roots and the lease-accounting payment
# items collection plus the attribute-derivation LOVs, all of which read
# FUN_* / FLA_* chapter-8 tables.  The remaining 495 chapter-8 objects —
# FUN_WF_* workflow, FUN_ALLOC_* allocations, FUN_BAL_*, FUN_STREAM_*,
# FUN_PARALLEL_*, FUN_SENSOR_*, FUN_SEQ_*, FUN_DOCIO_*, FUN_QRTZ_* scheduler,
# FLA_LEASE_* / FLA_ASSET_* / FLA_EQP_* / FLA_LIABILITY_* — have no REST
# collection on the pod.
FINANCIALSCOMMONMODULE_REST_TARGETS: dict[str, dict] = {
    "intercompanyOrganizationsLOV": {
        "objects": {
            "FUN_INTERCO_ORGANIZATIONS": {
                "reach": "LIST",
                "rows": 14,
                "status": 200,
                "note": "14 REST rows = FUN_INTERCO_ORGANIZATIONS 14 on the "
                        "pod; Name / IntercoOrgName are the view's display "
                        "columns, LegalEntityIdentifier is LEGAL_ENTITY_ID",
                "columns": {
                    "IntercoOrgId": "INTERCO_ORG_ID",
                    "IntercoOrgName": "INTERCO_ORG_NAME",
                    "EnabledFlag": "ENABLED_FLAG",
                    "LegalEntityIdentifier": "LEGAL_ENTITY_ID",
                    "PayBuId": "PAY_BU_ID",
                    "RecBuId": "REC_BU_ID",
                },
            },
        },
    },
    "intercompanyCustomerSuppliersLOV": {
        "objects": {
            "FUN_IC_CUST_SUPP_MAP": {
                "reach": "LIST",
                "rows": 11,
                "status": 200,
                "note": "11 REST rows = FUN_IC_CUST_SUPP_MAP 11 on the pod; "
                        "SupplierId is the VENDOR_ID column and "
                        "CustomerAccountId the CUST_ACCOUNT_ID column; "
                        "CustomerName / SupplierName / SupplierNumber / "
                        "LegalEntityName / CustomerPartyName come from the "
                        "customer, supplier and legal-entity joins",
                "columns": {
                    "CustomerSupplierMapId": "CUST_SUPP_MAP_ID",
                    "LegalEntityId": "LEGAL_ENTITY_ID",
                    "CustomerAccountId": "CUST_ACCOUNT_ID",
                    "SupplierId": "VENDOR_ID",
                    "IntercompanyOrgId": "INTERCO_ORG_ID",
                },
            },
        },
    },
    "intercompanyTransactionTypesLOV": {
        "objects": {
            "FUN_TRX_TYPES_VL": {
                "reach": "LIST",
                "rows": 16,
                "status": 200,
                "note": "16 REST rows = FUN_TRX_TYPES_VL 16 on this pod (the "
                        "view is the B/TL join: TRX_TYPE_CODE and the three "
                        "flags from FUN_TRX_TYPES_B, TRX_TYPE_NAME and "
                        "DESCRIPTION from FUN_TRX_TYPES_TL)",
                "columns": {
                    "TrxTypeId": "TRX_TYPE_ID",
                    "TrxTypeName": "TRX_TYPE_NAME",
                    "EnabledFlag": "ENABLED_FLAG",
                    "MasterIntercompanyTrxFlag": "MASTER_INTERCO_TRX_FLAG",
                    "AllowInvoicingFlag": "ALLOW_INVOICING_FLAG",
                    "ManualApproveFlag": "MANUAL_APPROVE_FLAG",
                    "TrxTypeCode": "TRX_TYPE_CODE",
                    "Description": "DESCRIPTION",
                },
            },
        },
    },
    "leaseAccountingPaymentItems": {
        "objects": {
            "FLA_PAYMENT_ITEMS": {
                "reach": "LIST",
                "rows": 308,
                "status": 200,
                "note": "308 REST rows of FLA_PAYMENT_ITEMS 357 on the pod "
                        "(the collection is scoped to the 4 business units "
                        "the integration user sees: Healthcare US 140 / "
                        "Supremo US 72 / Progress US 60 / US1 36 — the 49 "
                        "invisible table rows are all Draft); "
                        "PayablesInvoiceNumber is INVOICE_NUM, "
                        "SupplierInvoiceNumber SUPPLIER_INVOICE_REF_NUMBER, "
                        "PaymentItemStatus APPROVAL_STATUS_CODE (table DRAFT "
                        "265 / APPROVED 92; REST Draft 216 / Approved 92); "
                        "PaymentType ('Base Rent' 288 / 'Common Area "
                        "Maintenance' 20) and PaymentPurpose ('Rent' 288 / "
                        "'Operating Expense' 20) are lookup LABELS — "
                        "PAYMENT_TYPE_CODE and PAYMENT_PURPOSE_CODE are blank "
                        "on all 357 table rows, so they map no column; "
                        "LeaseNumber / LeaseName / SupplierNumber / "
                        "BusinessUnitName are joins",
                "columns": {
                    "PaymentItemId": "PAYMENT_ITEM_ID",
                    "ActualAmount": "ACTUAL_AMOUNT",
                    "DueDate": "DUE_DATE",
                    "SupplierInvoiceNumber": "SUPPLIER_INVOICE_REF_NUMBER",
                    "PayablesInvoiceNumber": "INVOICE_NUM",
                    "InvoiceLineNumber": "INVOICE_LINE_NUMBER",
                    "PaymentNumber": "PAYMENT_NUMBER",
                    "PeriodName": "PERIOD_NAME",
                    "PaymentItemStatus": "APPROVAL_STATUS_CODE",
                    "AssetNumber": "ASSET_NUMBER",
                },
            },
        },
    },
    "attributeDerivationTargetAttributes": {
        "objects": {
            "FUN_ADM_TARGET_ATTRIBUTES": {
                "reach": "LIST",
                "rows": 225,
                "status": 200,
                "note": "225 REST rows = FUN_ADM_TARGET_ATTRIBUTES 225 on the "
                        "pod; EntityClassCode / EntityCode / EntityTypeCode / "
                        "TargetEntityLevel join FUN_ADM_TARGET_TABLES and "
                        "FUN_ADM_ENTITY_OBJECT_GROUPS, DatatypeCode and Name "
                        "join the attribute tables — the LOV flattens them "
                        "onto one row",
                "columns": {
                    "TargetAttributeId": "TARGET_ATTRIBUTE_ID",
                    "AttributeCode": "ATTRIBUTE_CODE",
                },
            },
        },
    },
}

FINANCIALSCOMMONMODULE_NO_ROUTE_REASON = (
    "no listable Financials Common Module REST resource maps this object (the "
    "FCM surface measured 2026-12-21 is farfa 5 roots — "
    "intercompanyOrganizationsLOV, intercompanyCustomerSuppliersLOV, "
    "intercompanyTransactionTypesLOV, leaseAccountingPaymentItems and "
    "attributeDerivationTargetAttributes, plus two empty intercompany roots "
    "and three empty attribute-derivation LOVs — while the chapter-8 "
    "dictionary is 406 tables and 98 views: the workflow (FUN_WF_*), "
    "allocation (FUN_ALLOC_*), balance (FUN_BAL_*), stream (FUN_STREAM_*), "
    "parallel, sensor, sequence, document-IO and scheduler objects and the "
    "FLA_LEASE_* / FLA_ASSET_* / FLA_EQP_* / FLA_LIABILITY_* lease-accounting "
    "tables have no REST collection on the pod)"
)

FINANCIALSCOMMONMODULE_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Financials Common Module (0 services, "
    "0 SDOs — scripts/scrape_oeswf_soap.py --module 'Financials Common "
    "Module', 2026-12-21), so SOAP is not a route for this module"
)

# The Financials prebuilt report inventory publishes NO Financials Common
# Module report layout (reports.json 342 rows: no FCM product family). One
# demand-family row records the measured absence so the coverage gate is
# never vacuous.
FINANCIALSCOMMONMODULE_ABSENCE_FAMILY = (
    "Financials Common Module (no published report layout)"
)
FINANCIALSCOMMONMODULE_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Financials "
    "Common Module report layouts (reports.json, 342 rows: 9 product "
    "families — Assets 99, Receivables 80, Payables 76, General Ledger 42, "
    "Advanced Collections 22, Cash Management 10, Payments 9, Revenue "
    "Management 3, Expenses 1 — and no Financials Common Module row). The "
    "module's demand baseline is therefore its chapter-8 object list (406 "
    "tables / 98 views); the reachable part is FUN_INTERCO_ORGANIZATIONS "
    "(14 rows), FUN_IC_CUST_SUPP_MAP (11), FUN_TRX_TYPES_VL (16), "
    "FLA_PAYMENT_ITEMS (308 REST of 357) and FUN_ADM_TARGET_ATTRIBUTES (225) "
    "while the workflow, allocation, balance, stream, parallel, sensor, "
    "sequence, document-IO and scheduler tables have no route"
)

# ── Legal Entity Configurator (chapter 15, Window 09 module 5) ─────────────
# Measured 2026-12-21 with evidence/podcurl.py + evidence/w09_lec_metrics.py.
# The farfa 26D index has NO group titled "Legal Entity Configurator" (0 of
# 315 roots, and no group title contains "Configurator"): the three
# legal-entity LOVs are the whole published surface.
LEGALENTITYCONFIGURATOR_REST_TARGETS: dict[str, dict] = {
    "legalEntitiesLOV": {
        "objects": {
            "XLE_ENTITY_PROFILES": {
                "reach": "LIST",
                "rows": 439,
                "status": 200,
                "note": "439 REST rows = XLE_ENTITY_PROFILES 439 on the pod; "
                        "Name is 383 distinct (14 names carry more than one "
                        "legal entity), LegalEntityIdentifier 439 distinct, "
                        "EffectiveTo NULL on 434 rows; LeSystemDateTime is a "
                        "system date the LOV adds and maps no column. F-171: "
                        "this root is served by the enterprisestructure "
                        "module's LegalEntity entity (same LOV) — Legal Entity "
                        "Configurator does not duplicate it",
                "columns": {
                    "LegalEntityId": "LEGAL_ENTITY_ID",
                    "Name": "NAME",
                    "LegalEntityIdentifier": "LEGAL_ENTITY_IDENTIFIER",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "PartyId": "PARTY_ID",
                },
            },
        },
    },
    "legalJurisdictionsLOV": {
        "objects": {
            "XLE_JURISDICTIONS_VL": {
                "reach": "LIST",
                "rows": 460,
                "status": 200,
                "note": "460 REST rows = XLE_JURISDICTIONS_VL 460 on the pod "
                        "(the B/TL join: NAME and JURISDICTION_CODE from "
                        "XLE_JURISDICTIONS_TL, the codes and flags from "
                        "XLE_JURISDICTIONS_B); LegislativeCategoryCode is 23 "
                        "distinct (INCOME_TAX 301, HRX_UNEMPLOYMENT 53), "
                        "IdentifyingFlag true 76 / false 384",
                "columns": {
                    "JurisdictionId": "JURISDICTION_ID",
                    "Name": "NAME",
                    "LegislativeCategoryCode": "LEGISLATIVE_CAT_CODE",
                    "GeographyId": "GEOGRAPHY_ID",
                    "IdentifyingFlag": "IDENTIFYING_FLAG",
                    "StartDate": "EFFECTIVE_FROM",
                    "EndDate": "EFFECTIVE_TO",
                    "LegalEntityRegistrationCode": "REGISTRATION_CODE_LE",
                    "LegalReportingUnitRegistrationCode":
                        "REGISTRATION_CODE_ETB",
                },
            },
        },
    },
    "legalReportingUnitsLOV": {
        "objects": {
            "XLE_ETB_PROFILES": {
                "reach": "LIST",
                "rows": 463,
                "status": 200,
                "note": "463 REST rows = XLE_ETB_PROFILES 463 on the pod "
                        "(XLE_ESTABLISHMENT_V is the same 463); "
                        "MainLegalReportingUnitFlag true 443 / false 20; the "
                        "463 rows cover all 439 legal entities "
                        "(429 entities hold 1, 5 hold 2, 2 hold 7); EndDate "
                        "is NULL on all 463 rows",
                "columns": {
                    "LegalReportingUnitId": "ESTABLISHMENT_ID",
                    "LegalReportingUnitName": "NAME",
                    "LegalEntityId": "LEGAL_ENTITY_ID",
                    "StartDate": "EFFECTIVE_FROM",
                    "EndDate": "EFFECTIVE_TO",
                    "MainLegalReportingUnitFlag": "MAIN_ESTABLISHMENT_FLAG",
                },
            },
        },
    },
}

LEGALENTITYCONFIGURATOR_NO_ROUTE_REASON = (
    "no listable Legal Entity Configurator REST resource maps this object "
    "(the LEC surface measured 2026-12-21 is farfa 3 roots — "
    "legalEntitiesLOV, legalJurisdictionsLOV and legalReportingUnitsLOV — "
    "while the chapter-15 dictionary is 22 tables and 17 views: the "
    "registration (XLE_REGISTRATIONS / XLE_REG_FUNCTIONS), association "
    "(XLE_ASSOCIATIONS / XLE_ASSOC_*), history (XLE_HISTORIES / "
    "XLE_HISTORY_COLUMNS_*), location (XLE_LOCATIONS_V), jurisdiction-"
    "function (XLE_JUR_FUNCTIONS) and status-mirror (_ suffix) objects have "
    "no REST collection on the pod)"
)

LEGALENTITYCONFIGURATOR_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Legal Entity Configurator (0 services, "
    "0 SDOs — scripts/scrape_oeswf_soap.py --module 'Legal Entity "
    "Configurator', 2026-12-21), so SOAP is not a route for this module"
)

# The Financials prebuilt report inventory publishes NO Legal Entity
# Configurator report layout (reports.json 342 rows, 9 product families).
# One demand-family row records the measured absence so the coverage gate is
# never vacuous.
LEGALENTITYCONFIGURATOR_ABSENCE_FAMILY = (
    "Legal Entity Configurator (no published report layout)"
)
LEGALENTITYCONFIGURATOR_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Legal Entity "
    "Configurator report layouts (reports.json, 342 rows: 9 product "
    "families — Assets 99, Receivables 80, Payables 76, General Ledger 42, "
    "Advanced Collections 22, Cash Management 10, Payments 9, Revenue "
    "Management 3, Expenses 1 — and no Legal Entity Configurator row). The "
    "module's demand baseline is therefore its chapter-15 object list (22 "
    "tables / 17 views); the reachable part is XLE_ENTITY_PROFILES (439 "
    "rows), XLE_JURISDICTIONS_VL (460) and XLE_ETB_PROFILES (463) while the "
    "registration, association, history, location and jurisdiction-function "
    "objects have no route"
)


def build_legalentityconfigurator_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Legal Entity Configurator: the three REST roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described: dict[str, dict] = {}
    for rec in rest_doc.get("resources", []):
        if (rec.get("module") == "Legal Entity Configurator"
                and rec.get("attributes")):
            described[rec["resource"]] = rec

    for res, spec in sorted(LEGALENTITYCONFIGURATOR_REST_TARGETS.items()):
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Legal Entity Configurator resource {res!r} has no described "
                f"attributes")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w09_lec_describe_%s.json; w09_lec_metrics.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr in rec.get("attributes", []):
                col = alias.get(attr["name"])
                if col and col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr["name"], col))
            if not cols:
                raise AssertionError(
                    f"Legal Entity Configurator resource {res!r}: no attribute "
                    f"maps a column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": LEGALENTITYCONFIGURATOR_NO_ROUTE_REASON + " | "
                          + LEGALENTITYCONFIGURATOR_SOAP_SURFACE,
                "evidence": ("w09_lec_probe_objects.txt; "
                             "w09_lec_probe_columns.txt; "
                             "w09_lec_soap_scrape.log"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_legalentityconfigurator_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Legal Entity Configurator now has {len(layouts)} report layouts "
            "in reports.json — author demand-family verdicts")
    return [{
        "family": LEGALENTITYCONFIGURATOR_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Legal Entity Configurator report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": LEGALENTITYCONFIGURATOR_ABSENCE_REASON,
    }]


# ── Joint Venture Management (chapter 14, Window 10 module 1) ────────────
# Measured 2026-12-21 with evidence/w10_jvm_probe.py (evidence/w10_jvm_probe.json).
# 42 jointVenture* farfa roots: 16 answer a row page (HTTP 200), 24 answer
# HTTP 403 (data security), and 2 (jointVentureCostCenters, jointVentureDFF)
# describe 404.  The nine roots below map a chapter-14 dictionary object.
JOINTVENTUREMANAGEMENT_REST_TARGETS: dict[str, dict] = {
    "jointVentures": {
        "objects": {
            "JV_JOINT_VENTURES_VL": {
                "reach": "LIST", "rows": 14, "status": 200,
                "note": (
                    'jointVentures (14 rows, 131 attributes) = JV_JOINT_VENTURES_VL (14 on the pod): jointVentureStatus Active 11 / Initiated 3, approvedFlag true 11 / false 3; businessUnitName US1 Business Unit 8 / Healthcare US Business Unit 4 / Supremo US Business Unit 2; currencyCode USD on all 14; inceptionDate set on 6 of 14')
                    ,
                "columns": {
                    "jointVentureId": "JOINT_VENTURE_ID",
                    "jointVentureShortName": "JOINT_VENTURE_SHORT_NAME",
                    "jointVentureDescription": "JOINT_VENTURE_DESCRIPTION",
                    "jointVentureStatus": "JOINT_VENTURE_STATUS_CODE",
                    "approvedFlag": "APPROVED_FLAG",
                    "approvedDate": "APPROVED_DATE",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "segment1Flag": "SEGMENT1_FLAG",
                    "segment2Flag": "SEGMENT2_FLAG",
                    "segment3Flag": "SEGMENT3_FLAG",
                    "segment4Flag": "SEGMENT4_FLAG",
                    "segment5Flag": "SEGMENT5_FLAG",
                    "segment6Flag": "SEGMENT6_FLAG",
                    "segment7Flag": "SEGMENT7_FLAG",
                    "segment8Flag": "SEGMENT8_FLAG",
                    "segment9Flag": "SEGMENT9_FLAG",
                    "segment10Flag": "SEGMENT10_FLAG",
                    "segment11Flag": "SEGMENT11_FLAG",
                    "segment12Flag": "SEGMENT12_FLAG",
                    "segment13Flag": "SEGMENT13_FLAG",
                    "segment14Flag": "SEGMENT14_FLAG",
                    "segment15Flag": "SEGMENT15_FLAG",
                    "segment16Flag": "SEGMENT16_FLAG",
                    "segment17Flag": "SEGMENT17_FLAG",
                    "segment18Flag": "SEGMENT18_FLAG",
                    "segment19Flag": "SEGMENT19_FLAG",
                    "segment20Flag": "SEGMENT20_FLAG",
                    "segment21Flag": "SEGMENT21_FLAG",
                    "segment22Flag": "SEGMENT22_FLAG",
                    "segment23Flag": "SEGMENT23_FLAG",
                    "segment24Flag": "SEGMENT24_FLAG",
                    "segment25Flag": "SEGMENT25_FLAG",
                    "segment26Flag": "SEGMENT26_FLAG",
                    "segment27Flag": "SEGMENT27_FLAG",
                    "segment28Flag": "SEGMENT28_FLAG",
                    "segment29Flag": "SEGMENT29_FLAG",
                    "segment30Flag": "SEGMENT30_FLAG",
                    "defaultOwnershipDefinitionName": "DEFAULT_OWNERSHIP_PERCENT_NAME",
                    "minimumARInvoiceAmount": "AR_INVOICE_MINIMUM_AMOUNT",
                    "inceptionDate": "INCEPTION_DATE",
                    "billWhenPaidFlag": "BILL_WHEN_PAID_FLAG",
                    "minimumAPInvoiceAmount": "AP_INVOICE_MINIMUM_AMOUNT",
                    "jibTemplateName": "JIB_TEMPLATE_NAME",
                    "jibOutputFormat": "JIB_REPORT_OUTPUT_FORMAT_CODE",
                    "emailAddress": "EMAIL_ADDRESS",
                    "excludeJointVentureTransactionsFlag": "EXCLUDE_JV_TRANSACTIONS_FLAG",
                    "invoiceNettingEnabledFlag": "INVOICE_NETTING_ENABLED_FLAG",
                    "invoiceNettingDocumentOption": "NETTING_DOCUMENT_OPTION_CODE",
                    "includeCostReversalFlag": "INCLUDE_COST_REVERSAL_FLAG",
                    "includeRevenueReversalFlag": "INCLUDE_REVENUE_REVERSAL_FLAG",
                    "includeRevenueInPartnerContributionsFlag": "PC_INCLUDE_REVENUE_FLAG",
                },
            },
        },
    },
    "jointVentureAccountSets": {
        "objects": {
            "JV_ACCOUNT_SETS_VL": {
                "reach": "LIST", "rows": 15, "status": 200,
                "note": (
                    'jointVentureAccountSets (15 rows, 26 attributes) = JV_ACCOUNT_SETS_VL (15 on the pod): accountSetStatus Active on all 15; the jointVenture column names the owning joint venture on 9 of 15 (FITNESSSTUDIO 4, PERMIANBASINIV 2, VCAREHEALTH 2, PECOSWOLF2BWELL 1) and is null on 6')
                    ,
                "columns": {
                    "accountSetId": "ACCOUNT_SET_ID",
                    "accountSet": "ACCOUNT_SET_NAME",
                    "accountSetDescription": "ACCOUNT_SET_DESCRIPTION",
                    "accountSetStatus": "ACCOUNT_SET_STATUS_CODE",
                    "useJointVentureLedgerFlag": "USE_JV_LEDGER_FLAG",
                    "validatePrimarySegmentValuesFlag": "VALIDATE_PRIM_SEG_VALUES_FLAG",
                    "includePrimarySegmentValuesFlag": "INCLUDE_PRIM_SEG_VALUES_FLAG",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "distributableFlag": "DISTRIBUTABLE_FLAG",
                    "distributionOnlyFlag": "DISTRIBUTION_ONLY_FLAG",
                    "billableAssetFlag": "BILLABLE_ASSET_FLAG",
                    "assignmentRuleFlag": "ASSIGNMENT_RULES_FLAG",
                    "overheadMethodFlag": "OVERHEAD_METHODS_FLAG",
                    "partnerContributionFlag": "PARTNER_CONTRIBUTIONS_FLAG",
                    "carriedInterestFlag": "CARRIED_INTEREST_FLAG",
                },
            },
        },
    },
    "jointVentureOptions": {
        "objects": {
            "JV_SYSTEM_OPTIONS": {
                "reach": "LIST", "rows": 1, "status": 200,
                "note": (
                    'jointVentureOptions (1 row, 48 attributes) = JV_SYSTEM_OPTIONS (1 on the pod): applicationId 10568, the single setup-options row (GL/SLA transaction date references, segment label FA_COST_CTR, override expenditure type Miscellaneous, carriedInterestEnabledFlag false, stakeholderReportingEnabledFlag false)')
                    ,
                "columns": {
                    "applicationId": "APPLICATION_ID",
                    "generalLedgerTransactionDateReference": "GL_TRANSACTION_DATE_FIELD",
                    "subledgerAccountingTransactionDateReference": "SLA_TRANSACTION_DATE_NAME",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "subledgerAccountingProjectIdReference": "PROJECT_ID_NAME",
                    "subledgerAccountingTaskIdReference": "TASK_ID_NAME",
                    "subledgerAccountingExpenditureTypeIdReference": "EXPENDITURE_TYPE_ID_NAME",
                    "subledgerAccountingExpenditureItemDateReference": "EXPENDITURE_ITEM_DATE_NAME",
                    "subledgerAccountingExpenditureOrganizationIdReference": "EXPENDITURE_ORG_ID_NAME",
                    "primarySegmentLabelCode": "PRIMARY_SEGMENT_LABEL_CODE",
                    "overrideTaskNumber": "OVERRIDE_TASK_NUMBER",
                    "overrideExpenditureType": "OVERRIDE_EXPENDITURE_TYPE_ID",
                    "defaultGeneralLedgerTransactionDate": "DEFAULT_GL_DATE_CODE",
                    "defaultSubledgerAccountingTransactionDate": "DEFAULT_SLA_DATE_CODE",
                    "projectAttribute": "PROJECT_ATTRIBUTE_CODE",
                    "excludeNonDistributableTransactionsFlag": "EXCLUDE_NOT_DISTRIBUTABLE_FLAG",
                    "emailSubject": "EMAIL_SUBJECT",
                    "emailBody": "EMAIL_BODY",
                    "subledgerAccountingExpenditureBusinessUnitIdReference": "EXPENDITURE_BU_ID_NAME",
                    "carriedInterestEnabledFlag": "CARRIED_INTEREST_ENABLED_FLAG",
                    "stakeholderReportingEnabledFlag": "STAKEHOLDER_RPTG_ENABLED_FLAG",
                    "overrideBurdeningExpenditureType": "OVERRIDE_BURDENING_EXP_TYPE_ID",
                },
            },
        },
    },
    "jointVentureInvoicingPartners": {
        "objects": {
            "JV_INVOICING_PARTNERS_VL": {
                "reach": "LIST", "rows": 14, "status": 200,
                "note": (
                    'jointVentureInvoicingPartners (14 rows, 32 attributes) = JV_INVOICING_PARTNERS_VL (14 on the pod)')
                    ,
                "columns": {
                    "invoicingPartnerDescription": "INVOICING_PARTNER_DESCRIPTION",
                    "invoicingPartnerId": "INVOICING_PARTNER_ID",
                    "invoicingPartnerName": "INVOICING_PARTNER_NAME",
                    "invoicingPartnerShortName": "INVOICING_PARTNER_SHORT_NAME",
                    "invoicingPartnerStatus": "INVOICING_PARTNER_STATUS_CODE",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "jibTemplateName": "JIB_TEMPLATE_NAME",
                    "jibOutputFormat": "JIB_REPORT_OUTPUT_FORMAT_CODE",
                },
            },
        },
    },
    "jointVentureOverheadMethods": {
        "objects": {
            "JV_OVERHEAD_METHODS_VL": {
                "reach": "LIST", "rows": 12, "status": 200,
                "note": (
                    'jointVentureOverheadMethods (12 rows, 41 attributes) = JV_OVERHEAD_METHODS_VL (12 on the pod)')
                    ,
                "columns": {
                    "overheadMethodId": "OVERHEAD_METHOD_ID",
                    "method": "METHOD_NAME",
                    "methodDescription": "METHOD_DESCRIPTION",
                    "methodType": "METHOD_TYPE_CODE",
                    "startDate": "EFFECTIVE_START_DATE",
                    "endDate": "EFFECTIVE_END_DATE",
                    "methodStatus": "METHOD_STATUS_CODE",
                    "basisSource": "BASIS_SOURCE_CODE",
                    "percentage": "METHOD_PERCENTAGE",
                    "segment": "SEGMENT_CODE",
                    "segmentValue": "SEGMENT_VALUE",
                    "distributionType": "DISTRIBUTION_TYPE_CODE",
                    "minimumAmount": "MINIMUM_AMOUNT",
                    "journalDescription": "JOURNAL_DESCRIPTION",
                    "account": "CODE_COMBINATION_ID",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "calendarType": "CALENDAR_TYPE_CODE",
                    "periodBasis": "PERIOD_BASIS_CODE",
                    "transactionSourceAccountSet": "SOURCE_ACCOUNT_SET_ID",
                    "transactionSourceLedger": "SOURCE_LEDGER_ID",
                    "transactionSourceAccount": "SOURCE_CODE_COMBINATION_ID",
                    "maximumAmount": "MAXIMUM_AMOUNT",
                    "slidingScaleFlag": "SLIDING_SCALE_FLAG",
                    "rate": "METHOD_RATE",
                    "adjustmentFactor": "ADJUSTMENT_FACTOR_ID",
                    "lastAdjustmentDate": "LAST_ADJUSTMENT_DATE",
                    "lastFactorValueDate": "LAST_FACTOR_VALUE_DATE",
                    "lastFactorValuePercentage": "LAST_FACTOR_VALUE_PERCENTAGE",
                    "fixedAmount": "FIXED_AMOUNT",
                },
            },
        },
    },
    "jointVentureMeasureTypes": {
        "objects": {
            "JV_MEASURE_TYPES_VL": {
                "reach": "LIST", "rows": 6, "status": 200,
                "note": (
                    'jointVentureMeasureTypes (6 rows, 12 attributes) = JV_MEASURE_TYPES_VL (6 on the pod)')
                    ,
                "columns": {
                    "measureTypeId": "MEASURE_TYPE_ID",
                    "measureType": "MEASURE_TYPE_NAME",
                    "measureTypeDescription": "MEASURE_TYPE_DESCRIPTION",
                    "unitOfMeasure": "UNIT_OF_MEASURE_CODE",
                    "measureValueType": "MEASURE_VALUE_TYPE_CODE",
                    "includePrimarySegmentFlag": "INCLUDE_PRIMARY_SEGMENT_FLAG",
                    "includeReferenceFlag": "INCLUDE_REFERENCE_FLAG",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                },
            },
        },
    },
    "jointVentureAssignmentRules": {
        "objects": {
            "JV_ASSIGNMENT_RULES_VL": {
                "reach": "LIST", "rows": 5, "status": 200,
                "note": (
                    'jointVentureAssignmentRules (5 rows, 20 attributes) = JV_ASSIGNMENT_RULES_VL (5 on the pod)')
                    ,
                "columns": {
                    "assignmentRuleId": "ASSIGNMENT_RULE_ID",
                    "assignmentRule": "ASSIGNMENT_RULE_NAME",
                    "assignmentRuleDescription": "ASSIGNMENT_RULE_DESCRIPTION",
                    "startDate": "START_DATE",
                    "endDate": "END_DATE",
                    "status": "ASSIGNMENT_RULE_STATUS_CODE",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                    "sequenceNumber": "SEQUENCE_NUMBER",
                },
            },
        },
    },
    "jointVenturePeriodicAdjustmentFactors": {
        "objects": {
            "JV_PERIODIC_ADJ_FACTORS_VL": {
                "reach": "LIST", "rows": 1, "status": 200,
                "note": (
                    'jointVenturePeriodicAdjustmentFactors (1 row, 10 attributes) = JV_PERIODIC_ADJ_FACTORS_VL (1 on the pod)')
                    ,
                "columns": {
                    "factorId": "FACTOR_ID",
                    "factor": "FACTOR_NAME",
                    "factorDescription": "FACTOR_DESCRIPTION",
                    "factorStatus": "FACTOR_STATUS_CODE",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                },
            },
        },
    },
    "jointVentureProjectSets": {
        "objects": {
            "JV_PROJECT_SETS_VL": {
                "reach": "LIST", "rows": 0, "status": 200,
                "note": (
                    'jointVentureProjectSets (0 rows, 12 attributes) = JV_PROJECT_SETS_VL (0 on the pod): the resource exists and describes 200, the pod holds no project set rows')
                    ,
                "columns": {
                    "projectSetId": "PROJECT_SET_ID",
                    "projectSet": "PROJECT_SET_NAME",
                    "description": "PROJECT_SET_DESCRIPTION",
                    "status": "PROJECT_SET_STATUS_CODE",
                    "createdBy": "CREATED_BY",
                    "creationDate": "CREATION_DATE",
                    "lastUpdatedBy": "LAST_UPDATED_BY",
                    "lastUpdateDate": "LAST_UPDATE_DATE",
                },
            },
        },
    },
}

JOINTVENTUREMANAGEMENT_NO_ROUTE_REASON = (
    "no listable Joint Venture Management REST resource maps this object "
    "(the JVM surface measured 2026-12-21 is farfa 42 jointVenture* roots "
    "over a chapter-14 dictionary of 98 tables and 47 views: 16 roots answer "
    "rows (HTTP 200), 24 answer HTTP 403 and 2 describe 404, and only the "
    "nine roots recorded REST LIST rows here map a dictionary object; the "
    "distributions, contributions, transactions, GL/SLA, overhead, "
    "operational-measure and internal-transfer objects have no readable "
    "REST collection on the pod)"
)

JOINTVENTUREMANAGEMENT_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Joint Venture Management (0 "
    "services, 0 SDOs — scripts/scrape_oeswf_soap.py --module 'Joint "
    "Venture Management', 2026-12-21), so SOAP is not a route for this "
    "module"
)

# The Financials prebuilt report inventory publishes NO Joint Venture
# Management report layout (reports.json 342 rows, 9 product families).
# One demand-family row records the measured absence so the coverage gate
# is never vacuous.
JOINTVENTUREMANAGEMENT_ABSENCE_FAMILY = (
    "Joint Venture Management (no published report layout)"
)
JOINTVENTUREMANAGEMENT_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Joint "
    "Venture Management report layouts (reports.json, 342 rows: 9 product "
    "families — Assets 99, Receivables 80, Payables 76, General Ledger 42, "
    "Advanced Collections 22, Cash Management 10, Payments 9, Revenue "
    "Management 3, Expenses 1 — and no Joint Venture Management row). The "
    "module's demand baseline is therefore its chapter-14 object list (98 "
    "tables / 47 views); the reachable part is jointVentures (14 rows), "
    "jointVentureAccountSets (15) and jointVentureOptions (1) plus six "
    "further live 200 roots, while 24 roots answer HTTP 403 and the 403 "
    "distributions / contributions / transactions family has no readable "
    "collection on the pod"
)


def build_jointventuremanagement_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Joint Venture Management: the nine live roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    for res, spec in sorted(JOINTVENTUREMANAGEMENT_REST_TARGETS.items()):
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w10_jvm_describe_%s.json; w10_jvm_probe.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr_name, col in sorted(alias.items()):
                if col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr_name, col))
            if not cols:
                raise AssertionError(
                    f"Joint Venture Management resource {res!r}: no attribute "
                    f"maps a column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": JOINTVENTUREMANAGEMENT_NO_ROUTE_REASON + " | "
                          + JOINTVENTUREMANAGEMENT_SOAP_SURFACE,
                "evidence": ("w10_jvm_probe.json; w10_jvm_soap_scrape.log"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_jointventuremanagement_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Joint Venture Management now has {len(layouts)} report layouts "
            "in reports.json — author demand-family verdicts")
    return [{
        "family": JOINTVENTUREMANAGEMENT_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Joint Venture Management report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": JOINTVENTUREMANAGEMENT_ABSENCE_REASON,
    }]


# Window 10 (2026-12-21), Tax (chapter 23).  The 26D farfa index names 27
# tax-named roots; 19 are Tax-owned (evidence/w10_tax_probe.json, measured
# 2026-12-21 — all 19 /describe HTTP 200, 17 answer a row page, 1 answers
# rows 0 (taxPayerIdentifiers, VISIBLE-0) and 1 answers HTTP 500
# (taxPartnerRegistrations)).  The other 8 roots are Payables-owned and NOT
# part of this module's surface: payablesIncomeTaxRegions/LOV,
# payablesIncomeTaxTypes/LOV, payablesTaxReportingEntities/LOV,
# withholdingTaxLines, withholdingTaxGroupsLOV.
#
# Eight of the 19 Tax-owned roots map a chapter-23 dictionary object below;
# the eleven others are recorded in the NONE reason and the dossier.
TAX_REST_TARGETS: dict[str, dict] = {
    "taxRegimesLOV": {
        "objects": {
            "ZX_REGIMES_B": {
                "reach": "LIST", "rows": 70, "status": 200,
                "note": (
                    'taxRegimesLOV (70 rows, 12 attributes) = ZX_REGIMES_B (70 '
                    'on the pod): 70 distinct TaxRegimeCode, 31 CountryCode '
                    '(US 14 / CA 6 / IT 4 / AU 4 / GB 4); ValidationLevel '
                    'ERROR 2 / WARNING 1 / null 67; ValidationType ORA_SE_VAT '
                    '1 / ORA_IN_GST 1 / ORA_IN_TAN 1; UseTaxReportConfigFlag '
                    'true 11; RegnNumberSameAsLeFlag true 4; EffectiveFrom '
                    '1951 (21) / 2000 (10) / 2026 (5); EffectiveTo null on '
                    '69 of 70'),
                "columns": {
                    "TaxRegimeId": "TAX_REGIME_ID",
                    "TaxRegimeCode": "TAX_REGIME_CODE",
                    "CountryCode": "COUNTRY_CODE",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "ValidationLevel": "VALIDATION_LEVEL",
                    "ValidationType": "VALIDATION_TYPE",
                    "UniquenessValidationLevel":
                        "UNIQUENESS_VALIDATION_LEVEL",
                    "UseTaxReportConfigFlag": "USE_TAX_REPORT_CONFIG_FLAG",
                    "RegnNumberSameAsLeFlag": "REGN_NUM_SAME_AS_LE_FLAG",
                },
            },
            "ZX_REGIMES_TL": {
                "reach": "LIST", "rows": 70, "status": 200,
                "note": ("TaxRegimeName is the _TL translation column "
                         "(70 name rows, one per regime; taxonomy and "
                         "validation columns are on ZX_REGIMES_B)"),
                "columns": {
                    "TaxRegimeName": "TAX_REGIME_NAME",
                },
            },
        },
    },
    "taxRatesLOV": {
        "objects": {
            "ZX_RATES_B": {
                "reach": "LIST", "rows": 5000, "status": 200,
                "note": (
                    'taxRatesLOV (5,000 rows reported total, 15 attributes, '
                    'read in TaxRateId order 100000000317635..100000000322792 '
                    '— the unfiltered collection is the US SALES AND USE TAX '
                    'set) = ZX_RATES_B (39,201 rows on the pod, measured '
                    '2026-12-21): TaxRateCode STD 1,925 / STD-RENTAL 1,818 / '
                    'Tax CITY 3,123 / COUNTY '
                    '1,835 / STATE 42; 4,107 distinct TaxJurisdictionCode; '
                    '132 distinct PercentageRate; QuantityRate and Description '
                    'null on all 5,000; EffectiveTo null on 3,888. The window '
                    'is ordering-dependent (the unordered first 5,000 shows '
                    'STD 2,272 / STD-RENTAL 1,507 / STD-USE 1,221 and 1,866 '
                    'jurisdictions). A server-side q filter selects other '
                    'regimes (q=TaxRegimeCode=GB VAT TAX -> 19 rows, FR VAT '
                    'TAX -> 19) — so the LOV is reachable beyond the default '
                    'set'),
                "columns": {
                    "TaxRateId": "TAX_RATE_ID",
                    "TaxRateCode": "TAX_RATE_CODE",
                    "TaxRegimeCode": "TAX_REGIME_CODE",
                    "Tax": "TAX",
                    "TaxStatusCode": "TAX_STATUS_CODE",
                    "TaxJurisdictionCode": "TAX_JURISDICTION_CODE",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "PercentageRate": "PERCENTAGE_RATE",
                    "QuantityRate": "QUANTITY_RATE",
                    "RateTypeCode": "RATE_TYPE_CODE",
                    "RecoveryTypeCode": "RECOVERY_TYPE_CODE",
                    "Description": "DESCRIPTION",
                },
            },
            "ZX_RATES_TL": {
                "reach": "LIST", "rows": 5000, "status": 200,
                "note": ("TaxRateName is the _TL translation column (one name "
                         "row per rate; the rate value and jurisdiction "
                         "columns are on ZX_RATES_B)"),
                "columns": {
                    "TaxRateName": "TAX_RATE_NAME",
                },
            },
        },
    },
    "taxExemptions": {
        "objects": {
            "ZX_EXEMPTIONS": {
                "reach": "LIST", "rows": 22, "status": 200,
                "note": (
                    'taxExemptions (22 rows, 58 attributes) = ZX_EXEMPTIONS '
                    '(22 on the pod): PartyTypeCode THIRD_PARTY_SITE 19 / '
                    'THIRD_PARTY 3; TaxRegimeCode GB VAT TAX 8 / FR VAT TAX 8 '
                    '/ US SALES AND USE TAX 5 / CN VAT TAX 1; ExemptionTypeCode '
                    'SPECIAL_RATE 21 / DISCOUNT 1; ExemptionStatusCode '
                    'PRIMARY on all 22; ExemptReasonCode Education 17 / '
                    'Research 4 / Resale 1; ContentOwner UK Business Unit 8 / '
                    'France Business Unit 8 / US1 Business Unit 4 / China '
                    'Business Unit 1 / US1 Legal Entity 1; Country United '
                    'Kingdom 8 / France 8 / United States 5 / China 1; '
                    'RateModifier 0 on 21, 100 on 1; EffectiveTo null on 10 '
                    'of 22; ExemptCertificateNumber and LimitAmount are null '
                    'on all 22'),
                "columns": {
                    "TaxExemptionId": "TAX_EXEMPTION_ID",
                    "ExemptionTypeCode": "EXEMPTION_TYPE_CODE",
                    "ExemptionStatusCode": "EXEMPTION_STATUS_CODE",
                    "TaxRegimeCode": "TAX_REGIME_CODE",
                    "Tax": "TAX",
                    "TaxRateCode": "TAX_RATE_CODE",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "ExemptCertificateNumber": "EXEMPT_CERTIFICATE_NUMBER",
                    "ExemptReasonCode": "EXEMPT_REASON_CODE",
                    "RateModifier": "RATE_MODIFIER",
                    "ContentOwnerId": "CONTENT_OWNER_ID",
                    "PartyTaxProfileId": "PARTY_TAX_PROFILE_ID",
                    "ApplyToLowerLevelsFlag": "APPLY_TO_LOWER_LEVELS_FLAG",
                    "LimitAmount": "LIMIT_AMOUNT",
                    "RecordingDate": "RECORDING_DATE",
                    "IssueDate": "ISSUE_DATE",
                    "RecordTypeCode": "RECORD_TYPE_CODE",
                    "CustomChargeFlag": "CUSTOM_CHARGE_FLAG",
                    "SuspendFromDate": "SUSPEND_FROM_DATE",
                    "SuspendToDate": "SUSPEND_TO_DATE",
                    "ClauseReference": "CLAUSE_REFERENCE",
                    "PrintFlag": "PRINT_FLAG",
                    "IssueFlag": "ISSUE_FLAG",
                    "TaxJurisdictionId": "TAX_JURISDICTION_ID",
                    "DetFactorTemplCode": "DET_FACTOR_TEMPL_CODE",
                    "CustomerAccountId": "CUST_ACCOUNT_ID",
                    "SiteUseId": "SITE_USE_ID",
                    "InventoryOrgId": "INVENTORY_ORG_ID",
                    "ProductId": "PRODUCT_ID",
                },
            },
        },
    },
    "partyTaxProfiles": {
        "objects": {
            "ZX_PARTY_TAX_PROFILE": {
                "reach": "LIST", "rows": 501, "status": 200,
                "note": (
                    'partyTaxProfiles (2,034 rows reported total, 26 '
                    'attributes, read in PartyTaxProfileId order, id -99 '
                    'first) = ZX_PARTY_TAX_PROFILE (2,034 on the pod): the '
                    'offset paging ceiling gives the first 500 rows (offset '
                    '500 returns 1 row, offset 501 returns 0 — the F-165 '
                    'shape); over those 500 the PartyTypeCode split is '
                    'THIRD_PARTY 371 / THIRD_PARTY_SITE 44 / '
                    'LEGAL_ESTABLISHMENT 32 / FIRST_PARTY 26 / OU 23; '
                    'SupplierFlag true 35 / false 33 / null 433; CustomerFlag '
                    'true 10 / false 59 / null 432; SiteFlag true 44 / false '
                    '37 / null 420; CountryCode null 467 / US 20 / FR 7 / CN '
                    '7; RoundingLevelCode HEADER 47 / null 454; '
                    'RoundingRuleCode NEAREST 35 / UP 12 / null 454; '
                    'ProcessForApplicabilityFlag true 64 / false 3 / null 434; '
                    'AllowOffsetTaxFlag true 2 / false 65 / null 434; '
                    'InclusiveTaxFlag false 36 / null 465; RegistrationTypeCode '
                    'VAT 2 / OTHERS 1 / null 498; PartyName and PartyNumber '
                    'blank on 86 of the 500. The window is ordering-dependent '
                    '(the unordered first 500 shows THIRD_PARTY_SITE 140 / '
                    'THIRD_PARTY 93 / LEGAL_ESTABLISHMENT 84 and SupplierFlag '
                    'true 122). taxAuthorityProfiles is the SAME table '
                    'filtered PARTY_TYPE_CODE = TAX_AUTHORITY (39 rows: '
                    'AuthorityType "Collecting and reporting" on all 39, '
                    'PartyName Legal Authority 31) and maps no second object '
                    'here'),
                "columns": {
                    "PartyTaxProfileId": "PARTY_TAX_PROFILE_ID",
                    "PartyTypeCode": "PARTY_TYPE_CODE",
                    "PartyId": "PARTY_ID",
                    "CountryCode": "COUNTRY_CODE",
                    "CustomerFlag": "CUSTOMER_FLAG",
                    "SupplierFlag": "SUPPLIER_FLAG",
                    "SiteFlag": "SITE_FLAG",
                    "ProcessForApplicabilityFlag":
                        "PROCESS_FOR_APPLICABILITY_FLAG",
                    "RoundingLevelCode": "ROUNDING_LEVEL_CODE",
                    "RoundingRuleCode": "ROUNDING_RULE_CODE",
                    "InclusiveTaxFlag": "INCLUSIVE_TAX_FLAG",
                    "AllowOffsetTaxFlag": "ALLOW_OFFSET_TAX_FLAG",
                    "TaxClassificationCode": "TAX_CLASSIFICATION_CODE",
                    "RegistrationTypeCode": "REGISTRATION_TYPE_CODE",
                    "EffectiveFromUseLe": "EFFECTIVE_FROM_USE_LE",
                    "WhtDateBasis": "WHT_DATE_BASIS",
                    "WhtRoundingLevelCode": "WHT_ROUNDING_LEVEL_CODE",
                    "WhtRoundingRuleCode": "WHT_ROUNDING_RULE_CODE",
                    "AllowZeroAmountWhtInvoiceFlag":
                        "ALLOW_ZERO_AMT_WHT_INV_FLAG",
                    "UseLeAsSubscriberFlag": "USE_LE_AS_SUBSCRIBER_FLAG",
                    "RepresentativeRegistrationNumber":
                        "REP_REGISTRATION_NUMBER",
                    "TaxGrossNetFlagCode": "TAX_GROSS_NET_FLAG",
                },
            },
        },
    },
    "taxRegistrations": {
        "objects": {
            "ZX_REGISTRATIONS": {
                "reach": "LIST", "rows": 240, "status": 200,
                "note": (
                    'taxRegistrations (240 rows, 45 attributes) = '
                    'ZX_REGISTRATIONS (240 on the pod). F-171 shape: the '
                    'supplier module already serves this root as its '
                    'TaxRegistration entity, so the Tax module does NOT '
                    'duplicate that entity; the route row records the chapter-'
                    '23 object mapping only'),
                "columns": {
                    "RegistrationId": "REGISTRATION_ID",
                    "RegistrationNumber": "REGISTRATION_NUMBER",
                    "RegistrationTypeCode": "REGISTRATION_TYPE_CODE",
                    "RegistrationStatusCode": "REGISTRATION_STATUS_CODE",
                    "RegistrationReasonCode": "REGISTRATION_REASON_CODE",
                    "RegistrationSourceCode": "REGISTRATION_SOURCE_CODE",
                    "TaxRegimeCode": "TAX_REGIME_CODE",
                    "Tax": "TAX",
                    "TaxJurisdictionCode": "TAX_JURISDICTION_CODE",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "DefaultRegistrationFlag": "DEFAULT_REGISTRATION_FLAG",
                    "InclusiveTaxFlag": "INCLUSIVE_TAX_FLAG",
                    "TaxClassificationCode": "TAX_CLASSIFICATION_CODE",
                    "PartyTaxProfileId": "PARTY_TAX_PROFILE_ID",
                    "TaxPointBasis": "TAX_POINT_BASIS",
                    "ValidationType": "VALIDATION_TYPE",
                    "ValidationLevel": "VALIDATION_LEVEL",
                    "ValidationRule": "VALIDATION_RULE",
                    "UniquenessValidationLevel": "UNIQUENESS_VALIDATION_LEVEL",
                    "RoundingLevelCode": "ROUNDING_LEVEL_CODE",
                    "RoundingRuleCode": "ROUNDING_RULE_CODE",
                    "BankAccountNumber": "BANK_ACCOUNT_NUM",
                    "BankId": "BANK_ID",
                    "BankBranchId": "BANK_BRANCH_ID",
                    "TaxAuthorityId": "TAX_AUTHORITY_ID",
                    "CollTaxAuthorityId": "COLL_TAX_AUTHORITY_ID",
                    "LegalLocationId": "LEGAL_LOCATION_ID",
                    "RepresentativePartyTaxName": "REP_PARTY_TAX_NAME",
                },
            },
        },
    },
    "transactionTaxLines": {
        "objects": {
            "ZX_LINES": {
                "reach": "LIST", "rows": 1894693, "status": 200,
                "note": (
                    'transactionTaxLines (1,894,693 rows reported total, 49 '
                    'attributes) = ZX_LINES (1,894,693 on the pod). NEVER '
                    'list unfiltered: the collection is the whole tax-line '
                    'register and must be queried by key (TaxLineId) or a '
                    'narrow filter. F-171 shape: the payables module already '
                    'serves this root as its APTaxLine entity, so the Tax '
                    'module does NOT duplicate that entity; the route row '
                    'records the chapter-23 object mapping only'),
                "columns": {
                    "TaxLineId": "TAX_LINE_ID",
                    "TrxId": "TRX_ID",
                    "TrxLineId": "TRX_LINE_ID",
                    "TrxLineNumber": "TRX_LINE_NUMBER",
                    "TaxLineNumber": "TAX_LINE_NUMBER",
                    "TaxRateId": "TAX_RATE_ID",
                    "TaxRateCode": "TAX_RATE_CODE",
                    "TaxRate": "TAX_RATE",
                    "TaxRateType": "TAX_RATE_TYPE",
                    "TaxRegimeCode": "TAX_REGIME_CODE",
                    "TaxRegimeId": "TAX_REGIME_ID",
                    "Tax": "TAX",
                    "TaxId": "TAX_ID",
                    "TaxJurisdictionCode": "TAX_JURISDICTION_CODE",
                    "TaxJurisdictionId": "TAX_JURISDICTION_ID",
                    "TaxStatusCode": "TAX_STATUS_CODE",
                    "TaxStatusId": "TAX_STATUS_ID",
                    "EntityCode": "ENTITY_CODE",
                    "EventClassCode": "EVENT_CLASS_CODE",
                    "TrxLevelType": "TRX_LEVEL_TYPE",
                    "InternalOrganizationId": "INTERNAL_ORGANIZATION_ID",
                    "ApplicationId": "APPLICATION_ID",
                    "TrxNumber": "TRX_NUMBER",
                    "SummaryTaxLineId": "SUMMARY_TAX_LINE_ID",
                    "ContentOwnerId": "CONTENT_OWNER_ID",
                    "TaxAmount": "TAX_AMT",
                    "TaxableAmount": "TAXABLE_AMT",
                    "UnroundedTaxAmount": "UNROUNDED_TAX_AMT",
                    "UnroundedTaxableAmount": "UNROUNDED_TAXABLE_AMT",
                    "LineAmount": "LINE_AMT",
                    "RecoverableTaxAmount": "REC_TAX_AMT",
                    "NonrecoverableTaxAmount": "NREC_TAX_AMT",
                    "Cancelled": "CANCEL_FLAG",
                    "TaxAmountIncluded": "TAX_AMT_INCLUDED_FLAG",
                    "SelfAssessed": "SELF_ASSESSED_FLAG",
                    "TaxOnlyLine": "TAX_ONLY_LINE_FLAG",
                    "TaxPointBasis": "TAX_POINT_BASIS",
                    "TaxPointDate": "TAX_POINT_DATE",
                    "TaxDate": "TAX_DATE",
                    "TaxDetermineDate": "TAX_DETERMINE_DATE",
                    "PlaceOfSupplyTypeCode": "PLACE_OF_SUPPLY_TYPE_CODE",
                    "ExemptCertificateNumber": "EXEMPT_CERTIFICATE_NUMBER",
                    "WhtGroupId": "WHT_GROUP_ID",
                },
            },
        },
    },
    "taxProductCategories": {
        "objects": {
            "ZX_FC_CODES_B": {
                "reach": "LIST", "rows": 21, "status": 200,
                "note": (
                    'taxProductCategories (21 rows, 14 attributes) = '
                    'ZX_FC_CODES_B filtered CLASSIFICATION_TYPE_CODE = '
                    'PRODUCT_CATEGORY (21 of the 409 rows on the pod, '
                    'measured 2026-12-21): ClassificationCode/Name, '
                    'CountryCode (CN / IN), EffectiveFrom, ConcatClassifCode'),
                "columns": {
                    "ClassificationId": "CLASSIFICATION_ID",
                    "ClassificationCode": "CLASSIFICATION_CODE",
                    "ClassificationTypeCode": "CLASSIFICATION_TYPE_CODE",
                    "CountryCode": "COUNTRY_CODE",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "CreatedBy": "CREATED_BY",
                    "CreationDate": "CREATION_DATE",
                    "LastUpdateDate": "LAST_UPDATE_DATE",
                    "LastUpdateLogin": "LAST_UPDATE_LOGIN",
                    "LastUpdatedBy": "LAST_UPDATED_BY",
                },
            },
        },
    },
    "taxPayerIdentifiers": {
        "objects": {
            "ZX_PARTY_TAXPAYER_IDNTFS": {
                "reach": "LIST", "rows": 0, "status": 200,
                "note": (
                    'taxPayerIdentifiers (0 rows, 24 attributes) = '
                    'ZX_PARTY_TAXPAYER_IDNTFS (0 on the pod): VISIBLE-0 — the '
                    'resource is described and the collection answers HTTP '
                    '200 with zero rows'),
                "columns": {
                    "PartyTaxpayerIdntfsId": "PARTY_TAXPAYER_IDNTFS_ID",
                    "TaxPayerNumber": "TAX_PAYER_NUMBER",
                    "ValidationDigit": "VALIDATION_DIGIT",
                    "EffectiveFrom": "EFFECTIVE_FROM",
                    "EffectiveTo": "EFFECTIVE_TO",
                    "ReportingTypeCode": "REPORTING_TYPE_CODE",
                    "CountryCode": "COUNTRY_CODE",
                    "EntityId": "ENTITY_ID",
                },
            },
        },
    },
}

TAX_NO_ROUTE_REASON = (
    "no listable Tax REST resource maps this object (the Tax surface "
    "measured 2026-12-21 is farfa 19 Tax-owned roots over a chapter-23 "
    "dictionary of 193 tables and 23 views: 17 roots answer rows (HTTP 200), "
    "1 answers 0 rows (taxPayerIdentifiers, VISIBLE-0) and 1 answers HTTP "
    "500 (taxPartnerRegistrations); the eight mapping roots recorded REST "
    "LIST rows here cover ten chapter-23 objects, and the other 206 objects "
    "are the setup, content, interface-staging and withholding tables with "
    "no readable REST collection on the pod)"
)

TAX_SOAP_SURFACE = (
    "oeswf publishes 3 Tax SOAP services (Tax Calculation Service "
    "TaxableTransactionService, Tax Content Management Service "
    "PartnerTaxProfileService, Tax Partner Service TaxPartnerService) and 4 "
    "SDOs (scripts/scrape_oeswf_soap.py --module 'Tax', 2026-12-21), but no "
    "SOAP operation is a collection read that a dictionary object row can "
    "route to in this build — SOAP is recorded as a surface note, not a "
    "route"
)

# The Financials prebuilt report inventory publishes NO Tax report layout
# (reports.json 342 rows, 9 product families).  One demand-family row records
# the measured absence so the coverage gate is never vacuous.
TAX_ABSENCE_FAMILY = "Tax (no published report layout)"
TAX_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Tax report "
    "layouts (reports.json, 342 rows: 9 product families — Assets 99, "
    "Receivables 80, Payables 76, General Ledger 42, Advanced Collections 22, "
    "Cash Management 10, Payments 9, Revenue Management 3, Expenses 1 — and "
    "no Tax row). The module's demand baseline is therefore its chapter-23 "
    "object list (193 tables / 23 views); the reachable part is the five "
    "entities' roots — taxRegimesLOV (70 rows), taxRatesLOV (5,000), "
    "taxExemptions (22), taxAuthorityProfiles (39) and partyTaxProfiles "
    "(2,034, paged to the first 500) — while transactionTaxLines "
    "(1,894,693) is never listed unfiltered and 11 further Tax-owned roots "
    "answer rows against no modelled entity of their own"
)


def build_tax_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Tax: the eight mapping roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    for res, spec in sorted(TAX_REST_TARGETS.items()):
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w10_tax_describe_%s.json; w10_tax_probe.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr_name, col in sorted(alias.items()):
                if col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr_name, col))
            if not cols:
                raise AssertionError(
                    f"Tax resource {res!r}: no attribute maps a column of "
                    f"{obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": TAX_NO_ROUTE_REASON + " | " + TAX_SOAP_SURFACE,
                "evidence": ("w10_tax_probe.json; w10_tax_soap_scrape.log"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_tax_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Tax now has {len(layouts)} report layouts in reports.json — "
            "author demand-family verdicts")
    return [{
        "family": TAX_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Tax report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": TAX_ABSENCE_REASON,
    }]


# Window 10 continued (2026-12-21), Budgetary Control (chapter 5).  The 26D
# farfa index publishes SIX budgetary-control roots (evidence/w11_bc_probe.json,
# measured 2026-12-21; all six /describe HTTP 200):
#
#   * controlBudgetsLOV        277 rows, 11 attrs  = XCC_CONTROL_BUDGETS (277)
#   * controlBudgetPeriodsLOV  2,324 rows, 8 attrs = XCC_CB_PERIOD_STATUSES (2,324)
#   * budgetaryControlResults                     = XCC_BC_RESULTS - HTTP 400
#     ("A finder is required to execute this operation ... resultsFinder"
#     with mandatory SourceHeaderId1, TransactionTypeCode, DraftFlag)
#   * budgetaryControlResultsBudgetImpacts        - HTTP 400 (same finder)
#   * budgetaryControlResultsBudgetTransactions   - HTTP 400 (data access to
#     the control budgets is denied)
#   * budgetaryControlBudgetTransactions          - "the action get is not
#     enabled" (POST-only: creates budget entries)
#
# So the two listable roots are the two LOVs, and both map dictionary objects.
BUDGETARYCONTROL_REST_TARGETS: dict[str, dict] = {
    "controlBudgetsLOV": {
        "objects": {
            "XCC_CONTROL_BUDGETS": {
                "reach": "LIST", "rows": 277, "status": 200,
                "note": (
                    'controlBudgetsLOV (277 rows, 11 attributes) = '
                    'XCC_CONTROL_BUDGETS (277 on the pod): ControlBudgetId and '
                    'Name are 277 distinct; ControlLevelCode ADVISORY 94 / '
                    'TRACK 92 / ABSOLUTE 88 / NONE 3; StatusCode IN_USE 242 / '
                    'PERMANENTLY_CLOSED 19 / CLOSED 15 / NOT_READY_FOR_USE 1; '
                    'SourceBudgetType XCC 134 / PPM 104 / OTHER 36 / HYPERION '
                    '1 / EPM_CLOUD 1 / NOBUDGET 1; LedgerId 18 distinct '
                    '(300000075887689 113, 300000094024319 95); ProjectId set '
                    'on 233 rows; AwardId set on 124; FromPeriod 55 distinct '
                    'and ToPeriod 58 distinct'),
                "columns": {
                    "ControlBudgetId": "CONTROL_BUDGET_ID",
                    "Name": "NAME",
                    "ControlLevelCode": "CONTROL_LEVEL_CODE",
                    "StatusCode": "STATUS_CODE",
                    "SourceBudgetType": "SOURCE_BUDGET_SYSTEM_CODE",
                    "SourceBudgetName": "SOURCE_BUDGET",
                    "FromPeriod": "START_PERIOD_NAME",
                    "ToPeriod": "END_PERIOD_NAME",
                    "LedgerId": "LEDGER_ID",
                    "ProjectId": "PROJECT_ID",
                    "AwardId": "PJC_CONTRACT_ID",
                },
            },
        },
    },
    "controlBudgetPeriodsLOV": {
        "objects": {
            "XCC_CB_PERIOD_STATUSES": {
                "reach": "LIST", "rows": 2324, "status": 200,
                "note": (
                    'controlBudgetPeriodsLOV (2,324 rows, 8 attributes) = '
                    'XCC_CB_PERIOD_STATUSES (2,324 on the pod): 276 distinct '
                    'ControlBudgetId; PeriodName 560 distinct; '
                    'BudgetPeriodStatus OPEN 1,630 / NEVER_OPENED 507 / CLOSED '
                    '96 / AVAILABLE_FOR_BUDGETING 91; BudgetYear 27 distinct '
                    '(1: 278, 2026: 223, 2025: 188); PeriodNumber 13 distinct; '
                    '2,317 distinct BudgetPeriodStatusId; StartDate 201 / '
                    'EndDate 210 distinct. The status distribution is measured '
                    'two ways that agree (F-183): one full walk of the 2,324 '
                    'rows (2,324 distinct keys) and a q=BudgetPeriodStatus '
                    'walk per status (OPEN 1,630 / NEVER_OPENED 507 / CLOSED '
                    '96 / AVAILABLE_FOR_BUDGETING 91)'),
                "columns": {
                    "BudgetPeriodStatusId": "PERIOD_STATUS_ID",
                    "ControlBudgetId": "CONTROL_BUDGET_ID",
                    "PeriodName": "PERIOD_NAME",
                    "PeriodNumber": "PERIOD_NUM",
                    "BudgetYear": "PERIOD_YEAR",
                    "StartDate": "START_DATE",
                    "EndDate": "END_DATE",
                    "BudgetPeriodStatus": "STATUS_CODE",
                },
            },
        },
    },
}

BUDGETARYCONTROL_NO_ROUTE_REASON = (
    "no listable Budgetary Control REST resource maps this object (the "
    "Budgetary Control surface measured 2026-12-21 is farfa 6 roots over a "
    "chapter-5 dictionary of 119 tables and 11 views: controlBudgetsLOV (277) "
    "and controlBudgetPeriodsLOV (2,324) answer rows and map XCC_CONTROL_BUDGETS "
    "/ XCC_CB_PERIOD_STATUSES; budgetaryControlResults and "
    "budgetaryControlResultsBudgetImpacts answer HTTP 400 'A finder is "
    "required ... resultsFinder' (mandatory SourceHeaderId1, "
    "TransactionTypeCode, DraftFlag); budgetaryControlResultsBudgetTransactions "
    "answers HTTP 400 'You don't have data access to the control budgets'; "
    "budgetaryControlBudgetTransactions answers 'the action get is not "
    "enabled' (POST-only). The balances / budget-entry / adjustment objects "
    "have no readable REST collection on the pod)"
)

BUDGETARYCONTROL_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Budgetary Control (0 services, 0 SDOs — "
    "scripts/scrape_oeswf_soap.py --module 'Budgetary Control', 2026-12-21), "
    "so SOAP is not a route for this module"
)

# The Financials prebuilt report inventory publishes NO Budgetary Control
# report layout (reports.json 342 rows, 9 product families).  One demand-family
# row records the measured absence so the coverage gate is never vacuous.
BUDGETARYCONTROL_ABSENCE_FAMILY = (
    "Budgetary Control (no published report layout)"
)
BUDGETARYCONTROL_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Budgetary "
    "Control report layouts (reports.json, 342 rows: 9 product families — "
    "Assets 99, Receivables 80, Payables 76, General Ledger 42, Advanced "
    "Collections 22, Cash Management 10, Payments 9, Revenue Management 3, "
    "Expenses 1 — and no Budgetary Control row). The module's demand baseline "
    "is therefore its chapter-5 object list (119 tables / 11 views); the "
    "reachable part is controlBudgetsLOV (277 rows) and "
    "controlBudgetPeriodsLOV (2,324 rows), while the four "
    "budgetaryControl* validation roots need a resultsFinder (or are denied / "
    "POST-only) and the balances family (XCC_BALANCES 281,968; "
    "XCC_BUDGET_ENTRIES_V 863,856) has no readable REST collection on the pod"
)


def build_budgetarycontrol_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Budgetary Control: the two listable roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    for res, spec in sorted(BUDGETARYCONTROL_REST_TARGETS.items()):
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w11_bc_describe_%s.json; w11_bc_probe.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr_name, col in sorted(alias.items()):
                if col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr_name, col))
            if not cols:
                raise AssertionError(
                    f"Budgetary Control resource {res!r}: no attribute maps a "
                    f"column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": BUDGETARYCONTROL_NO_ROUTE_REASON + " | "
                          + BUDGETARYCONTROL_SOAP_SURFACE,
                "evidence": ("w11_bc_probe.json; w11_bc_soap_scrape.log"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_budgetarycontrol_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Budgetary Control now has {len(layouts)} report layouts in "
            "reports.json — author demand-family verdicts")
    return [{
        "family": BUDGETARYCONTROL_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Budgetary Control report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": BUDGETARYCONTROL_ABSENCE_REASON,
    }]


USFED_REST_TARGETS: dict[str, dict] = {
    "fedUSSGLAccounts": {
        "objects": {
            "FV_CFG_USSGL_ACCOUNTS": {
                "reach": "LIST", "rows": 660, "status": 200,
                "note": (
                    'fedUSSGLAccounts (660 rows, 12 attributes) reads '
                    'FV_CFG_USSGL_ACCOUNTS (660 rows): AccountId 660 distinct; '
                    'NormalBalance Debit account type 346 / Credit account '
                    'type 314; AccountType None 642 / Obligations 8 / '
                    'Expenditures 8 / Commitments 2; DataActReporting None 475 '
                    '/ A Appropriations 169 / A Appropriations, B Object '
                    'Program, C Award 16; Enabled Yes 656 / No 4'),
                "columns": {
                    "AccountId": "USSGL_ACCOUNT_ID",
                    "Account": "USSGL_ACCOUNT",
                    "AccountDescription": "USSGL_ACCOUNT_DESCRIPTION",
                    "NormalBalance": "NATURAL_ACCT_BALANCE_CODE",
                    "AccountType": "BUDGET_SPENDING_TYPE_CODE",
                    "DataActReporting": "DATA_ACT_REPORTING_CODE",
                    "Enabled": "ACTIVE_FLAG",
                    "CreatedBy": "CREATED_BY",
                    "CreationDate": "CREATION_DATE",
                    "LastUpdatedBy": "LAST_UPDATED_BY",
                    "LastUpdateDate": "LAST_UPDATE_DATE",
                    "LastUpdateLogin": "LAST_UPDATE_LOGIN",
                },
            },
        },
    },
    "fedTreasuryAccountSymbolsLOV": {
        "objects": {
            "FV_TR_TREAS_ACCOUNT_SYMBOLS": {
                "reach": "LIST", "rows": 21, "status": 200,
                "note": (
                    'fedTreasuryAccountSymbolsLOV (21 rows, 7 attributes) reads '
                    'FV_TR_TREAS_ACCOUNT_SYMBOLS joined to '
                    'FV_TR_FED_ACCOUNT_SYMBOLS: TreasuryAccountSymbolId 21 '
                    'distinct; TreasuryAccountSymbol 21 distinct; '
                    'AuthorityDuration Annual 12 / No-year 5 / Multiyear 3 / '
                    'Receipt 1'),
                "columns": {
                    "TreasuryAccountSymbolId": "TREASURY_ACCOUNT_SYMBOL_ID",
                    "TreasuryAccountSymbol": "TREASURY_ACCOUNT_SYMBOL",
                    "AuthorityDuration": "AUTHORITY_DURATION_CODE",
                },
            },
            "FV_TR_FED_ACCOUNT_SYMBOLS": {
                "reach": "LIST", "rows": 21, "status": 200,
                "note": (
                    'the same 21 TAS rows carry the federal account symbol from '
                    'FV_TR_FED_ACCOUNT_SYMBOLS: AgencyIdentifier 555 16 / 777 '
                    '1 / 888 1 / 666 1 / 014 1 / 099 1; AgencyType Internal 16 '
                    '/ Trading Partner 5; MainAccountCode 1601 12 / 0118 4 / '
                    '0129 1 / 5300 1 / 0322 1 / 1111 1 / 0000 1; '
                    'FederalAccountSymbolTitle Rent 13 / General Departemental '
                    'Management 4'),
                "columns": {
                    "AgencyIdentifier": "AGENCY_IDENTIFIER",
                    "AgencyType": "AGENCY_TYPE_CODE",
                    "MainAccountCode": "MAIN_ACCOUNT_CODE",
                    "FederalAccountSymbolTitle": "FED_ACCOUNT_SYMBOL_TITLE",
                },
            },
        },
    },
    "fedFundAttributesLOV": {
        "objects": {
            "FV_TR_FUND_ATTRIBUTES": {
                "reach": "LIST", "rows": 18, "status": 200,
                "note": (
                    'fedFundAttributesLOV (18 rows, 19 attributes) reads '
                    'FV_TR_FUND_ATTRIBUTES (18 rows): FundValueId 18 distinct; '
                    'FundCode 18 distinct; Ledger Federal US Primary Ledger on '
                    'all 18 (LedgerId 300000216960831); TreasuryAccountSymbolId '
                    '16 distinct; AuthorityDurationCode A 12 / X 3 / M 3; '
                    'ApportionmentCategory Quarterly Apportionment 17 / Exempt '
                    'From Apportionment 1; DirectOrReimbursable Direct 17 / '
                    'Reimbursable 1; BudgetEnforcementAct, OutlaysBeaCategory '
                    'and CustodialOrNonCustodial constant on all 18'),
                "columns": {
                    "FundValueId": "FUND_VALUE_ID",
                    "LedgerId": "LEDGER_ID",
                    "TreasuryAccountSymbolId": "TREASURY_ACCOUNT_SYMBOL_ID",
                    "FundCode": "FUND_CODE",
                    "ApportionmentCategory": "APPORTIONMENT_CATEGORY_CODE",
                    "DirectOrReimbursable": "DIRECT_OR_REIMBURSABLE_CODE",
                    "BudgetEnforcementAct": "BUDGET_BEA_CATEGORY_CODE",
                    "OutlaysBeaCategory": "OUTLAYS_BEA_CATEGORY_CODE",
                    "CustodialOrNonCustodial": "CUSTODIAL_NON_CUSTODIAL_CODE",
                    "DefiniteOrIndefiniteAuthority":
                        "DEFINITE_OR_INDEFINITE_CODE",
                    "BorrowingSource": "BORROWING_SOURCE_CODE",
                    "BudgetSubfunction": "BUDGET_SUBFUNCTION_CODE",
                    "YearOfBudgetAuthority": "YEAR_OF_BUDGET_AUTHORITY_CODE",
                },
            },
        },
    },
}

USFED_NO_ROUTE_REASON = (
    "no listable U.S. Federal Financials REST resource maps this object (the "
    "surface measured 2026-12-21 is farfa 56 fed* roots over a chapter-16 "
    "dictionary of 126 tables and 13 views: 16 roots answer a row page "
    "(fedBudgetControlTreeNodesLOV 1,256,113; fedBudgetControlTreeLabelsLOV "
    "3,438; fedLedgerGroupTreesLOV 1,081; fedBudgetControlTreeVersionsLOV "
    "892; fedClosingSegmentsLOV 726; fedUSSGLAccountsLOV 661; "
    "fedUSSGLAccounts 660; fedBudgetControlTreesLOV 610; "
    "fedNaturalAccountValueSetsLOV 108; fedDATAActFileSequences 85; "
    "fedDATAActCalculationDateRangesLOV 58; fedDATAActBalances 53; "
    "fedDATAActBalancesLOV 53; fedTreasuryAccountSymbolsLOV 21; "
    "fedFundAttributesLOV 18; fedControlBudgetsLOV 1), 10 answer HTTP 403 "
    "(fedDATAActAmountDefinitionCodesLOV, fedGTASAccumulationBalances, "
    "fedIPACTransactionData, fedSAMAccountAddressSets, "
    "fedSAMVendorBusinessUnits, fedSAMVendorDetails, "
    "fedTreasuryConfirmationPayments, fedTreasuryConfirmationSchedules, "
    "fedTreasuryOffsetAmounts and one more), fedBETCAdjustmentsLOV answers "
    "HTTP 500 and the remaining 30 answer HTTP 200 with 0 rows. All 56 answer "
    "/describe 200)"
)

USFED_SOAP_SURFACE = (
    "oeswf publishes 0 SOAP pages for Oracle Fusion U.S. Federal Financials "
    "(0 services, 0 SDOs — scripts/scrape_oeswf_soap.py --module 'Oracle "
    "Fusion U.S. Federal Financials', 2026-12-21), so SOAP is not a route for "
    "this module"
)

# The Financials prebuilt report inventory publishes NO U.S. Federal
# Financials report layout (reports.json 342 rows, 9 product families).  One
# demand-family row records the measured absence so the gate is never vacuous.
USFED_ABSENCE_FAMILY = (
    "Oracle Fusion U.S. Federal Financials (no published report layout)"
)
USFED_ABSENCE_REASON = (
    "GAP - the Financials prebuilt report inventory publishes 0 Oracle Fusion "
    "U.S. Federal Financials report layouts (reports.json, 342 rows: 9 product "
    "families — Assets 99, Receivables 80, Payables 76, General Ledger 42, "
    "Advanced Collections 22, Cash Management 10, Payments 9, Revenue "
    "Management 3, Expenses 1 — and no U.S. Federal Financials row). The "
    "module's demand baseline is therefore its chapter-16 object list (126 "
    "tables / 13 views); the reachable part is the 16 fed* roots that answer a "
    "row page (led by fedUSSGLAccounts 660, fedTreasuryAccountSymbolsLOV 21 "
    "and fedFundAttributesLOV 18), while 10 roots answer HTTP 403, "
    "fedBETCAdjustmentsLOV answers HTTP 500 and 30 answer 0 rows"
)


def build_usfed_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for U.S. Federal Financials: the served roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    for res, spec in sorted(USFED_REST_TARGETS.items()):
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w11_usf_describe_%s.json; w11_usf_probe.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr_name, col in sorted(alias.items()):
                if col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr_name, col))
            if not cols:
                raise AssertionError(
                    f"U.S. Federal Financials resource {res!r}: no attribute "
                    f"maps a column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": USFED_NO_ROUTE_REASON + " | " + USFED_SOAP_SURFACE,
                "evidence": "w11_usf_probe.json; w11_usf_probe.log",
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_usfed_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"U.S. Federal Financials now has {len(layouts)} report layouts in "
            "reports.json — author demand-family verdicts")
    return [{
        "family": USFED_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no U.S. Federal Financials report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": USFED_ABSENCE_REASON,
    }]


# ---------------------------------------------------------------------------
# Window 11 (2026-12-21) — the five Financials localization / shared-extension
# modules.  Each is a CHAPTER DICTIONARY with NO listable REST collection
# measured on dev37, so every object is NONE with the measured reason and one
# GAP demand family records the 0 published report layouts.  No entity is built
# (an entity needs a listable REST collection; the brief forbids inventing one).
# Measured 2026-12-21: oedmf chapter scrape, pod ALL_OBJECTS / ALL_TAB_COLUMNS,
# farfa 26D index + live /describe, oeswf 0 pages, reports.json 0 layouts.
# ---------------------------------------------------------------------------

W11_LOCALIZATION_MODULES: dict[str, dict] = {
    "Financials for Asia/Pacific": {
        "chapter": 9, "tables": 55, "views": 5, "objects": 60, "columns": 1951,
        "rest": (
            "the 26D farfa index publishes 0 Asia/Pacific roots (0 of the 728 "
            "index resources); /describe answered 404 on jaCnJournalsOfPeriod, "
            "jaAuEarningTransactions and localizationAsiaPacific "
            "(evidence/w12_apac_probe.json)"
        ),
        "soap": (
            "oeswf publishes 0 SOAP pages for Financials for Asia/Pacific (0 "
            "services, 0 SDOs — scripts/scrape_oeswf_soap.py --module "
            "'Financials for Asia/Pacific', 2026-12-21)"
        ),
        "evidence": "w12_apac_probe.json; w12_apac_soap.json",
        "extra_note": "",
    },
    "Financials for EMEA": {
        "chapter": 10, "tables": 36, "views": 5, "objects": 41, "columns": 1503,
        "rest": (
            "the 26D farfa index publishes 0 EMEA roots (0 of the 728 index "
            "resources); /describe answered 404 on jeDeZ5aReport, "
            "jeNetAgreements and localizationEmea (evidence/w12_emea_probe.json)"
        ),
        "soap": (
            "oeswf publishes 0 SOAP pages for Financials for EMEA (0 services, "
            "0 SDOs — scripts/scrape_oeswf_soap.py --module 'Financials for "
            "EMEA', 2026-12-21)"
        ),
        "evidence": "w12_emea_probe.json; w12_emea_soap.json",
        "extra_note": "",
    },
    "Financials for Regional Localizations": {
        "chapter": 11, "tables": 50, "views": 2, "objects": 52, "columns": 3284,
        "rest": (
            "the 26D farfa index publishes 1 Regional Localizations root — "
            "localizationDocumentSequenceDerivations (/describe HTTP 200, 28 "
            "attributes, usage BusinessObject) — and the collection answers "
            "HTTP 200 with totalResults 0 (VISIBLE-0; q=DocumentSequenceDerivatio"
            "nId>0 and q=BusinessUnitId>0 both answer 0 rows); "
            "/describe answered 404 on localizationSequences "
            "(evidence/w12_regloc_probe.json)"
        ),
        "soap": (
            "oeswf publishes 0 SOAP pages for Financials for Regional "
            "Localizations (0 services, 0 SDOs — scripts/scrape_oeswf_soap.py "
            "--module 'Financials for Regional Localizations', 2026-12-21)"
        ),
        "evidence": "w12_regloc_probe.json; w12_regloc_soap.json",
        "extra_note": (
            "JG_DOC_SEQ_DERIVATIONS_ALL_F is the object the VISIBLE-0 root "
            "localizationDocumentSequenceDerivations describes (name match; "
            "attribute-level proof unavailable because the collection answers "
            "0 rows)"
        ),
    },
    "Financials for the Americas": {
        "chapter": 12, "tables": 65, "views": 25, "objects": 90, "columns": 4070,
        "rest": (
            "the 26D farfa index publishes 0 Americas roots (0 of the 728 "
            "index resources); /describe answered 404 on jlBrApBankReturns, "
            "jlArApWhtCertificates and localizationAmericas "
            "(evidence/w12_amer_probe.json)"
        ),
        "soap": (
            "oeswf publishes 0 SOAP pages for Financials for the Americas (0 "
            "services, 0 SDOs — scripts/scrape_oeswf_soap.py --module "
            "'Financials for the Americas', 2026-12-21)"
        ),
        "evidence": "w12_amer_probe.json; w12_amer_soap.json",
        "extra_note": "",
    },
    "Oracle Middleware Extensions for Applications": {
        "chapter": 17, "tables": 0, "views": 98, "objects": 98, "columns": 5790,
        "rest": (
            "the 26D farfa index publishes 0 Middleware Extensions roots (0 of "
            "the 728 index resources); /describe answered 404 on zxAccountRates, "
            "zxApDefTaxExtract and oracleMiddlewareExtensions "
            "(evidence/w12_mwet_probe.json); the 98 views are shared FND / ZX / "
            "JE views over tables other modules already own, so no second "
            "entity is added (F-171 shape)"
        ),
        "soap": (
            "oeswf publishes 0 SOAP pages for Oracle Middleware Extensions for "
            "Applications (0 services, 0 SDOs — scripts/scrape_oeswf_soap.py "
            "--module 'Oracle Middleware Extensions for Applications', "
            "2026-12-21)"
        ),
        "evidence": "w12_mwet_probe.json; w12_mwet_soap.json",
        "extra_note": "",
    },
}


def _localization_no_route_reason(module: str) -> str:
    spec = W11_LOCALIZATION_MODULES[module]
    return (
        f"no listable {module} REST resource maps this object — the "
        f"{module} chapter-{spec['chapter']} dictionary is {spec['tables']} "
        f"tables + {spec['views']} views = {spec['objects']} objects / "
        f"{spec['columns']:,} columns and {spec['rest']} | {spec['soap']}, "
        f"so SOAP is not a route for this module"
    )


def _localization_absence_reason(module: str) -> str:
    spec = W11_LOCALIZATION_MODULES[module]
    return (
        f"GAP - the Financials prebuilt report inventory publishes 0 {module} "
        f"report layouts (reports.json, 342 rows: 9 product families — Assets "
        f"99, Receivables 80, Payables 76, General Ledger 42, Advanced "
        f"Collections 22, Cash Management 10, Payments 9, Revenue Management "
        f"3, Expenses 1 — and no {module} row). The module's demand baseline is "
        f"therefore its chapter-{spec['chapter']} object list ({spec['tables']} "
        f"tables / {spec['views']} views); {spec['rest']}"
    )


def build_localization_route_rows(
    module: str, columns: dict[str, set[str]]
) -> list[dict]:
    """Route rows for a Window 11 localization module: every object NONE."""
    spec = W11_LOCALIZATION_MODULES[module]
    base = _localization_no_route_reason(module)
    rows: list[dict] = []
    for obj in sorted(columns):
        reason = base
        if spec["extra_note"] and obj == "JG_DOC_SEQ_DERIVATIONS_ALL_F":
            reason = base + " | " + spec["extra_note"]
        rows.append({
            "object_name": obj, "scope": "*", "route": "NONE",
            "reach": None, "endpoint": None, "operation": None,
            "verified": "Y", "reason": reason,
            "evidence": spec["evidence"],
        })
    rows.sort(key=lambda r: r["object_name"])
    return rows


def build_localization_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    spec = W11_LOCALIZATION_MODULES[module]
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"{module} now has {len(layouts)} report layouts in reports.json — "
            "author demand-family verdicts"
        )
    reason = _localization_absence_reason(module)
    if len(reason) > 2000:
        raise AssertionError(f"{module}: demand-family reason exceeds 2000 chars")
    return [{
        "family": f"{module} (no published report layout)",
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            f"Measured absence: the Financials prebuilt report inventory "
            f"publishes no {module} report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": reason,
    }]


def build_financialscommonmodule_route_rows(
    columns: dict[str, set[str]], rest_doc: dict
) -> list[dict]:
    """Route rows for Financials Common Module: the five REST roots, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    described: dict[str, dict] = {}
    for rec in rest_doc.get("resources", []):
        if rec.get("module") == "Financials Common Module" and rec.get("attributes"):
            described[rec["resource"]] = rec

    for res, spec in sorted(FINANCIALSCOMMONMODULE_REST_TARGETS.items()):
        rec = described.get(res)
        if rec is None:
            raise AssertionError(
                f"Financials Common Module resource {res!r} has no described "
                f"attributes")
        endpoint = "/fscmRestApi/resources/11.13.18.05/" + res
        evidence = "w09_fcm_describe_%s.json; w09_fcm_metrics.json" % res
        for obj, ospec in sorted(spec["objects"].items()):
            alias = ospec["columns"]
            cols = []
            for attr in rec.get("attributes", []):
                col = alias.get(attr["name"])
                if col and col in columns.get(obj, set()) and (obj, col) not in claimed:
                    claimed.add((obj, col))
                    cols.append((attr["name"], col))
            if not cols:
                raise AssertionError(
                    f"Financials Common Module resource {res!r}: no attribute "
                    f"maps a column of {obj}")
            note = ospec.get("note")
            for attr_name, col in cols:
                rows.append({
                    "object_name": obj, "scope": col, "route": "REST",
                    "reach": ospec["reach"], "endpoint": endpoint,
                    "operation": res, "verified": "Y",
                    "reason": (f"{res}.{attr_name} returns this column "
                               f"(attribute name mapped to the column)"
                               + (f"; {note}" if note else "")),
                    "evidence": evidence,
                })
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": ospec["reach"], "endpoint": endpoint, "operation": res,
                "verified": "Y",
                "reason": (f"REST {res} ({ospec['rows']} rows, HTTP "
                           f"{ospec['status']}): {len(cols)} of its attributes "
                           f"map a column here" + (f"; {note}" if note else "")),
                "evidence": evidence,
            }

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE",
                "reach": None, "endpoint": None, "operation": None,
                "verified": "Y",
                "reason": FINANCIALSCOMMONMODULE_NO_ROUTE_REASON + " | "
                          + FINANCIALSCOMMONMODULE_SOAP_SURFACE,
                "evidence": ("w09_fcm_probe_objects.txt; "
                             "w09_fcm_probe_columns.txt; "
                             "w09_fcm_soap_scrape.log"),
            })
    rows.sort(key=lambda r: (r["object_name"],
                             "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_financialscommonmodule_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if layouts:
        raise AssertionError(
            f"Financials Common Module now has {len(layouts)} report layouts "
            "in reports.json — author demand-family verdicts")
    return [{
        "family": FINANCIALSCOMMONMODULE_ABSENCE_FAMILY,
        "application": application,
        "module": module,
        "report_subtype": "Report Layout",
        "description": (
            "Measured absence: the Financials prebuilt report inventory "
            "publishes no Financials Common Module report layout."
        ),
        "source_row": None,
        "verdict": "GAP",
        "covered_by": None,
        "reason": FINANCIALSCOMMONMODULE_ABSENCE_REASON,
    }]


def build_cm_route_rows(columns: dict[str, set[str]]) -> list[dict]:
    """Route rows for Cash Management: REST targets, column rows, then NONE."""
    rows: list[dict] = []
    claimed: set[tuple[str, str]] = set()
    object_route: dict[str, dict] = {}

    def _check(obj: str, col: str, res: str) -> None:
        if obj not in columns or col not in columns[obj]:
            raise AssertionError(f"{res}: {obj}.{col} is not a dictionary column")

    for res, spec in CM_REST.items():
        obj = spec["object"]
        for col in spec["cols"]:
            _check(obj, col, res)
            if (obj, col) in claimed:
                continue
            claimed.add((obj, col))
            rows.append({
                "object_name": obj, "scope": col, "route": "REST",
                "reach": "KEYED" if spec["kind"] == "CHILD" else "LIST",
                "endpoint": spec["endpoint"], "operation": res, "verified": "Y",
                "reason": (f"{res}.{_camel(col)} returns this column "
                           f"(attribute name normalised to the column); "
                           f"{len(spec['cols'])} attribute(s) name-match {obj}"),
                "evidence": spec["evidence"],
            })
        if obj not in object_route:
            rows_desc = (f"{spec['rows']} rows" if spec.get("rows") is not None
                         else "child resource")
            object_route[obj] = {
                "object_name": obj, "scope": "*", "route": "REST",
                "reach": "KEYED" if spec["kind"] == "CHILD" else "LIST",
                "endpoint": spec["endpoint"], "operation": res, "verified": "Y",
                "reason": (f"REST {res} ({rows_desc}): {len(spec['cols'])} of its attributes "
                           f"name-match a column here"
                           + (f"; {spec['note']}" if spec.get("note") else "")),
                "evidence": spec["evidence"],
            }

    for res, spec in CM_LOVS.items():
        obj = spec["object"]
        for col in spec["cols"]:
            _check(obj, col, res)
            if (obj, col) in claimed:
                continue
            claimed.add((obj, col))
            rows.append({
                "object_name": obj, "scope": col, "route": "REST", "reach": "LIST",
                "endpoint": spec["endpoint"], "operation": res, "verified": "Y",
                "reason": f"{res} (LOV, read-only) returns this attribute",
                "evidence": spec["evidence"],
            })

    for obj in sorted(columns):
        if obj in object_route:
            rows.append(object_route[obj])
        else:
            rows.append({
                "object_name": obj, "scope": "*", "route": "NONE", "reach": None,
                "endpoint": None, "operation": None, "verified": "Y",
                "reason": CM_NO_ROUTE_REASON + " | " + CM_SOAP_SURFACE,
                "evidence": "w04_describe_*.json; soap_operations.json by_module",
            })
    rows.sort(key=lambda r: (r["object_name"], "" if r["scope"] == "*" else r["scope"]))
    return rows


def _camel(col: str) -> str:
    """UPPER_SNAKE -> CamelCase (for the reason text only)."""
    return "".join(p.capitalize() for p in col.lower().split("_"))


def build_cm_family_rows(reports: list[dict], application: str, module: str) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if not layouts:
        raise AssertionError(f"no Report Layout rows for module {module!r} in reports.json")
    rows = []
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        spec = CM_FAMILIES.get(name)
        if spec is None:
            raise AssertionError(f"CM demand family {name!r} has no verdict authored")
        rows.append({
            "family": name, "application": application, "module": module,
            "report_subtype": "Report Layout",
            "description": (rep.get("description") or "").strip()[:1900] or None,
            "source_row": rep.get("row"),
            "verdict": spec["verdict"], "covered_by": spec["covered_by"],
            "reason": spec["reason"],
        })
    return rows


def _q(value) -> str:
    """Single-quoted Oracle literal (None -> NULL)."""
    if value is None:
        return "NULL"
    text = str(value).replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    text = " ".join(text.split())
    return "'" + text.replace("'", "''") + "'"


def _num(value) -> str:
    return "NULL" if value is None or str(value).strip() == "" else str(int(value))


def _load_dossier(
    dossier: Path, module: str | None = None
) -> tuple[dict[str, set[str]], dict, list[dict], dict]:
    tables = json.loads((dossier / "tables.json").read_text())
    views = json.loads((dossier / "views.json").read_text())
    meta = dict(tables["meta"])
    columns: dict[str, set[str]] = {}
    for obj in list(tables["objects"]) + list(views["objects"]):
        if module and (obj.get("module") or meta.get("module") or "").casefold() != module.casefold():
            continue
        columns[obj["name"]] = {c["name"] for c in obj.get("columns") or []}

    handles = json.loads((dossier / "pod_handles.json").read_text())["handles"]
    reports = json.loads((dossier / "reports.json").read_text())["objects"]
    soap = json.loads((dossier / "soap_operations.json").read_text())
    rest = json.loads((dossier / "rest_resources.json").read_text())
    return columns, meta, reports, {"handles": handles, "soap": soap, "rest": rest}


def build_route_rows(
    columns: dict[str, set[str]],
    handles: dict,
) -> list[dict]:
    rows: list[dict] = []

    # --- column-level REST rows (exact attribute -> column) ----------------
    rest_reason: dict[str, list[str]] = {}
    for resource, spec in REST_RESOURCES.items():
        for attribute, (obj, col) in spec["attributes"].items():
            if col not in columns.get(obj, set()):
                raise AssertionError(f"{resource}.{attribute}: {obj}.{col} is not a dictionary column")
            rows.append(
                {
                    "object_name": obj,
                    "scope": col,
                    "route": "REST",
                    "reach": "LIST",
                    "endpoint": spec["endpoint"],
                    "operation": resource,
                    "verified": "Y",
                    "reason": (
                        f"{resource}.{attribute} returns this column "
                        f"(/{spec['rows']} rows, {len(spec['attributes'])} attributes)"
                    ),
                    "evidence": spec["evidence"],
                }
            )
            rest_reason.setdefault(obj, []).append(f"{attribute}->{col}")

    # --- column-level HANDLE rows (reply field name matches a column) ------
    handle_reason: dict[str, list[str]] = {}
    for handle, targets in HANDLE_TARGETS.items():
        if handle not in handles:
            raise AssertionError(f"handle {handle} missing from pod_handles.json")
        fields = set(handles[handle]["fields"])
        for obj in targets:
            if obj not in columns:
                raise AssertionError(f"handle {handle}: target {obj} not in the dictionary")
            matched = sorted(fields & columns[obj])
            for col in matched:
                rows.append(
                    {
                        "object_name": obj,
                        "scope": col,
                        "route": "HANDLE",
                        "reach": "KEYED",
                        "endpoint": HANDLE_ENDPOINT,
                        "operation": handle,
                        "verified": "Y",
                        "reason": (
                            f"reply field X_{col} (name match) - single-row lookup by key, "
                            f"not listable"
                        ),
                        "evidence": f"pod_handles.json:{handle}",
                    }
                )
            handle_reason.setdefault(obj, []).append(f"{handle}:{len(matched)}")

    # --- object-level default rows (scope '*') ------------------------------
    special = {
        "FA_BOOK_CONTROLS": (
            "REST fixedAssetBooksLOV exposes 8 attributes: 6 map to columns here "
            "(BOOK_TYPE_CODE, BOOK_CLASS, DEPRN_CALENDAR, GL_POSTING_ALLOWED_FLAG, "
            "ALLOW_PHYSICAL_INVENTORY_FLAG, DATE_INEFFECTIVE); Name and CurrencyCode "
            "are GL_LEDGERS.NAME / GL_LEDGERS.CURRENCY_CODE via SET_OF_BOOKS_ID "
            "(measured AU CORP -> 'Australia Primary Ledger', AUD); the remaining 195 "
            "columns have no route"
        ),
        "FA_CATEGORIES_B": (
            "REST fixedAssetCategoriesLOV is a Category Flexfield (KFF): 5 attributes "
            "map to columns (START_DATE_ACTIVE, END_DATE_ACTIVE, ENABLED_FLAG, "
            "CATEGORY_ID, STRUCTURE_INSTANCE_NUMBER); SEGMENT1/SEGMENT2 (the category "
            "name) are not exposed as attributes; the remaining 70 columns have no route"
        ),
    }
    soap_note = ""
    services = handles.get("_soap_services") or []
    if services:
        svc = services[0]
        ops = ", ".join(o["name"] for o in svc.get("operations") or [])
        soap_note = (
            f"; SOAP {svc['title']} ({svc['qname'].split('}')[-1]}) exposes only "
            f"{ops} (write) - no SOAP read operation exists"
        )

    for obj in sorted(columns):
        if obj in special:
            reason = special[obj]
        elif obj in handle_reason:
            reason = (
                "no listable route: REST is LOV-only and "
                f"{', '.join(handle_reason[obj])} reply fields name-match columns here "
                "(single-row lookup by key; see the column rows)"
                + soap_note
            )
        else:
            reason = NO_ROUTE_REASON + soap_note
        rows.append(
            {
                "object_name": obj,
                "scope": "*",
                "route": "NONE",
                "reach": None,
                "endpoint": None,
                "operation": None,
                "verified": "Y",
                "reason": reason,
                "evidence": "w03_probe_VERDICT.md; soap_operations.json",
            }
        )

    rows.sort(key=lambda r: (r["object_name"], "" if r["scope"] == "*" else r["scope"]))
    return rows


def build_family_rows(
    reports: list[dict], application: str, module: str
) -> list[dict]:
    layouts = [
        r for r in reports
        if (r.get("subtype") or "") == "Report Layout"
        and (r.get("module") or "").casefold() == module.casefold()
    ]
    if len(layouts) != 47:
        raise AssertionError(f"expected 47 report layouts, found {len(layouts)}")
    rows: list[dict] = []
    seen: set[str] = set()
    for rep in layouts:
        name = (rep.get("name") or "").strip()
        if not name:
            raise AssertionError("report layout with no name")
        if name in seen:
            raise AssertionError(f"duplicate report layout name: {name}")
        seen.add(name)
        note = next((n for frag, n in FAMILY_NOTES if frag.lower() in name.lower()), None)
        reason = GAP_REASON_BASE + (f" | {note}" if note else "")
        rows.append(
            {
                "family": name,
                "application": application,
                "module": module,
                "report_subtype": "Report Layout",
                "description": (rep.get("description") or "").strip()[:1900] or None,
                "source_row": rep.get("row"),
                "verdict": "GAP",
                "covered_by": None,
                "reason": reason,
            }
        )
    return rows


def render_sql(
    route_rows: list[dict],
    family_rows: list[dict],
    application: str,
    module: str,
) -> str:
    out: list[str] = []
    out.append("-- " + "=" * 70)
    out.append(f"-- Module route map + demand families: {application} / {module}")
    out.append("-- GENERATED by scripts/sql/gen_module_route_kg.py — never hand-edit.")
    out.append(
        f"-- Rows: {len(route_rows)} route rows "
        f"({sum(1 for r in route_rows if r['scope'] == '*')} object-level, "
        f"{sum(1 for r in route_rows if r['scope'] != '*')} column-level), "
        f"{len(family_rows)} demand families."
    )
    out.append("-- = " + "=" * 68)
    out.append("")
    app_q = _q(application)
    mod_q = _q(module)
    out.append(
        "DELETE FROM kg_module_route WHERE object_name IN ("
        f"SELECT object_name FROM kg_module_object WHERE application = {app_q} "
        f"AND module = {mod_q});"
    )
    out.append(
        f"DELETE FROM kg_demand_family WHERE application = {app_q} AND module = {mod_q};"
    )
    out.append("")
    out.append(f"-- {len(route_rows)} route rows")
    for row in route_rows:
        vals = ", ".join(
            [
                _q(row["object_name"]),
                _q(row["scope"]),
                _q(row["route"]),
                _q(row["reach"]),
                _q(row["endpoint"]),
                _q(row["operation"]),
                _q(row["verified"]),
                _q(row["reason"]),
                _q(row["evidence"]),
            ]
        )
        out.append(f"INSERT INTO kg_module_route ({', '.join(ROUTE_COLS)}) VALUES\n  ({vals});")
    out.append("")
    out.append(f"-- {len(family_rows)} demand families")
    for row in family_rows:
        vals = ", ".join(
            [
                _q(row["family"]),
                _q(row["application"]),
                _q(row["module"]),
                _q(row["report_subtype"]),
                _q(row["description"]),
                _num(row["source_row"]),
                _q(row["verdict"]),
                _q(row["covered_by"]),
                _q(row["reason"]),
            ]
        )
        out.append(
            f"INSERT INTO kg_demand_family ({', '.join(FAMILY_COLS)}) VALUES\n  ({vals});"
        )
    out.append("")
    out.append(
        f"PROMPT Seeded {application}/{module} route map "
        f"({len(route_rows)} routes, {len(family_rows)} demand families)."
    )
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--application", default="Financials")
    ap.add_argument("--module", default="Assets")
    ap.add_argument(
        "--dossier", type=Path,
        default=ROOT / "docs/fusion_applications/dossiers/financials",
    )
    ap.add_argument(
        "--out", type=Path,
        default=ROOT / "scripts/sql/modules/financials/assets_routes.sql",
    )
    args = ap.parse_args()

    columns, meta, reports, extra = _load_dossier(args.dossier, args.module)
    if args.module.casefold() == "cash management":
        route_rows = build_cm_route_rows(columns)
        family_rows = build_cm_family_rows(reports, args.application, args.module)
    elif args.module.casefold() == "expenses":
        route_rows = build_exp_route_rows(columns, extra["rest"])
        family_rows = build_exp_family_rows(reports, args.application, args.module)
    elif args.module.casefold() == "payables":
        route_rows = build_pay_route_rows(columns, extra["rest"])
        family_rows = build_pay_family_rows(reports, args.application, args.module)
    elif args.module.casefold() == "payments":
        route_rows = build_payments_route_rows(columns, extra["rest"])
        family_rows = build_payments_family_rows(reports, args.application, args.module)
    elif args.module.casefold() == "receivables":
        route_rows = build_receivables_route_rows(columns, extra["rest"])
        family_rows = build_receivables_family_rows(reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "revenuemanagement":
        route_rows = build_revenuemanagement_route_rows(columns, extra["rest"])
        family_rows = build_revenuemanagement_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "advancedcollections":
        route_rows = build_advancedcollections_route_rows(columns, extra["rest"])
        family_rows = build_advancedcollections_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "billmanagement":
        route_rows = build_billmanagement_route_rows(columns, extra["rest"])
        family_rows = build_billmanagement_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "generalledger":
        route_rows = build_generalledger_route_rows(columns, extra["rest"])
        family_rows = build_generalledger_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "subledgeraccounting":
        route_rows = build_subledgeraccounting_route_rows(
            columns, extra["rest"])
        family_rows = build_subledgeraccounting_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "financialscommonmodule":
        route_rows = build_financialscommonmodule_route_rows(
            columns, extra["rest"])
        family_rows = build_financialscommonmodule_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "legalentityconfigurator":
        route_rows = build_legalentityconfigurator_route_rows(
            columns, extra["rest"])
        family_rows = build_legalentityconfigurator_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "jointventuremanagement":
        route_rows = build_jointventuremanagement_route_rows(
            columns, extra["rest"])
        family_rows = build_jointventuremanagement_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "tax":
        route_rows = build_tax_route_rows(columns, extra["rest"])
        family_rows = build_tax_family_rows(
            reports, args.application, args.module)
    elif args.module.replace(" ", "").casefold() == "budgetarycontrol":
        route_rows = build_budgetarycontrol_route_rows(
            columns, extra["rest"])
        family_rows = build_budgetarycontrol_family_rows(
            reports, args.application, args.module)
    elif (args.module.replace(" ", "").replace(".", "").casefold()
          == "oraclefusionusfederalfinancials"):
        route_rows = build_usfed_route_rows(columns, extra["rest"])
        family_rows = build_usfed_family_rows(
            reports, args.application, args.module)
    elif args.module in W11_LOCALIZATION_MODULES:
        route_rows = build_localization_route_rows(args.module, columns)
        family_rows = build_localization_family_rows(
            reports, args.application, args.module)
    else:
        handles = dict(extra["handles"])
        handles["_soap_services"] = extra["soap"].get("services") or []
        route_rows = build_route_rows(columns, handles)
        family_rows = build_family_rows(reports, args.application, args.module)

    sql = render_sql(route_rows, family_rows, args.application, args.module)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(sql)

    objects = sum(1 for r in route_rows if r["scope"] == "*")
    cols = sum(1 for r in route_rows if r["scope"] != "*")
    by_route: dict[str, int] = {}
    for r in route_rows:
        if r["scope"] != "*":
            by_route[r["route"]] = by_route.get(r["route"], 0) + 1
    print(f"objects: {objects} (object-level rows), {cols} column-level rows")
    print(f"column routes: {by_route}")
    print(f"demand families: {len(family_rows)} "
          f"(COVERED {sum(1 for r in family_rows if r['verdict'] == 'COVERED')}, "
          f"GAP {sum(1 for r in family_rows if r['verdict'] == 'GAP')})")
    print(f"wrote {args.out} ({args.out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
