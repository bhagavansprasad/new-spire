# Revenue Management dossier — Financials, Oracle chapter 21 (module group C)

Window 07, module 3 (2026-12-20). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row
carries `module: "Revenue Management"`.

`revenuemanagement` is a NEW module key — added to the six hardcoded places by
Step 5 of this module (the key did not exist).

## 1. Dictionary (oedmf chapter 21 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `21 Revenue Management` | **206 tables, 71 views** (277 objects) — the workbook row 21 figures |
| tables added to `tables.json` | 206 (total 1,457) |
| views added to `views.json` | 71 (total 464) |
| SQL mirror (runsql, 2026-12-20) | `VRM_CUSTOMER_CONTRACT_HEADERS` 50 · `VRM_PERF_OBLIGATIONS` 132 · `VRM_PERF_OBLIGATION_LINES` 148 · `VRM_REVENUE_RULES` 18 · `VRM_STANDALONE_SALES` 0 |

Every chapter-21 object is `VRM_`-prefixed.

## 2. REST surface (`farfa`: 9 endpoint groups over 2 roots)

`MODULE_ROOT_SETS["RevenueManagement"]` names the two roots. The book groups
the Revenue Contract hierarchy into nine endpoint groups:

```
Revenue Contracts
  └─ Performance Obligations
       ├─ Performance Obligation Series
       └─ Promised Details
            ├─ Satisfaction Events
            └─ Source Documents
                 └─ Source Document Lines
                      └─ Source Document Sublines
List of Values / Revenue Scheduling Rules List of Values
```

`/describe` 200 on both roots; collection metrics measured 2026-12-20
(`evidence/w07c_metrics.json`, `evidence/w07c_describe_*.json`):

| Root | `/describe` | collection | totalResults | backing table |
|---|---:|---:|---:|---|
| `revenueContracts` | 200 (24 attrs) | 200 | **50** | `VRM_CUSTOMER_CONTRACT_HEADERS` 50 |
| `revenueContracts/{id}/child/performanceObligations` | — | 200 | child | `VRM_PERF_OBLIGATIONS` 132 |
| `revenueSchedulingRulesLOV` | 200 (7 attrs) | 200 | **44** | seeded system rules + `VRM_REVENUE_RULES` 18 |

**The Oracle Boss objects are not fscmRestApi resources:**

| Boss data object | status | verdict |
|---|---:|---|
| `revenueContractStandaloneSellingPrices` | **401** | not reachable; not an fscmRestApi root |
| `revenueSourceDocumentAdditionalSublines` | **401** | not reachable; not an fscmRestApi root |

Standalone selling prices and revenue source document sublines therefore have
**no reachable endpoint** (`VRM_STANDALONE_SALES` is also 0 rows) — recorded as
a REST-surface gap. See `evidence/w07c_probe_VERDICT.md`.

## 3. Route verdicts

| Route | Object | Verdict |
|---|---|---|
| `revenueContracts` | `VRM_CUSTOMER_CONTRACT_HEADERS` | LIST, 50 rows |
| `revenueContracts/{id}/child/performanceObligations` | `VRM_PERF_OBLIGATIONS` | CHILD, 132 rows over 50 contracts |
| `revenueSchedulingRulesLOV` | `VRM_REVENUE_RULES` | LOV, 44 rows (18 customer + seeded system rules) |
| `revenueContractStandaloneSellingPrices` | `VRM_STANDALONE_SALES` | GAP — Boss-only path, 401 |
| `revenueSourceDocumentAdditionalSublines` | `VRM_PERF_OBLIGATION_LINES` 148 | GAP — Boss-only path, 401 |

## 4. The three entities this module builds

| Entity | Resource | Rows | Notes |
|---|---|---:|---|
| `RevenueContract` | `/revenueContracts` | 50 | `CustomerContractHeaderId` is the key; `Number` is the contract number (not unique across groups); `ReviewStatus` + `AllocationStatus` are REAL status columns; `TransactionPrice` / `RevenueRecognisedAmount` / `BilledAmount` + `Currency` |
| `PerformanceObligation` | `/revenueContracts/{id}/child/performanceObligations` | 132 | reached ONLY through a contract — `PerformanceObligationId`, `ObligationClassification`, `SatisfactionMethod`, `SatisfactionStatus`, `ObligationAmount`, `ObligationRevenueRecognized` |
| `RevenueSchedulingRule` | `/revenueSchedulingRulesLOV` | 44 | `RuleId` (seeded rules carry NEGATIVE ids), `Name`, `Type` (A / I / PP_DR_ALL / PP_DR_PP / ACC_DUR), `Occurrences`, `Status` (A / I), `SetName` |

## 5. Demand families

Seeded from the farfa endpoint groups and the Oracle report inventory: the
Revenue Contract / Performance Obligation / scheduling-rule families are
COVERED, and the report-layout families (Recognize Revenue Execution Report,
Revenue by Product, …) are GAP with a recorded reason. The family table is
produced by `scripts/gate_demand_coverage.py --application Financials --module
"Revenue Management"` and mirrored into `scripts/sql/modules/financials/
revenuemanagement_routes.sql`.

## 6. Behaviour findings (Step 9)

| Finding | Measured |
|---|---|
| `fields=` projection | **400** on `revenueContracts` (both a valid 3-column list and a bogus column) — fetch full rows and project client-side |
| `q=` equality on a non-attribute | 400 (`q=StatusCode=ACTIVE` — the columns are `ReviewStatus` / `AllocationStatus`) |
| `q=` with unencoded spaces | 000 (request fails) |
| `orderBy` on the key | 200 |
| `onlyData=true` | 200 |
| `totalResults=true` | 200, 50 |
| child read | `/revenueContracts/{id}/child/performanceObligations` 200, count 2 on contract 1 — one request per contract, so an all-contract POB count is a bounded walk that must disclose its coverage |
