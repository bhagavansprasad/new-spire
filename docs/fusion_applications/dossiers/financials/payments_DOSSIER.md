# Financials `payments` module dossier (26D)

Built on branch `Payments-FinancialsModule` (Window 07) following Step 6 of
`ADDING_A_FUSION_APPLICATION.md`. **The `payments` module key is NEW** (Step 5
registered it in all six hardcoded places); the module dictionary is the whole
`oedmf` chapter 19 (**256 tables / 129 views**), and three legacy `payables`
entities are re-homed to it by boundary ruling R3.

## Provenance

| Field | Value |
|---|---|
| Application | Financials (ERP) |
| Module | Payments (`payments`, Modules sheet row 19, S.No 18, chapter 19) |
| Release | 26D |
| Tables and Views book | *Tables and Views for Financials* (`oedmf`), doc ID **G59650-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm> |
| REST API book | *REST API for Oracle Fusion Cloud Financials* (`farfa`), doc ID **G57900-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html> |
| Business Objects book | *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), doc ID **G61322-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm> |
| SOAP book | *SOAP Web Services for Financials* (`oeswf`), doc ID **G59658-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/toc.htm> |
| Fetch date | 2026-12-20 |
| Machine-readable extracts | `tables.json`, `views.json`, `rest_resources.json`, `soap_operations.json`, `business_objects.json`, `reports.json`, `pod_objects.csv`, `pod_columns.csv` in this directory — Payments rows are module-tagged and retain Oracle page URLs. |

## Tables and Views

The `oedmf` chapter 19 **Payments** scrape contributes **256 tables** and **129
views** (385 objects, all `IBY_*`) with **10,966 documented columns**; all 129
views carry a documented Query section. Every table and view row has a
source-page URL.

- Pod probe (Step 10, `ALL_TABLES` ∪ `ALL_VIEWS`, 2026-12-20,
  `evidence/w07_pod_columns.csv` / `w07_pod_objects.csv`): **all 385 documented
  objects expose as VIEW on the pod** (0 tables) — the same pattern measured
  for Assets and Payables. The pod probe has **10,918** columns; 48 documented
  columns are not on the pod (recorded `verified = N` in the module dictionary).
- Documented **foreign keys: 272** child→parent pairs (39 with a parent outside
  the dictionary).
- Documented **indexes: 653** (336 Unique, 317 Non Unique).

Module dictionary seeded by `scripts/sql/gen_module_dict_kg.py` →
`scripts/sql/modules/financials/payments.sql`: **385 objects / 10,966 columns
(10,918 PROBE·Y + 48 DOC·N) / 272 FK / 653 indexes**.

## REST Resources

The 26D `farfa` scrape (module root set authored in
`scripts/scrape_farfa_resources.py::MODULE_ROOT_SETS["Payments"]`) yields **13
endpoint groups over 7 root resources**: `payablesPayments`,
`paymentProcessRequests`, `paymentsExternalPayees`, `paymentCodesLOV`,
`disbursementPaymentMethodsLOV`, `paymentProcessProfilesLOV`,
`payeeBankAccountsLOV`. `rest_resources.json` carries the scrape; the
`/describe` attributes were merged from `evidence/w07_describe_*.json`.

Probed on dev37, 2026-12-20 (`evidence/w07_describe_*.json`,
`evidence/w07_metrics.json`, `evidence/w07_probe_behaviors.json`):

