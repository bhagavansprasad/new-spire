# General Ledger dossier — Financials, Oracle chapter 13 (module group B)

Window 09 (2026-12-20). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row carries
`module: "General Ledger"`.

`generalledger` is an **EXISTING** module key (row 13). Per the B1 rule this
module is a **reconciliation**, not a new build: 11 legacy entities were
rebuilt from `specs/entities/*.yaml`, the hand-written seed rows for those 11 in
`scripts/sql/kg_schema.sql` were removed (451 rows: 11 `kg_entity`, 137
`kg_field`, 135 `kg_entity_filter`, 114 `kg_entity_tool`, 54 `kg_vocabulary`),
and the generated rows are now the single source. **No Step 5** — the key
already exists in the six hardcoded places.

## 1. Dictionary (oedmf chapter 13 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `13 General Ledger` | **294 tables, 34 views** (328 objects) — the workbook row 13 figures |
| tables added to `tables.json` | 294 (total 1,828) |
| views added to `views.json` | 34 (total 517) |
| pod `ALL_OBJECTS` (chapter-13 objects) | 328 objects, **all expose as VIEW** in the `FUSION` schema (0 tables) — probe `evidence/w09_gl_probe_objects.txt` |
| pod `ALL_TAB_COLUMNS` (chapter-13 objects) | **10,671 columns** present of 10,927 documented (**256 not present on the pod**) — probe `evidence/w09_gl_probe_columns.txt` |
| dictionary (`kg_module_object` / `kg_module_column`) | 328 objects / **10,927 columns** |
| foreign keys | **134** (2 with a parent outside the dictionary) |
| indexes | **430** |

Objects are all `GL_*` (`GL_ACCESS_SETS`, `GL_JE_BATCHES`, `GL_JE_HEADERS`,
`GL_JE_LINES`, `GL_LEDGERS`, `GL_CODE_COMBINATIONS`, `GL_DAILY_RATES`, …).
The documented-count vs pod-count gap (256 columns) is recorded, not patched.

## 2. REST surface (`farfa`, 14 endpoint targets over 13 roots)

`MODULE_ROOT_SETS["General Ledger"]` names the 13 roots (a 14th — `journalLines`
— is a grandchild reached below `journalBatches/{JeBatchId}/child/journalHeaders`).
`/describe` 200 on 13 of 14 (journalLines `/describe` is 404 on the fixture and
was authored from the existing shelf field list + `GLJournalLine` entity fields,
`evidence/w09_gl_describe_journalLines.json`); collection metrics measured
2026-12-20 (`evidence/w09_gl_metrics.json`, `evidence/w09_gl_probe.log`):

| Root | `/describe` | collection | totalResults | Verdict |
|---|---:|---:|---:|---|
| `accountCombinationsLOV` | 200 (12 attrs) | 200 | 59,778 | EXISTS |
| `chartOfAccountsLOV` | 200 (6 attrs) | 200 | 136 | EXISTS |
| `currencyConversionTypesLOV` | 200 (3 attrs) | 200 | 9 | EXISTS |
| `ledgerBalances` | 200 (49 attrs) | **400** | — | FINDER-ONLY (`AccountBalanceFinder` / `AccountGroupBalanceFinder`) |
| `journalBatches` | 200 (33 attrs) | 200 | 54,016 | EXISTS |
| `journalSourcesLOV` | 200 (3 attrs) | 200 | 56 | EXISTS |
| `journalCategoriesLOV` | 200 (4 attrs) | 200 | 162 | EXISTS |
| `accountingPeriodStatusLOV` | 200 (10 attrs) | 200 | 116,270 | EXISTS |
| `accountingPeriodsLOV` | 200 (9 attrs) | 200 | 5,452 | EXISTS |
| `ledgersLOV` | 200 (14 attrs) | 200 | 317 | EXISTS |
| `dataAccessSetLedgersLOV` | 200 (16 attrs) | 200 | 415 | EXISTS |
| `codeCombinationsLOV` | 200 (7 attrs) | 200 | 613,463 | EXISTS (pod-only, not in the dictionary routing) |
| `contractLegalEntityLedgers` | **000** (0 attrs) | 200 | 293 | EXISTS |
| `journalBatches/{JeBatchId}/child/journalHeaders` | 200 (36 attrs) | 200 | child | EXISTS (no flat collection — `/journalHeaders` is 404) |
| `…/journalHeaders/{JeHeaderId}/child/journalLines` | 404 authored | child | child | EXISTS (grandchild only — `/journalLines` is 404) |

