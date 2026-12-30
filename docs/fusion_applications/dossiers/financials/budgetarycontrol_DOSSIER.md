# Budgetary Control — dossier (Window 10 continued, module 3)

**Application:** Financials · **Chapter 5** (`5 Budgetary Control`) ·
**Workbook row 5**, S.No 5 · **Module key** `budgetarycontrol` (NEW, Step 5) ·
**Group** D (Financials sub-area family, chapter 5).

## 1. Dictionary (oedmf chapter 5 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `5 Budgetary Control` | **119 tables, 11 views** = 130 objects |
| pod `ALL_OBJECTS` (chapter-5 objects) | 130 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w11_bc_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-5 objects) | **4,612 columns** over the 130 objects — probe `evidence/w11_bc_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 130 objects / **4,614 columns** (2 documented columns are not on the pod) |
| foreign keys | **11** |
| indexes | **208** |

The objects are the control-budget (XCC) family: the control budget itself
(`XCC_CONTROL_BUDGETS` / `_` / `_GT` / `_PRIVATE_GT`, `XCC_CONTROL_BUDGET_ERRORS`
/ `_V`), the period statuses (`XCC_CB_PERIOD_STATUSES`), the transaction and
balance tables (`XCC_TR_HEADERS` / `_LINES` / `_HISTORY`, `XCC_TR_BALANCES`,
`XCC_BALANCES` / `_V` / `_CUBES`, `XCC_BALANCE_ACTIVITIES`,
`XCC_BALANCE_ACTIVITIES_HISTORY`, `XCC_STREAM_BALANCES_T`), the budget
accounts and distributions (`XCC_BUDGET_ACCOUNTS`, `XCC_BUDGET_DIST_HEADERS` /
`_LINES` / `_ACCTS` + history), the rule engine (`XCC_CB_RULES` /
`_RULES_`, `XCC_CB_COMPILED_RULES`, `XCC_CB_OVERRIDE_*`,
`XCC_CB_RULE_FILTER_CONDITIONS` / `_COND_VALS`), account groups
(`XCC_ACCOUNT_GROUPS` / `_DETAILS`), the BCE lookup family
(`XCC_BCE_*`), the data-set / extraction family (`XCC_DATA_SETS`,
`XCC_BUDGET_DATA_SETS_GT`, `XCC_STREAM_CUBES_GT`, `XCC_UNDO_REDO_*`),
the reservation and simulation families (`XCC_REV_FUND_*`, `XCC_SIM_*`) and
the system options (`XCC_SYSTEM_OPTIONS` / `_`).

One oedmf page defect was found and FIXED during this module's scrape and it is
general, not Budgetary Control only: the Indexes tables on some oedmf pages
drop the Tablespace column, so cell 3 is the index column list and cell 4 the
status word (`Active` / `Inactive`). The naive parse put a 78-character column
list into `tablespace` (over the 64-char KG limit). `scripts/scrape_oedmf_constraints.py`
now detects the shifted row on the status word and leaves `tablespace` empty
(the same fix the Tax module's `ZX_*_GT` pages needed).

## 2. REST surface (farfa 26D + live probe)

The farfa 26D index publishes **six budgetary-control roots**; all six answer
`/describe` **200** (`evidence/w11_bc_probe.json`, measured 2026-12-21):

| root | rows | attrs |
|---|---:|---:|
| `controlBudgetsLOV` | 277 | 11 |
| `controlBudgetPeriodsLOV` | 2,324 | 8 |
| `budgetaryControlResults` | **HTTP 400** — *A finder is required … resultsFinder* | — |
| `budgetaryControlResultsBudgetImpacts` | **HTTP 400** — *A finder is required … resultsFinder* | — |
| `budgetaryControlResultsBudgetTransactions` | **HTTP 400** — *You don't have data access to the control budgets* | — |
| `budgetaryControlBudgetTransactions` | **HTTP 400** — *the action get is not enabled* (POST-only) | — |

The two listable roots map a dictionary object each (REST LIST, 19 column-level
route rows in total):

| root | rows | dictionary object | attribute → column |
|---|---:|---|---:|
| `controlBudgetsLOV` | 277 | `XCC_CONTROL_BUDGETS` | 11 |
| `controlBudgetPeriodsLOV` | 2,324 | `XCC_CB_PERIOD_STATUSES` | 8 |

Measured populations (REST, 2026-12-21):

- **`controlBudgetsLOV`** — **277 rows** (= `XCC_CONTROL_BUDGETS` 277 on the
  pod). `ControlBudgetId` and `Name` are 277 distinct. `ControlLevelCode`
  ADVISORY 94 / TRACK 92 / ABSOLUTE 88 / NONE 3. `StatusCode` IN_USE 242 /
  PERMANENTLY_CLOSED 19 / CLOSED 15 / NOT_READY_FOR_USE 1. `SourceBudgetType`
  XCC 134 / PPM 104 / OTHER 36 / HYPERION 1 / EPM_CLOUD 1 / NOBUDGET 1.
  `LedgerId` 18 distinct (300000075887689 113, 300000094024319 95,
  300000101474319 28, 300000110509153 16, 300000046975971 7). `ProjectId` is
  set on 233 of 277 rows (44 carry none, `-99`); `AwardId` is set on 124 (153
  carry none, `-98`). `FromPeriod` 55 distinct (1: 88, PRD_01-01: 71, 2026: 9,
  FY2014: 6, 2020: 6); `ToPeriod` 58 distinct (PRD_01-01: 70, 2: 24, 3: 18,
  5: 17, 4: 16). Server filters: `q=ControlBudgetId=<n>` → 1,
  `q=StatusCode=IN_USE` → 242, `q=ControlLevelCode=ABSOLUTE` → 88.
- **`controlBudgetPeriodsLOV`** — **2,324 rows** (= `XCC_CB_PERIOD_STATUSES`
  2,324 on the pod). 2,317 distinct `BudgetPeriodStatusId`; 276 distinct
  `ControlBudgetId`; `PeriodName` 560 distinct. `BudgetPeriodStatus`
  **OPEN 1,630 / NEVER_OPENED 507 / CLOSED 96 / AVAILABLE_FOR_BUDGETING 91**
  (measured two agreeing ways — one full 2,324-row walk with 2,324 distinct
  keys, and a `q=BudgetPeriodStatus=<status>` walk per status). `BudgetYear` 27
  distinct (1: 278, 2026: 223, 2025: 188, 2024: 165, 2023: 140, 2022: 134,
  2019: 125, 2020: 125); `PeriodNumber` 13 distinct (1: 615, 2: 194, 3: 167,
  4: 151, 12: 149, 9: 148, 10: 148, 11: 148); `StartDate` 201 distinct and
  `EndDate` 210 distinct. Server filters: `q=ControlBudgetId=<n>` → 2 for
  300000088121141, `q=PeriodName=FY2014` → 6.

Pod SQL counts behind the REST numbers (`evidence/w11_bc_metrics.json`):
`XCC_CONTROL_BUDGETS` 277, `XCC_CB_PERIOD_STATUSES` 2,324, `XCC_BALANCES`
281,968, `XCC_BUDGET_ACCOUNTS` 20,141, `XCC_BUDGET_ENTRIES_V` 863,856,
`XCC_BUDGET_ADJUSTMENTS_V` 368,690, `XCC_CONTROL_BUDGET_ERRORS` 0,
`XCC_ACCOUNT_GROUPS` 40.

### Measured gaps disclosed (not dropped)

- **`budgetaryControlResults`** and **`budgetaryControlResultsBudgetImpacts`**
  answer **HTTP 400** — *A finder is required to execute this operation …
  resultsFinder* (mandatory `SourceHeaderId1`, `TransactionTypeCode`,
  `DraftFlag`). They carry no readable list.
- **`budgetaryControlResultsBudgetTransactions`** answers **HTTP 400** — *You
  don't have data access to the control budgets*.
- **`budgetaryControlBudgetTransactions`** answers *the action get is not
  enabled* — POST-only (it creates budget entries).
- The **balances** family (`XCC_BALANCES` 281,968; `XCC_BUDGET_ENTRIES_V`
  863,856; `XCC_BUDGET_ADJUSTMENTS_V` 368,690) publishes **no REST root at
  all**: a balance / entry question is refused with that measured reason, never
  mapped onto the two entities.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Budgetary Control"` → **0 services**