| Resource | HTTP | totalResults | attrs | classify |
|---|---:|---:|---:|---|
| `payablesPayments` | 200 | 8,487 | 89 | EXISTS |
| `paymentProcessRequests` | 200 | 1,356 | 6 | EXISTS |
| `paymentsExternalPayees` | 200 | 0 | 47 | VISIBLE-0 (IBY_EXTERNAL_PAYEES_ALL 2,076) |
| `paymentCodesLOV` | 200 | 349 | 8 | EXISTS (LOV) |
| `disbursementPaymentMethodsLOV` | 200 | 148 | 10 | EXISTS (LOV) |
| `paymentProcessProfilesLOV` | 200 | 177 | 18 | EXISTS (LOV) |
| `payeeBankAccountsLOV` | 200 | — | 22 | describe 200; collection GET 400 |
| `paymentProcessRequestLines` | 404 | — | — | ABSENT on the pod |
| `paymentProcessRequestTemplates` | 404 | — | — | ABSENT on the pod |
| `payments` | 404 | — | — | ABSENT on the pod (the brief's candidate) |
| `paymentsPaymentTerms` | 404 | — | — | ABSENT (Payables payment terms is `payablesPaymentTerms`, chapter 18) |

Roots seen in `farfa` that were NOT put in the Payments root set, with the
measured reason:

| Root | Reason |
|---|---|
| `payablesPaymentTerms` | Payment Terms (AP_TERMS_VL) is a chapter-18 Payables object, already routed by the Payables module and built as `PaymentTerms` |
| `paymentTermsLOV` | Receivables payment terms LOV (37 rows) — Receivables module scope |
| `buyerInitiatedEarlyPaymentOffers` | Early Payment Offers joins AP_DISCOUNT_OFFERS_B/TL (chapter-18 Payables objects), 1 row |
| `fedPaymentFormatMappings` | Federal Payment Format Mappings (US Federal Financials); 0 rows to this connection |
| `fedTreasuryConfirmationPayments` | Federal Treasury Confirmation Payments: collection GET 403 |
| `leaseAccountingPaymentItems` | Lease Accounting Payment Items (308 rows) — Leases module scope |
| `paymentsExternalPayees` children (`digitalPaymentAccountAssignments`, `externalPartyPaymentMethods`) | children of a VISIBLE-0 parent; the parent collection returns 0 rows to this connection |
| `payablesPayments` children (`paymentDff`, `paymentGdf`, `relatedInvoices`, `relatedInvoiceGdf`) | child-only resources; `relatedInvoices` maps AP_INVOICE_PAYMENTS_ALL (chapter 18, routed in Payables) |
| `/api/erp/integrations/resources/v1/payables/paymentRequest/...` | ERP Document IO group — 404 on the fscmRestApi base; request-status GETs by id, no list |

### REST collection behaviour measured on the pod

- `q=`: single clause works on every root (`PaymentProcessRequestId=22`,
  `PaymentProcessRequestStatusCode='COMPLETED'`, `PaymentCode='DE_01'`,
  `PaymentMethodCode='ACH'`, `PaymentProcessProfileId=…`, `CheckId=195086`).
- `LIKE` is case-sensitive: `PaymentProcessRequestName LIKE 'Quick%'` → 2 rows
  vs `'quick%'` → 0 (FSCM LIKE is case-sensitive).
- Composite `q=`: `;` combines clauses (200); the ` AND ` word form returns
  200 with 0 rows — never use ` AND `.
- `orderBy`: PascalCase attribute + `:asc` / `:desc` accepted and differing on
  every collection; lower-case `paymentprocessrequestid:asc` → 400.
- `fields=`: a valid projection returns only the requested fields; any invalid
  name 400s the whole request.
- `expand=`: `payablesPayments?expand=relatedInvoices` → 200;
  `paymentsExternalPayees?expand=externalPartyPaymentMethods` → 200 (0 rows).
- Keyed lookup: `/paymentProcessRequests/22` 200; `/payablesPayments/195086`
  200; `/paymentProcessProfilesLOV/300000175356665` 200;
  `/paymentCodesLOV/DE_01` 404 (string code key — not keyed by code);
  `/disbursementPaymentMethodsLOV/ACH` 500 (composite key).

The module verdict class is **REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE**
(6 LIST roots with rows or matched columns / 1 VISIBLE-0 / 1 collection 400 /
rest unmapped).

## SOAP Services

The `oeswf` scrape captured **16 pages** for the Payments needle: the
*Receivables Payment Terms* service plus 15 SDOs (Payment Status, Assigned
Payment Instrument, Party-Owned Payment Instrument, Payment Schedule Discount
SDOs, …). The scraper matches the singular needle "payment" and therefore also
picks up Receivables payment-term pages; no Payments write/read service is
published in the captured set. SOAP is not used as a SPIRE route for Payments
(recorded).

## Business Objects

The 26D `fabof` scrape added **15 Payments objects** (`business_objects.json`),
e.g. `ReceivablesPaymentSchedule`, `ReceivablesPaymentScheduleDiscount`,
`ReceivablesPaymentTerms`, `ReceivablesPaymentTermsTranslation`,
`ReceivablesReceiptHistory`, `ReceivablesRemittanceReferenceRecommendation`.
The book publishes the business view and the field list, not a table mapping.

## Reports and demand families

`reports.json` gains **9 Payments rows** from the Oracle report inventory
(`financials-reports.xls`, sheet `Reports and Analyses`, rows 483–491) — all 9
are Report Layouts. Each layout is one `kg_demand_family` row: **2 COVERED /
7 GAP**.

### Demand-coverage gate (Step 13)

```
$ .venv/bin/python scripts/gate_demand_coverage.py --application Financials --module Payments
  objects:            385
  route rows:         439 (385 object-level, 54 column-level)
  columns:            10966  reachable: 54 (6 objects)
  column route kinds: {'REST/LIST': 54}
  demand families:    9 (COVERED 2, GAP 7)
GATE PASSED — every object has a route verdict and every family a COVERED route
or a recorded GAP reason.
```

2 families are COVERED by a routed object (`IBY_PAYMENTS_ALL` —
Disbursement Payment File Register Formats; `IBY_PAY_SERVICE_REQUESTS` —
Disbursement Payment Process Request Status Report Formats); the 7 GAPs name
the measured reason (the payment-file letter/format/positive-pay/remittance
TEMPLATES and the Funds Capture format/notification templates have no REST
route).

## Payments `/` Payables boundary (ruling R3)

| Entity | Resource | Outcome |
|---|---|---|
| `Payment` | `/payablesPayments` | **re-homed** to `payments` (AP_CHECKS_ALL mirror `IBY_PAYMENTS_ALL` 9,081 rows; 18 exact-name columns) |
| `PaymentInvoice` | `/payablesPayments/{id}/child/relatedInvoices` | **re-homed** to `payments` (AP_INVOICE_PAYMENTS_ALL — chapter-18 object, route stays in the Payables module) |
| `Payee` | `/paymentsExternalPayees` | **re-homed** to `payments` — the dossier shows `/paymentsExternalPayees` is the only payee REST path on the pod (alternatives 404 per the Window 36 note) |
| `PaymentTerms` | `/payablesPaymentTerms` | **stays** under `payables` (AP_TERMS_VL is a chapter-18 object) |

No legacy `kg_entity` row was deleted; the `kg_entity.module` value of the three
entities is updated by `scripts/sql/gen_w07_kg.py`. Touched tests updated
(`tests/test_payables_module.py`, `tests/test_parser_payables_vocabulary.py`,
`tests/test_kg_metadata.py`). The Payables corpus was regenerated (278 → 233
bindings) and the before/after regression is recorded in the investigation.

## Route map vs `kg_entity` reconciliation (F-102)

The Payments route map (chapter-19 dictionary) names **6 REST-reachable
resources** — `payablesPayments`, `paymentProcessRequests`,
`paymentsExternalPayees`, `paymentCodesLOV`, `disbursementPaymentMethodsLOV`,
`paymentProcessProfilesLOV`. All 6 are built as `payments` query targets; the
7th `payments` entity (`PaymentInvoice`) reads the `relatedInvoices` child whose
object AP_INVOICE_PAYMENTS_ALL is in the chapter-18 dictionary and is routed by
the Payables module — named in
`tests/test_payments_module.py::_ROUTE_IN_PAYABLES_MODULE`.

## Open Questions / To Confirm on Pod

- `paymentProcessRequests` exposes only 6 attributes (no creation date, no
  business unit); the underlying IBY_PAY_SERVICE_REQUESTS table has 42 columns.
- `paymentsExternalPayees` answers 0 rows to this connection while
  IBY_EXTERNAL_PAYEES_ALL holds 2,076 (data-security scope, same shape measured
  under Payables).
- `paymentCodesLOV` 349 rows vs IBY_PAYMENT_CODES_VL 365 (active END_DATE in the
  future = 349); `disbursementPaymentMethodsLOV` 148 rows over 57 codes vs
  IBY_PAYMENT_METHODS_B 57 rows; `paymentProcessProfilesLOV` 177 rows over 155
  codes vs IBY_SYS_PMT_PROFILES_B 155 rows (one row per translation).
- `payeeBankAccountsLOV` collection GET 400 (describe 200).
