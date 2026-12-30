# Joint Venture Management — dossier (Window 10, module 1)

**Application:** Financials · **Chapter 14** (`14 Joint Venture Management`) ·
**Workbook row 14**, S.No 13 · **Module key** `jointventuremanagement` (NEW,
Step 5) · **Group** — Financials sub-area family (chapter 14).

## 1. Dictionary (oedmf chapter 14 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `14 Joint Venture Management` | **98 tables, 47 views** = 145 objects — the workbook row 14 figures |
| pod `ALL_OBJECTS` (chapter-14 objects) | 145 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w10_jvm_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-14 objects) | **4,627 columns** over the 145 objects — probe `evidence/w10_jvm_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 145 objects / **4,627 columns** (9 documented but absent on the pod) |
| foreign keys | **119** (18 with a parent outside the dictionary; 18 with no derived parent column match) |
| indexes | **200** |

The objects are the `JV_*` joint-venture tables and views: the joint venture
register (`JV_JOINT_VENTURES_B` / `_TL` / `_VL`), its account sets
(`JV_ACCOUNT_SETS_B` / `_TL` / `_VL`), the system options
(`JV_SYSTEM_OPTIONS`), the invoicing partners
(`JV_INVOICING_PARTNERS_B` / `_TL` / `_VL`), overhead methods
(`JV_OVERHEAD_METHODS_F_B` / `_TL` / `_VL`), measure types
(`JV_MEASURE_TYPES_B` / `_TL` / `_VL`), assignment rules
(`JV_ASSIGNMENT_RULES_B` / `_TL` / `_VL`), periodic adjustment factors
(`JV_PERIODIC_ADJ_FACTORS_B` / `_TL` / `_VL`) and project sets
(`JV_PROJECT_SETS_B` / `_TL` / `_VL`), plus the distributions /
contributions / transactions / carried-interest / internal-transfer families
and the reporting views (`JV_JOINT_VENTURES_VL`, `JV_MEASURE_LINE_V`,
`JV_DISTRIBUTIONS_ALL_V`, …).

The `_VL` view pages publish 30 `ATTRIBUTE_CHAR1..10`, `ATTRIBUTE_NUMBER1..5`
and `ATTRIBUTE_DATE1..5` column names; the first scrape cut them at the
`CHAR` / `NUMBER` / `DATE` token (`ATTRIBUTE_`). Re-parsed with the pod
column CSV (`--pod-columns-csv`) — 0 duplicate column names.

### Pod populations (SQL probe, 2026-12-21)

The dictionary table counts are in `evidence/w10_jvm_metrics.json`; the
live REST row counts in §2. The chapter-14 tables are the running population
of `JV_JOINT_VENTURES_B` / `JV_ACCOUNT_SETS_B` / `JV_SYSTEM_OPTIONS`, whose
`_VL` views the REST roots read.

## 2. REST surface (farfa 26D + live probe)

The farfa 26D index publishes **42 `jointVenture*` roots**. All 42 answer
`/describe` **200**; the row page splits three ways
(`evidence/w10_jvm_probe.py` → `evidence/w10_jvm_probe.json`,
`evidence/w10_jvm_describe_*.json`):

| bucket | count | roots |
|---|---:|---|
| live (HTTP 200) | **16** | `jointVentures` **14** · `jointVentureAccountSets` **15** (`jointVentureAccountSetsLOV` 15) · `jointVentureOptions` **1** · `jointVentureInvoicingPartners` 14 (`…LOV` 11) · `jointVentureOverheadMethods` 12 · `jointVentureMeasureTypes` 6 · `jointVentureAssignmentRules` 5 · `jointVenturePeriodicAdjustmentFactors` 1 · `jointVentureProjectSets` 0 · `jointVentureStakeholdersLOV` 0 · `jointVentureApprovalCounts` 7 · `jointVentureStatusCounts` 2 · `jointVentureSLADateReferencesLOV` 3 · `jointVentureSLASupportingReferencesLOV` 64 |
| **HTTP 403** (data security) | **24** | `jointVentureAccountingHeaders`, `jointVentureBasic{GL,Generated,Overhead,SLA}Distributions`, `jointVentureContributionRequests`, `jointVentureContributions`, `jointVentureDistributions`, `jointVentureGL{DistributionTotals,Distributions,TransactionTotals,Transactions}`, `jointVentureGenerated{Distributions,Transactions}`, `jointVentureOperationalMeasures`, `jointVentureOperationalStates`, `jointVentureOverhead{Distributions,Transactions}`, `jointVentureSLA{DistributionTotals,Distributions,TransactionTotals,Transactions}`, `jointVentureSourceTransactions`, `jointVentureTransactions` |
| **HTTP 404** | **2** | `jointVentureCostCenters`, `jointVentureDFF` |

A **403 is not an absence**: `/describe` is 200 and the resource is real — the
integration user's data security denies the row page. The 24 forbidden roots
are recorded as a **data-access limitation** in the dossier and the route map
(VISIBLE-0 / 403 family), not dropped.

### The nine roots that map a dictionary object (REST LIST)

| root | rows | attrs | dictionary object | attribute → column (count) |
|---|---:|---:|---|---:|
| `jointVentures` | 14 | 131 | `JV_JOINT_VENTURES_VL` | 54 |
| `jointVentureAccountSets` | 15 | 26 | `JV_ACCOUNT_SETS_VL` | 18 |
| `jointVentureOptions` | 1 | 48 | `JV_SYSTEM_OPTIONS` | 25 |
| `jointVentureInvoicingPartners` | 14 | 32 | `JV_INVOICING_PARTNERS_VL` | 11 |
| `jointVentureOverheadMethods` | 12 | 41 | `JV_OVERHEAD_METHODS_VL` | 32 |
| `jointVentureMeasureTypes` | 6 | 12 | `JV_MEASURE_TYPES_VL` | 11 |
| `jointVentureAssignmentRules` | 5 | 20 | `JV_ASSIGNMENT_RULES_VL` | 11 |
| `jointVenturePeriodicAdjustmentFactors` | 1 | 10 | `JV_PERIODIC_ADJ_FACTORS_VL` | 8 |
| `jointVentureProjectSets` | 0 | 12 | `JV_PROJECT_SETS_VL` | 8 |

Total **178 column-level REST rows** (the exact mapping lives in
`scripts/sql/gen_module_route_kg.py` `JOINTVENTUREMANAGEMENT_REST_TARGETS`).

Measured populations (REST, 2026-12-21):

- `jointVentures` — `jointVentureId` 14 distinct, `jointVentureShortName` 14
  distinct; `jointVentureStatus` **Active 11 / Initiated 3**; `approvedFlag`
  true 11 / false 3; `businessUnitName` US1 Business Unit 8 / Healthcare US
  Business Unit 4 / Supremo US Business Unit 2; `defaultLedger` US Primary
  Ledger 10 / Healthcare US Primary Ledger 4; `currencyCode` USD on all 14;
  `costCenterSegment` 4 (10) / 2 (4); `inceptionDate` set on 6 of 14.
  `q=jointVentureStatus=Active` → 11, `q=jointVentureStatus=Initiated` → 3,
  `q=jointVentureId=<id>` → 1, `q=jointVentureShortName=<exact>` → 1,
  `orderBy=jointVentureId:asc` → 200.
- `jointVentureAccountSets` — `accountSetId` 15 distinct; `accountSetStatus`
  **Active on all 15**; `distributableFlag`, `distributionOnlyFlag`,
  `billableAssetFlag` FALSE on all 15; `useJointVentureLedgerFlag` false 13 /
  true 2; `jointVenture` names the owning JV on 9 of 15 (FITNESSSTUDIO 4,
  PERMIANBASINIV 2, VCAREHEALTH 2, PECOSWOLF2BWELL 1) and is null on 6.
- `jointVentureOptions` — 1 row, `applicationId` **10568**: the GL/SLA
  transaction-date references, `primarySegmentLabelCode` FA_COST_CTR
  ('Cost Center Segment'), `overrideExpenditureType` 'Miscellaneous',
  `carriedInterestEnabledFlag` false, `stakeholderReportingEnabledFlag` false.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Joint Venture Management"` → **0
