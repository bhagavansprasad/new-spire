# Oracle Fusion U.S. Federal Financials — dossier (Window 10 continued, module 4)

**Application:** Financials · **Chapter 16** (`16 Oracle Fusion U.S. Federal
Financials`) · **Workbook row 16**, S.No 15 · **Module key**
`oraclefusionusfederalfinancials` (NEW, Step 5) · **Group** D (Financials
sub-area family, chapter 16).

## 1. Dictionary (oedmf chapter 16 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `16 Oracle Fusion U.S. Federal Financials` | **126 tables, 13 views** = 139 objects |
| pod `ALL_OBJECTS` (chapter-16 objects) | 139 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w11_usf_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-16 objects) | **7,145 columns** over the 139 objects — probe `evidence/w11_usf_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 139 objects / **7,168 columns** (23 documented columns are not on the pod) |
| foreign keys | **1** |
| indexes | **309** |

The objects are the federal (FV_*) family: the federal accounting setup
(`FV_CFG_USSGL_ACCOUNTS`, `FV_CFG_AGENCY_LOCATIONS`, `FV_SETUP_OPTIONS`,
`FV_FEDERAL_ATTRIBUTES`, `FV_GTAS_ATTRIBUTES`), the Treasury reporting symbols
and fund attributes (`FV_TR_FED_ACCOUNT_SYMBOLS`, `FV_TR_TREAS_ACCOUNT_SYMBOLS`,
`FV_TR_FUND_ATTRIBUTES`, `FV_TR_BETC`, `FV_TR_TAS_BETC`), the budget-execution
setup and transaction tables (`FV_BE_LEVELS`, `FV_BE_LEVEL_OPTIONS`,
`FV_BE_LEVEL_CTL_BUDGET`, `FV_BE_TRANSACTION_HEADERS(_V)`,
`FV_BE_TRANSACTION_LINES(_V)`, `FV_BE_TRANSACTION_ACCOUNTS`,
`FV_BE_TRANSACTION_TYPES`), the DATA Act families (`FV_DATA_ACT_*`), the grant
/ GTAS reporting families (`FV_GTAS_REPCODE_*`, `FV_REPORTING_*`), the treasury
confirm / payment families (`FV_TREASURY_*`, `FV_PAYMENT_*`), the SAM families
(`FV_SAM_*`), the IPAC tables (`FV_IPAC_TRANSACTION_DATA(_INT)`), the
cross-service receipts and CTA families (`FV_CROSS_SERVICE_RECEIPTS_ALL`,
`FV_CTA_*`), the account-attribute rules (`FV_ACCOUNT_ATTRIBUTE_*`,
`FV_ATTR_SUPPL_RULE_*`), and the finance-charge families (`FV_FINCHRG_*`).

One oedmf page defect was found and FIXED during this module's scrape:
`FV_BE_TRANSACTION_HEADERS_V` publishes its 26 `BE_HDR_ATTRIBUTE*` columns as
10 concatenated rows, so the parse produced the same duplicate name
(`BE_HDR_ATTRIBUTE_`) ten times and the module dictionary rejected the page
(`duplicate column names in dossier`). The chapter was re-scraped with
`--pod-columns-csv evidence/w11_usf_pod_columns.csv`: 0 duplicate column names
remain in the 139 objects.

## 2. REST surface (farfa 26D + live probe)

The farfa 26D index names **56 `fed*` roots**; **all 56 answer `/describe`
200** (`evidence/w11_usf_probe.json`, measured 2026-12-21). 16 answer a row
page:

| root | rows | attrs |
|---|---:|---:|
| `fedBudgetControlTreeNodesLOV` | 1,256,113 | 6 |
| `fedBudgetControlTreeLabelsLOV` | 3,438 | 4 |
| `fedLedgerGroupTreesLOV` | 1,081 | 4 |
| `fedBudgetControlTreeVersionsLOV` | 892 | 4 |
| `fedClosingSegmentsLOV` | 726 | 10 |
| `fedUSSGLAccountsLOV` | 661 | 3 |
| `fedUSSGLAccounts` | 660 | 12 |
| `fedBudgetControlTreesLOV` | 610 | 3 |
| `fedNaturalAccountValueSetsLOV` | 108 | 3 |
| `fedDATAActFileSequences` | 85 | 9 |
| `fedDATAActCalculationDateRangesLOV` | 58 | 4 |
| `fedDATAActBalances` | 53 | 12 |
| `fedDATAActBalancesLOV` | 53 | 6 |
| `fedTreasuryAccountSymbolsLOV` | 21 | 7 |
| `fedFundAttributesLOV` | 18 | 19 |
| `fedControlBudgetsLOV` | 1 | 6 |

The three roots this module serves map four dictionary objects (REST LIST, 32
column-level route rows in total):

| root | rows | dictionary object | attribute → column |
|---|---:|---|---:|
| `fedUSSGLAccounts` | 660 | `FV_CFG_USSGL_ACCOUNTS` | 12 |
| `fedTreasuryAccountSymbolsLOV` | 21 | `FV_TR_TREAS_ACCOUNT_SYMBOLS` | 3 |
| `fedTreasuryAccountSymbolsLOV` | 21 | `FV_TR_FED_ACCOUNT_SYMBOLS` | 4 |
| `fedFundAttributesLOV` | 18 | `FV_TR_FUND_ATTRIBUTES` | 13 |

Measured populations (REST, 2026-12-21):

- **`fedUSSGLAccounts`** — **660 rows** (= `FV_CFG_USSGL_ACCOUNTS` 660).
  `AccountId` and `Account` are 660 distinct; `AccountDescription` 658
  distinct. `NormalBalance` 'Debit account type' 346 / 'Credit account type'
  314. `AccountType` null 642 / Obligations 8 / Expenditures 8 / Commitments 2.
  `DataActReporting` null 475 / 'A Appropriations' 169 / 'A Appropriations, B
  Object Program, C Award' 16. `Enabled` Yes 656 / No 4.
- **`fedTreasuryAccountSymbolsLOV`** — **21 rows**. `TreasuryAccountSymbolId`
  and `TreasuryAccountSymbol` are 21 distinct (e.g. '555X0118',
  '555191601.000'). `AuthorityDuration` Annual 12 / No-year 5 / Multiyear 3 /
  Receipt 1. `AgencyIdentifier` 555 16 / 777 1 / 888 1 / 666 1 / 014 1 /
  099 1. `AgencyType` Internal 16 / Trading Partner 5. `MainAccountCode` 1601
  12 / 0118 4 / 0129 1 / 5300 1 / 0322 1 / 1111 1 / 0000 1.
  `FederalAccountSymbolTitle` Rent 13 / General Departemental Management 4.
- **`fedFundAttributesLOV`** — **18 rows** (= `FV_TR_FUND_ATTRIBUTES` 18).
  `FundValueId` and `FundCode` are 18 distinct (e.g. 'F555X0118DA'). `Ledger`
  'Federal US Primary Ledger' on all 18 (`LedgerId` 300000216960831).
  `TreasuryAccountSymbolId` 16 distinct. `AuthorityDurationCode` A 12 / X 3 /
  M 3. `ApportionmentCategory` Quarterly Apportionment 17 / Exempt From
  Apportionment 1. `DirectOrReimbursable` Direct 17 / Reimbursable 1.
  `BudgetEnforcementAct`, `OutlaysBeaCategory` ('Discretionary'),
  `CustodialOrNonCustodial` ('Noncustodial') and
  `DefiniteOrIndefiniteAuthority` ('Definite') are constant on all 18 rows;
  `BorrowingSource`, `BudgetSubfunction`, `AgencyIdentifier`,
  `MainAccountCode`, `FederalAccountSymbolTitle` and `YearOfBudgetAuthority`
  are **null** on all 18 rows.

### Measured gaps disclosed (not dropped)

- **10 roots answer HTTP 403** (data access denied): `fedBETCAdjustmentsLOV`…
  no — the 403 set is `fedDATAActAmountDefinitionCodesLOV`,
  `fedGTASAccumulationBalances`, `fedIPACTransactionData`,
  `fedSAMAccountAddressSets`, `fedSAMVendorBusinessUnits`,
  `fedSAMVendorDetails`, `fedTreasuryConfirmationPayments`,
  `fedTreasuryConfirmationSchedules` and `fedTreasuryOffsetAmounts` plus one
  more (see `evidence/w11_usf_probe.json`).
- **`fedBETCAdjustmentsLOV`** answers **HTTP 500** on the row page.
- **30 roots answer HTTP 200 with 0 rows** — VISIBLE-0, not an absence of the
  record type (the pod carries no data for them).

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Oracle Fusion U.S. Federal Financials"`
→ **0 pages (0 services, 0 SDOs)**. SOAP is recorded as a surface note in the
NONE route reason.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families) publishes **no U.S. Federal
Financials report layout** (0 rows match). One demand-family row records that
measured absence (`Oracle Fusion U.S. Federal Financials (no published report
layout)`, GAP) so the coverage gate is never vacuous. The demand baseline is
the chapter-16 object list.

## 5. Route map and gate

`scripts/sql/modules/financials/oraclefusionusfederalfinancials_routes.sql` —
**171 route rows**: 139 object-level (3 REST/LIST operations over 4 objects +
135 NONE) and 32 column-level REST rows, plus 1 demand family (GAP).

`gate_demand_coverage.py --application Financials --module "Oracle Fusion U.S.
Federal Financials"`: **GATE PASSED** — 139 objects, 171 route rows, 7,168
columns with 32 reachable over 4 objects, 1 demand family (GAP, recorded
reason).

## 6. Open questions / to confirm on pod

- The 403 families (SAM, GTAS accumulation, IPAC, treasury confirmations) may
  be readable by a persona holding the federal roles; unmeasured here.
- `fedBudgetControlTreeNodesLOV` carries **1,256,113** rows — never walked; the
  module serves neither the budget-control trees nor the closing segments.
- `fedUSSGLAccountsLOV` (661) is the LOV twin of `fedUSSGLAccounts` (660); the
  module serves the register, not the LOV.
