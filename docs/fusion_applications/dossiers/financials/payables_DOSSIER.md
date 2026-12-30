# Financials `payables` module dossier (26D)

Built on branch `Payables-FinancialsModule` (Window 06) following Step 6 of
`ADDING_A_FUSION_APPLICATION.md`. **The `payables` module key already existed**
(12 legacy `kg_entity` rows, 18 parser blocks); this dossier reconciles the
legacy surface against the chapter-18 books rather than starting from zero.

## Provenance

| Field | Value |
|---|---|
| Application | Financials (ERP) |
| Module | Payables (`payables`, Modules sheet row 18, S.No 17) |
| Release | 26D |
| Tables and Views book | *Tables and Views for Financials* (`oedmf`), doc ID **G59650-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm> |
| REST API book | *REST API for Oracle Fusion Cloud Financials* (`farfa`), doc ID **G57900-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html> |
| Business Objects book | *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), doc ID **G61322-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm> |
| SOAP book | *SOAP Web Services for Financials* (`oeswf`), doc ID **G59658-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/toc.htm> |
| Fetch date | 2026-12-19 |
| Machine-readable extracts | `tables.json`, `views.json`, `rest_resources.json`, `soap_operations.json`, `business_objects.json`, `reports.json`, `pod_objects.csv`, `pod_columns.csv` in this directory — Payables rows are module-tagged and retain Oracle page URLs. |

## Tables and Views

The `oedmf` chapter 18 **Payables** scrape contributes **149 tables** and **54
views** (203 objects) with **11,503 documented columns**; all 54 views carry a
documented Query section. Every table and view row has a source-page URL.

- Published ownership: schema `FUSION`, owner `AP` on all 203 objects.
- Pod probe (Step 10, `ALL_TABLES` ∪ `ALL_VIEWS`, 2026-12-19): **all 203
  documented objects expose as VIEW on the pod** (0 tables) — the same
  pattern measured for Assets in Window 03. 25 documented columns are not on
  the pod (recorded `verified = N` in the module dictionary); the pod probe
  has 11,514 columns.
- Documented **foreign keys: 283** child→parent pairs (148 with a parent
  outside the dictionary — e.g. `GL_LEDGERS`, `POZ_SUPPLIERS`,
  `HZ_PARTIES`; 149 with no derived parent column match).
- Documented **indexes: 403** (156 Unique, 247 Non Unique).

Module dictionary seeded by `scripts/sql/gen_module_dict_kg.py` →
`scripts/sql/modules/financials/payables.sql`: **203 objects / 11,539 columns
(11,514 PROBE·Y + 25 DOC·N) / 283 FK / 403 indexes**.

## REST Resources

The 26D `farfa` index yields **68 Payables endpoint groups** over **29 root
resources** (plus the `payables` ERP Document IO group at
`/api/erp/integrations/resources/v1/payables/...` — not an fscmRestApi
resource; 404 on the fscmRestApi base). A 30th candidate, `payables`, was
therefore probed and recorded, not silently dropped.

Probed on dev37, 2026-12-19 (`evidence/w06_describe_*.json`,
`evidence/w06_metrics.json`, `evidence/w06_probe_behaviors.json`):

| Resource | HTTP | totalResults | attrs | classify |
|---|---:|---:|---:|---|
| `invoices` | 200 | 49,170 | 100 | EXISTS |
| `invoiceHolds` | 200 | 14,624 | 28 | EXISTS |
| `invoiceApprovalsAndNotificationsHistory` | 200 | 4,555 | 16 | EXISTS |
| `payablesPayments` | 200 | 8,487 | 89 | EXISTS |
| `payablesPaymentTerms` | 200 | 114 | 14 | EXISTS |
| `payablesDistributionSets` | 200 | 86 | 12 | EXISTS |
| `payablesCalendarTypes` | 200 | 13 | 14 | EXISTS |
| `payablesIncomeTaxRegions` | 200 | 56 | 12 | EXISTS |
| `payablesIncomeTaxTypes` | 200 | 51 | 8 | EXISTS |
| `payablesInvoiceHolds` | 200 | 114 | 16 | EXISTS (`holdName`; no PK finder) |
| `payablesInvoiceTolerances` | 200 | 5 | 19 | EXISTS |
| `payablesOptions` | 200 | 210 | 71 | EXISTS |
| `payablesAndProcurementOptions` | 200 | 210 | 41 | EXISTS |
| `payablesTaxReportingEntities` | 200 | 4 | 12 | EXISTS |
| `withholdingTaxGroupsLOV` | 200 | 9 | 5 | EXISTS (LOV) |
| `interimDocumentsPayables` | 200 | 0 | 120 | VISIBLE-0 |
| `payablesInterfaceInvoices` | 400 | — | 192 | NOT ENUMERABLE (finder-only: InvoiceId + LoadRequestId) |
| `payablesInvoicesInSupplierPortal` | 403 | — | 46 | PERMISSION-DENIED |
| `payablesCalendarTypesLOV` | 403 | — | 1 | PERMISSION-DENIED |
| `payablesIncomeTaxRegionsLOV` | 403 | — | 2 | PERMISSION-DENIED |
| `payablesInvoiceTolerancesLOV` | 403 | — | 2 | PERMISSION-DENIED |
| `payablesTaxReportingEntitiesLOV` | 403 | — | 2 | PERMISSION-DENIED |
| `payablesDistributionSetsLOV` | 200 | 86 | 3 | EXISTS (LOV) |
| `payablesIncomeTaxTypesLOV` | 200 | 51 | 2 | EXISTS (LOV) |
| `payablesInvoiceHoldsLOV` | 200 | 114 | 4 | EXISTS (LOV) |
| `payablesPaymentTermsLOV` | 200 | 114 | 3 | EXISTS (LOV) |
| `payablesInterfaceRejectionsLOV` | 200 | 17 | 2 | EXISTS (unmapped to a dictionary object) |
| `withholdingTaxLines` | 200 | 6,852 | 31 | EXISTS (ZX tax lines, no AP dictionary object) |
| `payeeBankAccountsLOV` | 400 | — | 22 | NOT ENUMERABLE (IBY, no AP dictionary object) |
| `payables` | 404 | — | — | ABSENT on fscmRestApi (ERP Document IO lives at `/api/erp/...`) |

