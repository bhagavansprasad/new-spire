# Receivables dossier — Financials, Oracle chapter 20 (module group C)

Window 07, module 2 (2026-12-20). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row
carries `module: "Receivables"`.

The `receivables` module key and 18 legacy entities already existed (built
before the procedure). This module adds the module half: the chapter-20
dictionary, the route map, the demand families, and the three routed REST
roots that had no built entity.

## 1. Dictionary (oedmf chapter 20 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `20 Receivables` | **360 tables, 145 views** (505 objects), 22,325 documented columns |
| pod `ALL_TAB_COLUMNS` (chapter-20 objects) | **22,354 columns** over 505 objects, all exposed as VIEW |
| dictionary (`kg_module_object` / `kg_module_column`) | 505 objects / **23,051 columns** (697 documented columns absent on the pod, `verified = N`) |
| foreign keys | **529** (201 with a parent outside the dictionary) |
| indexes | **818** (two function-based `RA_INTERFACE_LINES_ALL` index expressions run 581 and 613 chars — `kg_module_index.index_columns` widened to `VARCHAR2(1024)`) |

## 2. REST surface (`farfa`, 82 endpoint groups over 15 roots)

`MODULE_ROOT_SETS["Receivables"]` names the 15 roots. `/describe` 200 on all
15; collection metrics measured 2026-12-20 (`evidence/w07b_metrics.json`):

| Root | `/describe` | collection | totalResults | alias table |
|---|---:|---:|---:|---|
| `receivablesInvoices` | 200 | 200 | 173,592 | RA_CUSTOMER_TRX_ALL |
| `receivablesCreditMemos` | 200 | 200 | 2,117 | RA_CUSTOMER_TRX_ALL |
| `receivablesAdjustments` | 200 | 200 | 66 | AR_ADJUSTMENTS_ALL |
| `standardReceipts` | 200 | 200 | 53,513 | AR_CASH_RECEIPTS_ALL |
| `receiptMethods` | 200 | 200 | 91 | AR_RECEIPT_METHODS |
| `receiptMethodAssignments` | 200 | 200 | 163 | RA_CUST_RECEIPT_METHODS |
| `transactionSourcesLOV` | 200 | 200 | 73 | RA_BATCH_SOURCES_ALL |
| `transactionTypesLOV` | 200 | 200 | 142 | RA_CUST_TRX_TYPES_ALL |
| `paymentTermsLOV` | 200 | 200 | 37 | RA_TERMS_VL |
| `memoLinesLOV` | 200 | 200 | 124 | AR_MEMO_LINES_ALL_VL |
| `receivablesCustomerAccountActivities` | 200 | 200 | 458 | (Trading Community) |
| `receivablesCustomerAccountSiteActivities` | 200 | 200 | 543 | (Trading Community) |
| `customerAccountSitesLOV` | 200 | 200 | 1,046 | (Trading Community) |
| `receivablesDisputes` | 200 | **403** | — | — |
| `receivablesBusinessUnitsLOV` | 200 | 200 | **0** | VISIBLE-0 |
| `autoInvoiceInterfaceLines` | 200 | **403** | — | — |

### Attribute → column aliases (value-compared, `evidence/w07b_samples.json`)

Only aliases that matched their SQL column on a real row are mapped:
`receivablesInvoices` (CustomerTransactionId→CUSTOMER_TRX_ID,
TransactionNumber→TRX_NUMBER, TransactionDate→TRX_DATE,
ConversionDate→EXCHANGE_DATE, ConversionRate→EXCHANGE_RATE,
ConversionRateType→EXCHANGE_RATE_TYPE, CrossReference→CT_REFERENCE,
LegalEntityIdentifier→LEGAL_ENTITY_ID, FirstPartyRegistrationNumber→
FIRST_PTY_REG_ID, ThirdPartyRegistrationNumber→THIRD_PTY_REG_ID,
InvoicingRule→INVOICING_RULE_ID), `receivablesCreditMemos` (same key/date
aliases plus AccountingDate→TRX_DATE and CreditMemoCurrency→
INVOICE_CURRENCY_CODE), `receivablesAdjustments` (AdjustmentAmount→AMOUNT,
AdjustmentDate→APPLY_DATE, AccountingDate→GL_DATE,
AccountedAmount→ACCTD_AMOUNT), `standardReceipts`
(StandardReceiptId→CASH_RECEIPT_ID, Currency→CURRENCY_CODE,
RemittanceBankDepositDate→DEPOSIT_DATE), `receiptMethodAssignments`
(CustomerReceiptMethodId→CUST_RECEIPT_METHOD_ID, Primary→PRIMARY_FLAG),
`paymentTermsLOV` (PaymentTermsId→TERM_ID), `memoLinesLOV`
(MemoLineId→MEMO_LINE_ID).

The LOVs `receiptMethods`, `transactionSourcesLOV` and `transactionTypesLOV`
publish SEED ids that differ from the pod table ids, so their rows align by
NAME (value-compared).

### Verdict

**REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE.** 10 of the 15 roots map a
chapter-20 object; `receivablesDisputes` and `autoInvoiceInterfaceLines`
answer `/describe` 200 but their collection GET is 403 to this connection;
`receivablesBusinessUnitsLOV` is VISIBLE-0 (0 rows).

## 3. Route map and demand families

- **590 route rows**: 505 object-level (9 REST, 496 NONE with the measured
  reason) + 85 column-level (all REST LIST).
- **41 demand families** from the 41 Receivables `Report Layout` rows in
  `reports.json` (80 Receivables report-inventory rows merged, 41 Report
  Layouts): **16 COVERED / 25 GAP** with a measured reason each.
- `scripts/gate_demand_coverage.py --application Financials --module
  Receivables` → **GATE PASSED**.

## 4. Entities

Built by this module (`scripts/sql/gen_w07b_kg.py`): **MemoLine**
(`/memoLinesLOV`, 124), **ReceivablesPaymentTerms** (`/paymentTermsLOV`, 37),
**ReceiptMethodAssignment** (`/receiptMethodAssignments`, 163).

The 18 legacy entities are reconciled, not rewritten. F-102 reconciliation
(2026-12-20): the 9 routed object-level roots are all built; the built roots
that are not object-level-routed are children
(`receivablesInvoiceDistributions`, `receivablesInvoiceInstallments`), the
second resource of a routed object (`receivablesCreditMemos` → the same
RA_CUSTOMER_TRX_ALL), or out-of-chapter Trading Community views
(`customerAccountSitesLOV`, `receivablesCustomerAccountActivities`).

## 5. Evidence

`evidence/w07b_probe_VERDICT.md`, `evidence/w07b_describe_*.json` (16),
`evidence/w07b_metrics.json`, `evidence/w07b_samples.json`,
`evidence/w07b_pod_columns.csv` (22,354), `evidence/w07b_pod_objects.csv`
(505), `evidence/w07b_probe_rest.py`, `evidence/w07b_alias_probe.py`,
`evidence/w07b_receivables_reports.py`, `evidence/w07b_merge_describe.py`.