pages (0 services, 0 SDOs)** (`evidence/w10_jvm_soap_scrape.log`). SOAP is
not a route for this module.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Joint Venture
Management report layout** (0 rows match). One demand-family row records that
measured absence (`Joint Venture Management (no published report layout)`,
GAP) so the coverage gate is never vacuous. The demand baseline is therefore
the chapter-14 object list.

## 5. Route map and gate

`scripts/sql/modules/financials/jointventuremanagement_routes.sql` — **323
route rows**: 145 object-level (9 REST/LIST + 136 NONE) and 178 column-level
REST rows, plus 1 demand family (GAP). The NONE reason names the measured
surface: 42 roots over a chapter-14 dictionary of 145 objects — 16 roots
answer rows (HTTP 200), 24 answer HTTP 403 and 2 describe 404, so the
distributions, contributions, transactions, GL/SLA, overhead, operational
measure and internal-transfer objects have no readable REST collection on the
pod.

`gate_demand_coverage.py --application Financials --module "Joint Venture
Management"`: **GATE PASSED**.

## 6. Open questions / to confirm on pod

- The 24 HTTP 403 roots are denied to the integration user; whether another
  persona reads them is unmeasured.
- `jointVentureStakeholdersLOV` and `jointVentureProjectSets` answer 200 with
  0 rows — the resources exist, the pod holds no stakeholder / project-set
  rows.
