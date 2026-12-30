# Advanced Collections dossier — Financials, Oracle chapter 2 (module group C)

Window 08 (2026-12-20). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row
carries `module: "Advanced Collections"`.

`advancedcollections` is a **NEW** module key — added to the six hardcoded
places by Step 5 of this module (the key did not exist).

## 1. Dictionary (oedmf chapter 2 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `2 Advanced Collections` | **65 tables, 16 views** (81 objects) — the workbook row 2 figures |
| tables added to `tables.json` | 65 (total 1,522) |
| views added to `views.json` | 16 (total 480) |
| pod `ALL_TAB_COLUMNS` (chapter-2 objects) | **2,311 columns** over 81 objects, all exposed as VIEW (probe CSV `evidence/w08_pod_columns.csv`) |
| dictionary (`kg_module_object` / `kg_module_column`) | 81 objects / **2,313 columns** (2 documented columns absent on the pod, `verified = N`) |
| foreign keys | **46** (23 with a parent outside the dictionary) |
| indexes | **180** |

Objects are `IEX_*` (58 tables, 15 views) and `AR_*` (7 tables, 1 view).
A pod quirk recorded during the probe: `IEX_DELINQUENCIES_NEW_V` carries a
column whose SQL name is literally `<column 11>` — XML-unsafe in the DBMS_XMLGEN
response (escaped for the probe and restored in the CSV).

## 2. REST surface (`farfa`, 8 endpoint groups over 4 roots)

`MODULE_ROOT_SETS["Advanced Collections"]` names the four roots. `/describe`
200 on all four; collection metrics measured 2026-12-20
(`evidence/w08_metrics.json`, `evidence/w08_describe_*.json`):

| Root | `/describe` | collection | visible rows | SQL backing table | verdict |
|---|---:|---:|---:|---|---|
| `collectionStrategies` | 200 (15 attrs) | 200 | **222** | `IEX_STRATEGIES` 222 | EXISTS |
| `creditAndCollectionsDataPoints` | 200 (14 attrs) | 200 | **288** | `AR_CMGT_DATA_POINTS_B` 300 (288 `ENABLED_FLAG='Y'`) — chapter 20 object | EXISTS (out-of-chapter) |
| `collectionPromises` | 200 (18 attrs) | 200 | **0** | `IEX_PROMISE_DETAILS` **8** | VISIBLE-0 |
| `collectionsDelinquencies` | 200 (9 attrs) | 200 | **0** | `IEX_DELINQUENCIES_ALL` **91,627** | VISIBLE-0 |

Child collections of `collectionStrategies` answer 200 on a real id
(`100000549839182`): `strategyTemplateTasks` 4–5 rows, `strategyExecutionTasks`
1 row, `strategyUserTasks` 0 rows (SQL `IEX_STRATEGY_WORK_ITEMS` 267 across
205 strategies). They are children only (a child on a nonexistent id 404s).

### Attribute → column aliases (value-compared where rows are visible)

`collectionStrategies` (value-compared): StrategyId→STRATEGY_ID,
Score→SCORE_VALUE, CreatedBy→CREATED_BY, CreationDate→CREATION_DATE,
LastUpdateDate→LAST_UPDATE_DATE, LastUpdatedBy→LAST_UPDATED_BY.
`PartyName`/`PartyNumber`/`AccountNumber`/`BusinessUnit`/`StrategyTemplate`
are joined/derived (PARTY_ID / CUST_ACCOUNT_ID / ORG_ID / STRATEGY_TEMPLATE_ID);
`StrategyStatus` is STATUS_CODE (case differs: REST 'Closed' vs SQL 'CLOSED').

`collectionPromises` and `collectionsDelinquencies` answer 0 rows to REST, so
their aliases are derived from the describe titles and the SQL columns
(`PromiseDetailId`→`PROMISE_DETAIL_ID`, `PromiseDate`→`PROMISE_DATE`,
`PromiseAmount`→`PROMISE_AMOUNT`, `Currency`→`CURRENCY_CODE`,
`PaymentMethod`→`PROMISE_PAYMENT_METHOD`, `PaymentAccount`→`ACCOUNT`,
`PromiseItemNumber`→`PROMISE_ITEM_NUMBER`, `PromiseBalanceAmount`→
`AMOUNT_DUE_REMAINING`, `PromiseMadeBy`→`PROMISE_MADE_BY`;
`DelinquencyId`→`DELINQUENCY_ID`, `PaymentScheduleId`→`PAYMENT_SCHEDULE_ID`,
`Status`→`STATUS`, `UnpaidReason`→`UNPAID_REASON_CODE`).

