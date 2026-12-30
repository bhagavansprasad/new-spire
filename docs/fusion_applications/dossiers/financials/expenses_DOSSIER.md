# Financials `expenses` module dossier (26D)

Built on branch `Expenses-FinancialsModule` following Step 6 of
`ADDING_A_FUSION_APPLICATION.md`.

## Provenance

| Field | Value |
|---|---|
| Application | Financials (ERP) |
| Module | Expenses (`expenses`) |
| Release | 26D |
| Tables and Views book | *Tables and Views for Financials* (`oedmf`), doc ID **G59650-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm> |
| REST API book | *REST API for Oracle Fusion Cloud Financials* (`farfa`), doc ID **G57900-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html> |
| Business Objects book | *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), doc ID **G61322-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm> |
| SOAP book | *SOAP Web Services for Financials* (`oeswf`), doc ID **G59658-01**: <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/toc.htm> |
| Fetch date | 2026-12-19 |
| Machine-readable extracts | `tables.json`, `views.json`, `rest_resources.json`, `soap_operations.json`, `business_objects.json` in this directory; Expenses rows are module-tagged and retain Oracle page URLs. Reports are inventoried in Step 27. |

## Tables and Views

The Oracle `oedmf` chapter 7 Expenses scrape contributes **134 tables** and
**6 views**. The extracts contain **5,051 documented columns** (4,950 table,
101 view); all 6 views have a documented Query section. Every table and view
row has a source-page URL in the machine-readable extract.

The published ownership is schema `FUSION`, owner `EXM` for 133 tables and all
6 views. `EXM_MILEAGE_WAYPOINTS` is the one exception: its documented owner is
`FUSION`. This is preserved as published and should be confirmed against pod
metadata in Step 10 rather than normalized by assumption.

## REST Resources

The 26D `farfa` endpoint index yields **95 Expenses endpoint groups**, covering
**30 root resources** and **293 operations**. The index has 93 group titles
containing “Expense”; the other two are **Spend Authorizations** and
**Spend Authorizations/Lines**. Their paths identify the roots as
`expenseSpendAuthorizations` and its `lines` child, so both remain in the
Expenses extract.

Each extracted operation preserves its published name, HTTP method, path, and
Oracle operation-page URL. The resource groups retain their published title,
description when supplied, and child grouping. Eleven Large Object (LOB)
groups have no description text in the endpoint index; those descriptions are
left empty rather than inferred from the title. The index and API landing pages
do not provide a complete attribute catalog, so `attributes` is empty where no
attributes are listed by the source.

Live collection checks recorded in `evidence/w05_metrics.json` show eight
unfiltered collections with zero visible rows, three HTTP 400 collection GETs,
and one HTTP 403 (`expenseTravelItineraries`). `/describe` returned 200 for all
30 roots, so these are enumeration or visibility outcomes, not absences. SQL
counts show populated carriers behind several zero-visible resources. For
`expenseTypes`, REST reports 395 rows but repeated ordered walks yield 361
distinct `ExpenseTypeId` values and 34 identical duplicate rows; the distinct
count matches `EXM_EXPENSE_TYPES` (361). Keep the REST duplicate behavior
explicit in counts and avoid reporting `totalResults` as a distinct count.

### REST collection behavior measured on the pod

- Enumeration key: the `PrimaryKey` finder parameter from `/describe`
  (for example `ExpenseTypeId` for `expenseTypes`, `ExpenseId` for `expenses`).
  `q=ExpenseTypeId>0` enumerates; the unfiltered collection GET works on 26 of
  30 roots, while `expenseAuditPredictions`, `expensePerDiemCalculations` and
  `expenseScanImages` return 400 and `expenseTravelItineraries` returns 403 for
  this connection.
- `orderBy`: PascalCase field with `:asc` / `:desc` accepted on
  `expenseTypes`, `expenseCreditCardTransactions`, `expenseTemplates`,
  `expenseDistributions`; asc and desc return different first keys.
- `fields=`: a valid projection returns only the requested fields; any invalid
  name 400s the whole request.
- Composite `q=`: `;` combines clauses (measured 200); the ` AND ` word form
  fails with 500 on `expenseTypes` — send one selective clause or use `;` and
  filter the rest in Python.
- `LIKE`: case-sensitive (exact-case prefix 28 rows; upper/lower variants 0).
- `expand=`: `expenseTemplates?expand=expenseTypes` returns the child
  collection inside the parent row (200).
- Keyed lookup: `GET /expenseTypes/{ExpenseTypeId}` = 200.
- Pagination: repeated ordered walks are stable; offset 0 and 200 return
  200/195 rows with 34 identical duplicate IDs inside page 2 and no cross-page
  overlap. Counts over `expenseTypes` must deduplicate by `ExpenseTypeId`.

The module verdict is **REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE**
(18 listable with visible rows / 8 VISIBLE-0 / 3 NOT ENUMERABLE by collection
GET / 1 PERMISSION-DENIED). The full per-resource verdict, behavior and
REST↔SQL table are in `evidence/w05_probe_VERDICT.md`.

The book's one Expenses-related Use Case is [Manage Expense Travel
Itineraries](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Manage_Expense_Travel_Itineraries.html).
It documents creating, updating, viewing, and cancelling itineraries, with
examples for cancelling a reservation and a reservation item. Those operations
are represented by the named Expense Travel Itinerary resources; the Use Case
page adds no separate shared-endpoint route.

## SOAP Services

The `oeswf` extract has **9 Expense pages**: **1 service** and **8 service data
objects (SDOs)**. The only service is *Expense Item and Expense Report
(Deprecated)*, `ExpenseService`, lifecycle **Deprecated**, with 17 operations
(4 `get`/`find` reads and 13 create/update/delete/merge/process writes). Its
page URL and WSDL placeholder are retained in `soap_operations.json`. The
service being present in the book does not establish that it is enabled on the
pod; SOAP is not used by SPIRE.

## Business Objects

The 26D `fabof` TOC contains **no Expenses-labelled Business Object entries**.
The four title matches containing “Asset Lease Expense” are Assets objects,
not Expenses objects, and are recorded as near matches in `business_objects.json`.
No Expenses Business Object rows or field lists were invented. Consequently,
there is no `fabof` Expenses field list to cross-check against the `oedmf`
columns; any physical mapping must come from the documented Views Query data
and pod metadata, as specified by the procedure.

## Open Questions / To Confirm on Pod

- Confirm the owner of `EXM_MILEAGE_WAYPOINTS` against pod dictionary metadata.
- Confirm whether the deprecated `ExpenseService` is present or enabled; do not
  treat its published operations as an active route without that check.
- Steps 7 and 8 must still verify REST `/describe` and sampled response shapes
  for the selected read resources.
- The Business Objects field-list comparison is unavailable because the 26D
  book publishes no Expenses-labelled objects.