### Behaviour findings (Step 9, `evidence/w09_gl_probe_behaviors.json`)

| Finding | Measured |
|---|---|
| `fields=` projection | accepted on every 200 root (one attribute); an invalid/underscored name **400**s the whole request (`_Company` etc. rejected on `accountCombinationsLOV`) |
| `orderBy` | **PascalCase only** (`JeBatchId:asc` 200, `jeBatchId:asc` 400); the asc/desc pair mirrors |
| `q=` | server-queryable on `journalBatches` (`JeBatchId`, `BatchName`, `Status`, `PostedDate`, `UserJeSourceName`, `DefaultPeriodName`, `ChartOfAccountsName`), `contractLegalEntityLedgers` (`LedgerId`, `LedgerName`, `LegalEntityId`, `LegalEntityName`), `accountingPeriodStatusLOV` (`PeriodNameId`, `EnteredPeriodName`, `PeriodYear`); `LIKE` is **case-sensitive** (FSCM rule) and composite `q=` does **not** AND-combine — one clause is sent, the rest filter client-side |
| `ledgerBalances` | bare collection **400** `"use one of supported finders: AccountBalanceFinder or AccountGroupBalanceFinder"`; the finder is one string (`AccountBalanceFinder;accountCombination=…,mode=Summary,accountingPeriod=11-21,currency=USD,ledgerName=…`); period is **MM-YY**; segment order `Company-LoB-Account-CostCentre-Intercompany-Product` |
| segment fields | the account segments are **separate fields** (`_Company`, `_LoB`, `_Account`, `_Cost__Center`, `_Intercompany`, `_Product`) — not one string; `q=` rejects them, so an account resolves via `/codeCombinationsLOV?q=Account=` |
| journal entry identity | `GLJournalHeader` has **no id attribute** (`fields=...,JeHeaderId` 400) — identity is `JournalName`, which is not unique |
| journal line identity | no id of its own — `JeLineNumber` within its entry, under two parent ids |
| `totalResults` | stable on `journalBatches` (54,016 at limit 1 / 10 / 500 / 1000); **absent** on `contractLegalEntityLedgers` and `accountingPeriodStatusLOV` |
| value spread | `journalBatches` Status: P 47,273 / U 6,474 + u 62 Unposted / M 65 / V 5; 34 `UserJeSourceName` values; `journalSourcesLOV` 56 rows, 3 columns, **no status/enabled/date column**; `currencyConversionTypesLOV` 9 rows, SQL `GL_DAILY_CONVERSION_TYPES` also 9 (REST ⇄ SQL agree) |

### Verdict

**REST-SURFACE MODULE, 14 TARGETS OVER 13 ROOTS, 108 REACHABLE COLUMNS ON
12 OBJECTS.** Business objects (`fabof`): 0 General Ledger pages. SOAP (`oeswf`):
0 pages (0 services, 0 SDOs). Reports: **21** General Ledger report layouts in
`financials-reports.xls` — 7 COVERED, 14 GAP (recorded reasons).

## 3. Route map and demand families

- **436 route rows** (328 object-level + 108 column-level): 328 objects carry a
  verdict (REST LIST / KEYED / NONE with a measured reason); 12 objects have
  reachable columns (106 REST/LIST + 2 REST/KEYED).
- **21 demand families** (the 21 published report layouts): **7 COVERED**
  (General Ledger Account Details Report, General Ledger Journal Entry Report,
  Journals Batch Summary Report, Journals Day Book Report, Journals Details
  Report, Journals Extract, Journals Report), **14 GAP** with a measured reason
  (trial balance, account analysis, reconciled/unreconciled transactions,
  balancing-segment assignment, chart-of-accounts mapping, enterprise structures,
  GL-and-SLA-by-journal-line, journal-and-balance, trial balance extracts).