### Behaviour findings (Step 9)

| Finding | Measured |
|---|---|
| `fields=` projection | accepted (`fields=StrategyId,StrategyStatus,PartyName` 200); an invalid name 400s the whole request |
| `orderBy` | PascalCase only (`StrategyId:asc` → 100000549839182; `:desc` → 300000275598366) |
| `q=` string equality on a non-queryable attribute | **400** (`StrategyStatus='Closed'`, `Enabled='Yes'`, `Category='Additional'`) — the describe marks them `queryable: false`; the shelf filters them client-side |
| `q=` numeric / date | `Score>50` 174, `StrategyId>0` 222, `DataPointId>0` 288, `CreationDate>=2019-01-01` 200 |
| `LIKE` case | FSCM case-sensitive (`PartyName LIKE 'Williams%'` 2 vs `'williams%'` 0) |

### Verdict

**REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE, TWO ROOTS VISIBLE-0.**
Business objects (`fabof`): 0 Advanced Collections pages. SOAP (`oeswf`):
0 pages (0 services, 0 SDOs).

## 3. Route map and demand families

- **109 route rows**: 81 object-level (3 REST LIST: `IEX_STRATEGIES`,
  `IEX_PROMISE_DETAILS`, `IEX_DELINQUENCIES_ALL`; 78 NONE with the measured
  reason) + 28 REST LIST column-level rows.
- **11 demand families** from the 11 Advanced Collections `Report Layout` rows
  in `reports.json` (22 inventory rows merged, rows 79–100):
  **1 COVERED / 10 GAP** — `Collections Promise Confirmation Delivery` is
  COVERED by `IEX_PROMISE_DETAILS`; the others are GAP with a measured reason.
- `scripts/gate_demand_coverage.py --application Financials --module
  "Advanced Collections"` → **GATE PASSED** (81 objects, 109 route rows,
  2,313 columns, 28 reachable on 3 objects, 11 families).

## 4. Entities

Built from `specs/entities/*.yaml` via `scripts/gen_entity_plumbing.py`
(scripts/sql/generated/advancedcollections_entities.sql):

| Entity | Resource | Rows | Notes |
|---|---|---:|---|
| `CollectionStrategy` | `/collectionStrategies` | 222 | StrategyStatus Open 104 / Closed 112 / Canceled 4 / On Hold 2; 11 BusinessUnits; 14 StrategyTemplates; AccountNumber blank 212/222 |
| `CollectionsDataPoint` | `/creditAndCollectionsDataPoints` | 288 | AR_CMGT_DATA_POINTS_B 300 (288 enabled) — out-of-chapter (Receivables chapter) object; Category 10 values; DataType 177/93/18; Scorable 182/106; AmountBased 189/99; SystemDerived 205/83; Description blank 184/288 |
| `CollectionPromise` | `/collectionPromises` | 0 visible | IEX_PROMISE_DETAILS 8 — VISIBLE-0; no status column |
| `CollectionDelinquency` | `/collectionsDelinquencies` | 0 visible | IEX_DELINQUENCIES_ALL 91,627 — VISIBLE-0; no business-unit / name column; status vocabulary unmeasured |

**F-102 reconciliation:** the 3 LIST-routed chapter-2 objects are all built as
entities; the `creditAndCollectionsDataPoints` root is built but its backing
object `AR_CMGT_DATA_POINTS_B` is a chapter-20 object and is not routed in the
chapter-2 route map (named in `tests/test_advancedcollections_module.py::
_BUILT_NOT_ROUTED`).

## 5. Evidence

`evidence/w08_probe_VERDICT.md`, `evidence/w08_describe_*.json` (4),
`evidence/w08_metrics.json`, `evidence/w08_probe_behaviors.json`,
`evidence/w08_probe_behaviours2.json`, `evidence/w08_samples.json`,
`evidence/w08_pod_columns.csv` (2,311), `evidence/w08_pod_objects.csv` (81),
`evidence/w08_probe_rest.py`, `evidence/w08_probe_columns.sql`,
`evidence/w08_probe_objects.sql`, `evidence/w08_reports.py`,
`evidence/w08_merge_describe.py`.