Every described root's PrimaryKey finder was recorded; `payablesInvoiceHolds`
publishes none (filter by `holdName`), `payablesCalendarTypes` has a composite
key (calendarName + calendarType), and `payablesIncomeTaxRegion` is keyed by
the two-letter `state`.

### REST collection behaviour measured on the pod

- `q=`: single clause works (`q=InvoiceId>0` → 49,170; `q=HoldId>0` →
  14,624; `q=CheckId>0` → 8,487; `q=termsId>0` → 114; `q=TaxLineId>0` →
  6,852).
- `LIKE` case sensitivity: `InvoiceNumber LIKE 'INV%'` → 279 rows vs
  `'inv%'` → 7 (FSCM LIKE is case-sensitive).
- Composite `q=`: `;` combines clauses; `InvoiceStatus='Paid'` alone → 0 rows
  (the pod stores the display word `Completed`; a status filter is applied
  client-side by the legacy tools), and the ` AND ` word form returned 200/0
  on `invoices` — never use ` AND ` (Appendix A).
- `orderBy`: PascalCase/camelCase attribute name + `:asc`/`:desc` accepted and
  differing on every collection probed (asc/desc pair, e.g.
  `InvoiceNumber:asc` 200 vs `invoicenumber:asc` 400;
  `holdName:asc`/`desc`, `name:asc`/`desc`, `termsId:asc`).
- `fields=`: a valid projection returns only the requested fields; any invalid
  name 400s the whole request (`InvoiceId,BogusField` → 400).
- `expand=`: child collections are reachable (`invoices?expand=invoiceLines`
  200; `payablesCalendarTypes?expand=payablesCalendarPeriods` 200).
- Keyed lookup (`GET /{pk}`): 200 on the six numeric/string-keyed roots
  (`invoices/489504`, `invoiceHolds/1005`,
  `invoiceApprovalsAndNotificationsHistory/300000058890812`,
  `payablesIncomeTaxRegions/DE`, `payablesInvoiceTolerances/300000047385467`,
  `payablesOptions/300000046987012`,
  `payablesTaxReportingEntities/300000101724105`); 404 on
  `payablesCalendarTypes/Monthly`, `payablesIncomeTaxTypes/AVAN/N` and
  `withholdingTaxLines/1165434`.
- Child resources are reached by KEYED path on the parent: `invoiceLines`,
  `invoiceDistributions`, `invoiceInstallments`, `relatedInvoices`.

The module verdict class is **REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE**
(16 LIST roots with visible rows / 1 LIST VISIBLE-0 / 1 KEYED not enumerable /
1 PERMISSION-DENIED / 5 LOV 403 / 12 LOV or unmapped roots).

The 26D `farfa` Use Case pages add no separate shared-endpoint route for
Payables beyond the named resources.

## SOAP Services

The `oeswf` extract has **5 Payables pages** — **2 services** and **3 SDOs**:

- *Payables Invoice* → `InvoiceInterfaceService`
  (`{http://xmlns.oracle.com/apps/financials/payables/invoices/quickInvoices/invoiceInterfaceService/}`):
  10 operations — reads `getSupplierRejections`, `getSupplierRejectionsXml`,
  `getInvoiceInterface`, `findInvoiceInterface`; writes `submitInvoiceImport`,
  `createB2BInvoice`, `createInvoiceInterfaceWithAttachments`,
  `submitInvoiceImportWithSource`, `createInvoiceInterface`,
  `updateInvoiceInterface`.
