# Financials Common Module dossier — Financials, Oracle chapter 8 (module group B)

Window 09 (2026-12-21). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row carries
`module: "Financials Common Module"`.

`financialscommonmodule` is a **NEW** module key — added to the six hardcoded
places by Step 5 of this module (count word twenty-four → **twenty-five**).

## 1. Dictionary (oedmf chapter 8 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `8 Financials Common Module` | **406 tables, 98 views** = 504 objects — the workbook row 8 figures |
| pod `ALL_OBJECTS` (chapter-8 objects) | 504 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w09_fcm_probe_objects.txt` |
| pod `ALL_TAB_COLUMNS` (chapter-8 objects) | **16,668 columns** over the 504 objects — probe `evidence/w09_fcm_probe_columns.txt` |
| dictionary (`kg_module_object` / `kg_module_column`) | 504 objects / **16,692 columns** (24 documented but not on the pod) |
| foreign keys | **165** (63 with a parent outside the dictionary) |
| indexes | **974** |

The objects are the `FUN_*` Financials-common tables/views (workflow
`FUN_WF_*`, allocations `FUN_ALLOC_*`, balances `FUN_BAL_*`, streams
`FUN_STREAM_*`, intercompany `FUN_INTERCO_*` / `FUN_IC_*`, attribute
derivation `FUN_ADM_*`, document IO `FUN_DOCIO_*`, sequences `FUN_SEQ_*`,
scheduler `FUN_QRTZ_*`, parallel / sensor staging) plus the lease-accounting
`FLA_*` family (`FLA_LEASE_*`, `FLA_ASSET_*`, `FLA_EQP_*`, `FLA_LIABILITY_*`,
`FLA_PAYMENT_*`, `FLA_ACCOUNTING_*`).

### Pod populations (SQL probe, 2026-12-21, `evidence/w09_fcm_probe.log`)

| Object | Rows |
|---|---:|
| `FUN_ADM_ATTR_ASSIGNMENTS` | 486 |
| `FUN_ADM_ATTRIBUTES_VL` | 413 |
| `FLA_PAYMENT_ITEMS` | 357 |
| `FUN_ADM_TARGET_ATTRIBUTES` | 225 |
| `FUN_TRX_TYPES_VL` | 16 |
| `FUN_INTERCO_ORGANIZATIONS` | 14 |
| `FUN_IC_CUST_SUPP_MAP` | 11 |
| `FUN_INTERCO_ORG_BSVS` | 5 |
| `FUN_INTERCO_SOURCE_DOCUMENTS` | 4 |
| `FUN_INTERCO_MASTER_DOCUMENTS` | 2 |
| `FUN_ADM_TARGET_ATTR_RULES` | 2 |
| `FUN_INTERCO_TRX_SOURCE_DOCS` | 0 |
| `FUN_ADM_RULE_CONDITIONS` | 0 |

## 2. REST surface (farfa 26D + live probe)

The farfa book publishes **no group titled "Financials Common Module"** (0 of
315 roots). The FCM roots are the intercompany LOVs, the lease-accounting
payment items collection and the attribute-derivation LOVs, all reading
chapter-8 tables. Measured with `evidence/podcurl.py`
(`evidence/w09_fcm_metrics.json`, `evidence/w09_fcm_describe_*.json`):

| root | rows | backing object |
|---|---:|---|
| `intercompanyOrganizationsLOV` | 14 | `FUN_INTERCO_ORGANIZATIONS` (14) |
| `intercompanyCustomerSuppliersLOV` | 11 | `FUN_IC_CUST_SUPP_MAP` (11) |
| `intercompanyTransactionTypesLOV` | 16 | `FUN_TRX_TYPES_VL` (16) |
| `leaseAccountingPaymentItems` | 308 | `FLA_PAYMENT_ITEMS` (357 — business-unit scoped) |
| `attributeDerivationTargetAttributes` | 225 | `FUN_ADM_TARGET_ATTRIBUTES` (225) |
| `attributeDerivationSourceAttributes` | 426 | `FUN_ADM_ATTR_ASSIGNMENTS` (486 — scoped) |
| `attributeDerivationEntityObjects` | 130,531 | attribute-derivation lookup |
| `attributeDerivationConditions`, `attributeDerivationValueSetValues` | 0 | `FUN_ADM_RULE_CONDITIONS` (0) |
| `intercompanyAgreements`, `intercompanyAgreementsLOV` | 0 | — |
| `intercompanyTransactionSourceDocuments` | 0 | `FUN_INTERCO_TRX_SOURCE_DOCS` (0) |
| `intercompanyTransferAuthorizationsLOV` | 4 | not an oedmf chapter-8 object |

Measured attribute mappings (kept in `scripts/sql/gen_module_route_kg.py`
`FINANCIALSCOMMONMODULE_REST_TARGETS`):

- `intercompanyOrganizationsLOV` — `IntercoOrgId`/`IntercoOrgName` →
  `INTERCO_ORG_ID`/`INTERCO_ORG_NAME`, `EnabledFlag` → `ENABLED_FLAG`,
  `LegalEntityIdentifier` → `LEGAL_ENTITY_ID`, `PayBuId`/`RecBuId` →
  `PAY_BU_ID`/`REC_BU_ID` (6 of 7 attributes).
- `intercompanyCustomerSuppliersLOV` — `CustomerSupplierMapId` →
  `CUST_SUPP_MAP_ID`, `SupplierId` → `VENDOR_ID`, `CustomerAccountId` →
  `CUST_ACCOUNT_ID`, `LegalEntityId` → `LEGAL_ENTITY_ID`,
  `IntercompanyOrgId` → `INTERCO_ORG_ID` (the name/number attributes join the
  customer, supplier and legal-entity tables).
- `intercompanyTransactionTypesLOV` — all **8** attributes map
  (`TRX_TYPE_ID`, `TRX_TYPE_NAME`, `ENABLED_FLAG`,
  `MASTER_INTERCO_TRX_FLAG`, `ALLOW_INVOICING_FLAG`, `MANUAL_APPROVE_FLAG`,
  `TRX_TYPE_CODE`, `DESCRIPTION`).
- `leaseAccountingPaymentItems` — 10 of 16 attributes map, including
  `PayablesInvoiceNumber` → `INVOICE_NUM`,
  `SupplierInvoiceNumber` → `SUPPLIER_INVOICE_REF_NUMBER`,
  `PaymentItemStatus` → `APPROVAL_STATUS_CODE` (**DRAFT 265 / APPROVED 92 over
  all 357**). `PaymentType` and `PaymentPurpose` are NOT mapped: the REST
  attributes carry the lookup LABELS ('Base Rent' / 'Common Area Maintenance',
  'Rent' / 'Operating Expense') while `PAYMENT_TYPE_CODE` and
  `PAYMENT_PURPOSE_CODE` are **blank on all 357 table rows**, so a column
  mapping would have claimed a join the pod cannot make (the two mapping rows
  were removed at Step 6; route rows 537 → **535**).
- `attributeDerivationTargetAttributes` — `TargetAttributeId` →
  `TARGET_ATTRIBUTE_ID`, `AttributeCode` → `ATTRIBUTE_CODE`; entity class /
  code / type / level join `FUN_ADM_TARGET_TABLES` and
  `FUN_ADM_ENTITY_OBJECT_GROUPS`, datatype / name join the attribute tables.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Financials Common Module"` → **0
pages (0 services, 0 SDOs)** (`evidence/w09_fcm_soap_scrape.log`). SOAP is not
a route for this module.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Financials Common
Module report layout**. One demand-family row records that measured absence
(`Financials Common Module (no published report layout)`, GAP) so the coverage
gate is never vacuous. The demand baseline is therefore the chapter-8 object
list.

## 5. Route map and gate

`scripts/sql/modules/financials/financialscommonmodule_routes.sql` — **535
route rows**: 504 object-level (5 REST/LIST + 499 NONE) and 31 column-level
REST rows, plus 1 demand family (GAP). The NONE reason names the measured
surface: 5 FCM roots over 40 farfa endpoint groups while the dictionary is 504
objects — the workflow, allocation, balance, stream, parallel, sensor,
sequence, document-IO and scheduler objects and the lease-accounting tables
have no REST collection.

`gate_demand_coverage.py --application Financials --module "Financials Common
Module"`: **GATE PASSED**.