(`docs/fusion_applications/dossiers/financials/soap_operations.json` carries a
zero entry for the module). No SOAP operation is a collection read that a
dictionary object row could route to; SOAP is recorded as a surface note in the
NONE route reason.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Budgetary Control
report layout** (0 rows match). One demand-family row records that measured
absence (`Budgetary Control (no published report layout)`, GAP) so the coverage
gate is never vacuous. The demand baseline is the chapter-5 object list.

## 5. Route map and gate

`scripts/sql/modules/financials/budgetarycontrol_routes.sql` — **149 route
rows**: 130 object-level (2 REST/LIST + 128 NONE) and 19 column-level REST
rows, plus 1 demand family (GAP).

`gate_demand_coverage.py --application Financials --module "Budgetary Control"`:
**GATE PASSED** — 130 objects, 149 route rows, 4,614 columns with 19 reachable
over 2 objects, 1 demand family (GAP, recorded reason).

## 6. Open questions / to confirm on pod

- The four `budgetaryControl*` validation roots answer HTTP 400 for the
  `default_dev` persona. Whether a persona holding the budgets roles can read
  `budgetaryControlResultsBudgetTransactions` is unmeasured; the resultsFinder
  requirement on the other two is a contract, not a permission.
- The balances / entries family (`XCC_BALANCES` 281,968) has no REST root; a
  report-layout ask has nothing to route to (0 published layouts).
- `XCC_CONTROL_BUDGETS` carries 11 columns on the REST root; the dictionary
  registers 85 columns on the table — the REST projection is a subset, by
  design of the LOV.