- `scripts/gate_demand_coverage.py --application Financials --module
  "General Ledger"` → **GATE PASSED** (328 objects, 436 route rows, 10,927
  columns, 108 reachable on 12 objects, 21 families, COVERED 7 / GAP 14).

## 4. Entities

Reconciled from the B1 specs via `scripts/gen_entity_plumbing.py`
(`scripts/sql/generated/generalledger_entities.sql`, wrappers
`src/spire/mcp_server/generated/generalledger_wrappers.py`, schema
`src/spire/nl_parser/schemas/generalledger.py`):

| Entity | Resource | Rows (probe) | Notes |
|---|---|---:|---|
| `AccountCombination` | `/accountCombinationsLOV` | 59,778 | segments are separate fields; no balance on the row |
| `ChartOfAccounts` | `/chartOfAccountsLOV` | 136 | LOV: 6 attributes, no children; segment structure not exposed |
| `ConversionRateType` | `/currencyConversionTypesLOV` | 9 | 3 columns, no status column; a rate TYPE, not a rate (`GL_DAILY_RATES` has no REST route) |
| `GLBalance` | `/ledgerBalances` | finder | 49 attrs; `AccountBalanceFinder` required; `#MISSING` = nothing posted |
| `GLJournalBatch` | `/journalBatches` | 54,016 | 33 attrs; Status P/U/u/M/V; batch carries ChartOfAccountsName but not the ledger |
| `GLJournalHeader` | `/journalBatches/{id}/child/journalHeaders` | child | 36 attrs; no id attribute — identity is `JournalName` |
| `GLJournalLine` | `…/journalHeaders/{id}/child/journalLines` | grandchild | `JeLineNumber` within its entry; accounted vs entered shown separately |
| `GLLedger` | `/contractLegalEntityLedgers` | 293 | 1 page at the pod cap; PRIMARY/SECONDARY category; no balance |
| `GLPeriod` | `/accountingPeriodStatusLOV` | 116,270 | ClosingStatus N/O/C/P codes resolved by the tool; state is per ledger |
| `JournalSource` | `/journalSourcesLOV` | 56 | 3 columns, mixed numeric/code identifiers, no status |
| `JournalSourceTranslation` | `/journalSourcesLOV` | 56 | same object as `JournalSource` — no `_TL`/language column exists on this pod (recorded) |

**B1 reconciliation:** the 11 legacy entities' hand-written seed rows were
removed from `kg_schema.sql` and are now emitted by the generator; the generated
rows were verified **equal to the seed rows row-for-row** before removal. The
generator's `if "tool_arg_hi" in flt:` gate emits the 13-column
`kg_entity_filter` form when `tool_arg_hi` is absent — the specs omit it when
None. `ConversionRateType`'s 4 `kg_entity_sql`/`kg_sql_column` carrier rows moved
to `scripts/sql/post_generated/entity_sql_carriers.sql` (loaded after the
generated seeds, `rebuild_kg.py`) because the seed-load order would trip
`FK_KG_ENTITY_SQL_ENTITY`.

Labels: the 11 entities carry `label:` in their B1 spec, so
`generated_labels.py` → `capability._ENTITY_LABELS` names them (no hand edit);
`tests/test_nl_parser_capability.py::KNOWN_KG_ENTITIES` was extended and the
`generalledger` row (11 entities) removed from `FIX_PLAN.md` F-108 (pending
116 → 105).

## 5. Evidence

`evidence/w09_gl_probe_VERDICT.md`, `evidence/w09_gl_probe.log`,
`evidence/w09_gl_metrics.json`, `evidence/w09_gl_probe_behaviors.json`,
`evidence/w09_gl_samples.json`, `evidence/w09_gl_describe_*.json`,
`evidence/w09_gl_probe_objects.txt`, `evidence/w09_gl_probe_columns.txt`,
`evidence/w09_gl_probe_columns.sql`, `evidence/w09_gl_pod_csv.py`,
`evidence/w09_probe_generalledger.py`, `evidence/w09_gl_merge_describe.py`,
`evidence/w09_gl_dict_gen.log`, `evidence/w09_gl_routes_gen.log`,
`evidence/w09_gl_specs.py`, `evidence/w09_gl_seed_rows.py`.