- *Payables Invoice Management* → `InvoiceService`
  (`{http://xmlns.oracle.com/apps/financials/payables/invoices/transactions/invoiceService/}`):
  8 operations — reads `getInvoiceInstallments`, `getInvoiceStatus`,
  `findInvoiceStatus`; writes `cancelInvoice`, `createURLAttachment`,
  `insertSingleHold`, `releaseSingleHold`, `updateInvoiceInstallments`.

SOAP is not used as a SPIRE route for Payables (recorded; REST reaches the
same objects).

## Business Objects

The 26D `fabof` TOC publishes **17 Payables business objects** (page URLs
captured in `business_objects.json`), e.g. `PayablesInvoiceTransaction` (60
fields), `PayablesInvoiceLine` (95), `PayablesInvoiceDistribution` (81),
`PayablesInvoiceInstallment` (35), `PayablesPayment` (52), `PayablesInvoicePayment`
(24), `PayablesPaymentTerm` (11), `PayablesPaymentTermLine` (23),
`PayablesInvoiceBatch` (7), `PayablesInvoiceHold` (12),
`PayablesInvoiceHoldandReleaseCode` (14), `PayablesInvoiceWorkflowHistory` (12),
`PayablesPaymentHistory` (26), `PayablesPaymentDistribution` (19),
`PayablesPrepaymentApplicationDistribution` (28), `PayablesAgingPeriod` (8),
`PayablesAgingPeriodLine` (12). The book publishes the business view, the Data
Source (read-optimized store) and the field list — not a table mapping; the
physical mapping comes from the oedmf views' Query sections and the pod
dictionary.

## Reports and demand families

`reports.json` gains **76 Payables rows** from the Oracle report inventory
(`financials-reports.xls`, sheet `Reports and Analyses`) — **32 Report
Layouts**. Each layout is one `kg_demand_family` row: **18 COVERED / 14 GAP**.

### Demand-coverage gate (Step 13)

```
$ .venv/bin/python scripts/gate_demand_coverage.py --application Financials --module Payables
  objects:            203
  route rows:         576 (203 object-level, 373 column-level)
  columns:            11539  reachable: 373 (17 objects)
  column route kinds: {'REST/LIST': 213, 'REST/KEYED': 160}
  demand families:    32 (COVERED 18, GAP 14)
GATE PASSED — every object has a route verdict and every family a COVERED route
or a recorded GAP reason.
```

18 families are COVERED by a routed object (`AP_INVOICES_ALL`,
`AP_CHECKS_ALL`, `AP_HOLDS_ALL`, `AP_INVOICE_DISTRIBUTIONS_ALL`,
`AP_PAYMENT_SCHEDULES_ALL`, `AP_INCOME_TAX_TYPES`); the 14 GAPs name the
measured reason (the 1099/1096 tables, `AP_TRIAL_BALANCES`,
`AP_PERIOD_CLOSE_EXCPS_GT`, `AP_AWT_TAX_RATES_ALL`, XLA accounting status and
the receipt-matching data have no Payables REST route).

## Route map vs `kg_entity` reconciliation (F-102)

21 REST-reachable resources are named by the route map (17 roots + 4 child
resources). 18 are built entities (9 new + 9 legacy); 3 are routed-not-built:
`interimDocumentsPayables` (VISIBLE-0), `payablesAndProcurementOptions`,
`payablesInterfaceInvoices` (compute GET 400). Two legacy entities sit
**outside** the route map (built before the procedure): `Payee` reads
`/paymentsExternalPayees` and `APTaxLine` reads `/transactionTaxLines` — both
named in `tests/test_payables_module.py::_LEGACY_OFF_ROUTE_MAP`.

**Window 06 legacy repair:** `InvoiceLine` existed in `kg_entity` with 10
fields but NO `kg_entity_tool` row at all — it was not a query target. The
`get_invoice_lines` tool is now bound as its `('none')` fetcher with a
`by_invoice` filter.

## Open Questions / To Confirm on Pod

- `payablesInvoiceHolds` publishes no PrimaryKey finder — filtered by
  `holdName`; confirm no other key exists.
- `payablesCalendarTypes` composite key: the keyed path 404s with a bare
  calendar name; confirm the keyed path form.
- `payablesInterfaceInvoices` (400) and `payablesInvoicesInSupplierPortal`
  (403) are routed-but-not-built / unmapped: out of scope this window.
- `withholdingTaxLines` (6,852 rows) maps to the ZX tax-line tables, not to a
  chapter-18 dictionary object; recorded unmapped.
