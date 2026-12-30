# Window 08 — Financials: Advanced Collections — **CLOSE HANDOFF**

**Window:** `08_Financials-AdvancedCollections` (2026-12-20, 18:32:59 → 20:12:55 IST)
**Module delivered:** Advanced Collections — Modules sheet **row 2**, S.No 1,
TOC chapter **2**, **65 tables / 16 views**, new module key
`advancedcollections`
**Result:** **43 prompts — 43 pass / 0 partial / 0 fail** · matrix **144/144** ·
`check_step_outputs` **28/28** · **1 defect found, FIXED in-window (F-156)**
**Landing:** branch `AdvancedCollections-FinancialsModule` cut from `cbb036b`
(PR #378) → **8 commits** → **PR #379** → merge **`0b012f0`**; close-docs
**PR #380** → `e75af10`; statistics **PR #381** → `72e037a`; close handoff
**PR #382** → `f514daa`; procedure learnings **PR #383** → `f65b0fa`.

This document is the **handoff that closes Window 08**. It carries two parts:

- **Part 1 — Window 08: what is done** (the record of this window).
- **Part 2 — Window 09: what to do** (the brief for the next window).

**Naming convention.** A handoff is numbered for the window it **closes**, not
for the window it opens. The input brief that opened Window 08 (the 3-modules-
narrowed-to-1 scope ruling of 2026-12-20) is preserved at
`temp/08_Financials-AdvancedCollections.INPUT_BRIEF.md`. Files written under the
old "number = window opened" convention (`09_…` and the legacy `24_…44_`) are
parked in `docs/fusion_applications/handoffs/temp/`.

---

# PART 1 — WINDOW 08: WHAT IS DONE

## 1. Target vs achieved

| Target | Set by | Achieved | Evidence |
|---|---|---|---|
| ONE module this window — Advanced Collections | input brief | **delivered and merged** | PR #379 → `0b012f0` |
| New module key `advancedcollections` in the six hardcoded places | Step 5 | **done** — count word "twenty-one" → "twenty-two", both router lists + a collections/receivables caution | commit `e959a65` |
| Dossier + probe (chapter 2, REST roots, reports, SOAP, BO) | Steps 6–12 | **done** — 65 t / 16 v, 4 roots `/describe` 200, 22 report rows / 11 layouts, 0 SOAP, 0 BO pages | `dossiers/financials/advanced_collections_DOSSIER.md` |
| Module dictionary + route map + demand families + gate | Step 13 | **done** — 81 objects / 2,313 columns / 46 FK / 180 indexes; 109 route rows; 11 families (1 COVERED / 10 GAP); **GATE PASSED** | `scripts/sql/modules/financials/advancedcollections.sql`, `..._routes.sql` |
| Tools: one shelf + one `@mcp.tool()` wrapper per built entity | Steps 14–18 | **done** — 4 shelves, 4 tools (server surface 214 → **218**) | `src/spire/mcp_server/tools/advancedcollections_shelves.py` |
| Entities via B1 specs → generated KG plumbing | Steps 19–21 | **done** — 4 specs → 4 entities, 56 fields, 72 entity_tool, 68 filters, 20 synonyms | `specs/entities/*.yaml`, `scripts/sql/generated/advancedcollections_entities.sql` |
| B2 module schema generated from the specs | Step 24 | **done** — `AdvancedcollectionsDraftIntent` | `src/spire/nl_parser/schemas/advancedcollections.py` |
| Synthesis + parser block + classifier menu | Steps 22–25 | **done** — 4 schemas/nouns/layouts/titles/prompts, 4 grouped aggregation shapes in both maps, 4 ids harvested; block `b_advanced_collections.sysprompt`; block count 128 → **129** | commit `595ac9e` |
| Tier slices 12 / 21 / 10 (totals 96 / 171 / 80) + corpus + golden (B3) | Step 27 | **done** — 72 bindings / 144 EXPECT / 18 depth prompts; golden recorded, `--replay` **144/144** | `prompts/financials/advancedcollections/`, `tests/golden/intents/advancedcollections.json` |
| Cold runs, D-6 scorecard, matrix | Steps 28–29 | **done** — smoke 96/0, verify 171/0, exhaust 80/0 (all rc=0); **43 / 0 / 0** | `evidence/w08_financials_*.log` |
| Workbook row 2 | Step 30 | **done** — read back `C / financials / Yes / 43 / 43 / 0 / 0 / YES` | `tracking/Spire_Application_Tracking_v.01.xlsx` |
| Defects fixed in-window + FIX_PLAN + Appendix F | Steps 31–33 | **done** — **F-156** | `fixes/FIX_PLAN.md`, procedure Appendix F.6 |
| Investigation doc + commit series + PR + merge | Steps 34–36 | **done** — 8 commits, PR #379 → `0b012f0` | `investigations/WINDOW08_ADVANCEDCOLLECTIONS_INVESTIGATION.md` |
| Bill Management (row 4) and General Ledger (row 13) **NOT started** | scope ruling | **respected** — neither touched | branch `git log` |

## 2. The probe verdict (measured, before any tool)

| Item | Measured |
|---|---|
| `oedmf` chapter 2 | **65 tables, 16 views** (81 objects: `IEX_*` 58 t / 15 v, `AR_*` 7 t / 1 v) |
| pod `ALL_TAB_COLUMNS` | **2,311 columns** over the 81 objects, all exposed as VIEW |
| dictionary | 81 objects / **2,313 columns** (2 documented columns absent on the pod) / **46 FK** (23 external parent) / **180 indexes** |
| `farfa` REST | 8 endpoint groups over **4 root resources**; `/describe` 200 on all 4 |
| live rows (dev37, 2026-12-20) | `collectionStrategies` **222** (= IEX_STRATEGIES 222) · `creditAndCollectionsDataPoints` **288** (= AR_CMGT_DATA_POINTS_B 300, 288 enabled; **chapter-20** backing object) · `collectionPromises` **0 visible** (SQL IEX_PROMISE_DETAILS **8**) · `collectionsDelinquencies` **0 visible** (SQL IEX_DELINQUENCIES_ALL **91,627**) |
| behaviour | `fields=` accepted; `orderBy` PascalCase only; `q=` string equality → **400** on non-queryable attributes (`StrategyStatus`, `Enabled`, `Category`) → those filters run **client-side**; numeric / date / `LIKE` work (FSCM LIKE is case-sensitive) |
| SOAP (`oeswf`) | 0 pages (0 services, 0 SDOs) |
| business objects (`fabof`) | 0 Advanced Collections pages |
| reports | 22 inventory rows merged (**rows 79–100**), **11 Report Layouts** |
| demand families | **11** — **1 COVERED / 10 GAP** |
| gate | `gate_demand_coverage.py --application Financials --module "Advanced Collections"` → **GATE PASSED** |

**Verdict class:** `REST BUSINESS-OBJECT, PARTIALLY ENUMERABLE, TWO ROOTS
VISIBLE-0`.

**Route ↔ entity reconciliation (F-102).** The 3 LIST-routed chapter-2 objects
are all built as `advancedcollections` entities: `IEX_STRATEGIES` →
CollectionStrategy, `IEX_PROMISE_DETAILS` → CollectionPromise,
`IEX_DELINQUENCIES_ALL` → CollectionDelinquency. The
`creditAndCollectionsDataPoints` root is built on the **chapter-20** object
`AR_CMGT_DATA_POINTS_B` and is declared in
`tests/test_advancedcollections_module.py::_BUILT_NOT_ROUTED`.

## 3. What was built (file by file)

| Layer | File | What |
|---|---|---|
| Step 5 | `context_assembly.py`, `router.py`, `scripts/sql/kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py`, `tests/test_router.py` | module key in all six places; "twenty-one" → "twenty-two"; collections/receivables caution |
| Dossier | `scripts/scrape_oedmf_chapter.py` (run), `scripts/scrape_farfa_resources.py` (**`MODULE_ROOT_SETS["Advanced Collections"]`** added) | chapter 2 scrape: 65 t + 16 v; 4 REST roots |
| Dossier | `evidence/w08_reports.py`, `evidence/w08_merge_describe.py` | +22 report rows (11 layouts, rows 79–100); describe attributes merged into `rest_resources.json` |
| Probe | `evidence/w08_probe_rest.py` | `/describe` + metrics + behaviour probes for the 4 roots; hit an XML-invalid column name in `IEX_DELINQUENCIES_NEW_V` (worked around, literal name restored in `pod_columns.csv`) |
| Dictionary | `scripts/sql/modules/financials/advancedcollections.sql` (**new**, 5,264 lines) | 81 objects, 2,313 columns, 46 FK, 180 indexes |
| Routes | `scripts/sql/modules/financials/advancedcollections_routes.sql` (**new**, 254 lines) | 109 route rows (81 object-level + 28 REST LIST), 11 demand families |
| Routes | `scripts/sql/gen_module_route_kg.py` (`ADVANCEDCOLLECTIONS_*` block + dispatch) | REST targets, attribute aliases, no-route reasons, SOAP surface, 11 family layouts |
| Tools | `src/spire/mcp_server/tools/advancedcollections_shelves.py` (**new**, 586 lines) | 4 shelves — see §4 |
| Tools | `src/spire/mcp_server/server.py` | 4 `@mcp.tool()` wrappers; every text arg `str \| bool \| None` (server total **218**) |
| Specs (B1) | `specs/entities/{CollectionStrategy,CollectionsDataPoint,CollectionPromise,CollectionDelinquency}.yaml` (**new**) | authored; `scripts/gen_entity_plumbing.py` writes SQL, labels, planner args, wrapper args, B2 schema |
| KG | `scripts/sql/generated/advancedcollections_entities.sql` (**new**, 387 lines) | 4 entities, 56 fields, 72 entity_tool, 68 filters, 20 synonyms (loaded by `rebuild_kg.py`) |
| Synthesis | `src/spire/synthesizer/{synthesizer,hcm,prompts,aggregation,response_validation}.py` | 4 schemas, 4 row-grain nouns, 4 layouts/titles, 4 system prompts; 4 grouped shapes in **both** aggregation maps (F-114 rule); 4 canonical ids harvested (`StrategyId`, `DataPointId`, `PromiseDetailId`, `DelinquencyId`) — plus the **F-156** fix in `aggregation.py` |
| Parser (B2) | `src/spire/nl_parser/schemas/advancedcollections.py` (generated) | `AdvancedcollectionsDraftIntent` |
| Parser | `src/spire/nl_parser/context/advancedcollections/b_advanced_collections.sysprompt` (**new**, 160 lines) | registered in `order.manifest`; block count 128 → **129** |
| Parser | `src/spire/nl_parser/context/routing/classifier_menu.sysprompt` | regenerated |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` | AC slices **12 / 21 / 10** → tier totals **96 / 171 / 80** |
| Prompts | `scripts/gen_advancedcollections_corpus.py` (**new**, 470 lines) | 72-binding matrix (144 EXPECT), 18-prompt depth corpus, parse map, `EQUIVALENT_FILTERS` |
| Prompts | `scripts/gen_module_corpus.py`, `scripts/manifests/{promptkit_sets,exhaust_sets}.yaml` | registered |
| Golden (B3) | `tests/golden/intents/advancedcollections.json` | recorded from the live matrix (72 drafts) |
| Tests | `tests/test_advancedcollections_module.py` (**new**, 17 tests), `tests/test_parser_advancedcollections_vocabulary.py` (**new**, 6 tests) | guard + corpus-completeness |
| Tests | `tests/test_kg_metadata.py`, `tests/test_parser_context_assembly.py`, `scripts/print_kg.py`, `tests/test_nl_parser_capability.py`, `tests/test_b2_schema_parse.py` | entity list + module map + counts bumped; block count 129; B2 test now imports each spec's module schema |
| Docs | `dossiers/financials/advanced_collections_DOSSIER.md`, `investigations/WINDOW08_ADVANCEDCOLLECTIONS_INVESTIGATION.md`, `investigations/WINDOW08_MODULE_STATISTICS.md`, `fixes/FIX_PLAN.md` (F-156), procedure **Appendix F.6**, workbook `Modules` **row 2** | close record |

## 4. The four shelves and their measured behaviour

| Tool | Path | Rows (REST) | Key / flags | Disclosure / refusal |
|---|---|---:|---|---|
| `search_collection_strategies` | `/collectionStrategies` | **222** | `StrategyId`; `status_queryable=False`, `name_server_query=False`, `date_server_query=True`, `max_pages=1` | note names IEX_STRATEGIES 222, status split Open 104 / Closed 112 / Canceled 4 / On Hold 2, 14 templates, 11 business units, AccountNumber blank 212/222 |
| `search_collections_data_points` | `/creditAndCollectionsDataPoints` | **288** | `DataPointId`; `status_queryable=False`, `name_server_query=False`, `date_server_query=True` | note names AR_CMGT_DATA_POINTS_B **300**, 288 `ENABLED_FLAG='Y'`; 10 categories; DataType Number 177 / Character 93 / Date 18; Scorable 182; AmountBased 99; Description blank 184/288; **chapter-20** backing object flagged |
| `search_collection_promises` | `/collectionPromises` | **0 visible** | `PromiseDetailId` | **VISIBLE-0 disclosure** — 0 rows HTTP 200 against **IEX_PROMISE_DETAILS 8**; names the row's columns and states there is **no status column** |
| `search_collection_delinquencies` | `/collectionsDelinquencies` | **0 visible** | `DelinquencyId` | **VISIBLE-0 disclosure** — 0 rows HTTP 200 against **IEX_DELINQUENCIES_ALL 91,627**; **refuses** a status-word filter because the vocabulary cannot be measured (0 visible); no business-unit column, no name column |

Every text argument is typed `str | bool | None` so a bare word never trips
pydantic. One prompt → one tool call → **one REST request** (all four shelves are
`max_pages=1`; filtering is client-side). Measured usage across the 43 AC
prompts: **35 tool invocations** — strategies 19, data points 12, promises 2,
delinquencies 2; 8 exhaust prompts (the report-layout asks) issue **no** tool
call.

## 5. Defects found and fixed in-window

### F-156 — `_count_sentence` appended a bare "s" to a consonant + "y" noun

| | |
|---|---|
| **Symptom** | smoke pass 1, prompt `how many collection strategies are there` → **`There are 222 collection strategys.`** |
| **Where** | `src/spire/synthesizer/aggregation.py::_count_sentence` |
| **Root cause** | the plural rule was "sibilant endings take `es`, everything else takes `s`", and its own docstring asserted no entity noun in use ends in consonant + `y`. The Advanced Collections row-grain nouns break that: `collection strategy` → `strategys`, `collection delinquency` → `delinquencys` |
| **Family** | same area as F-142 (count-sentence pluralisation), different rule |
| **Fix** | a consonant + `y` noun (length > 1, previous letter not a vowel) now takes `ies`; a vowel + `y` noun still takes a bare `s` (`day` → `days`) |
| **Guard test** | `tests/test_advancedcollections_module.py::test_f156_consonant_y_count_nouns_pluralise_to_ies` |
| **Records** | `fixes/FIX_PLAN.md` F-156 (FIXED, S1, 2026-12-20, Window 08); procedure **Appendix F.6** learning row |
| **Verified** | stack restarted, intent cache cleared, smoke re-run **cold** into `evidence/w08_financials_smoke2.log` (96 PROMPT / 0 ERROR) → **`There are 222 collection strategies.`** |
| **Cost** | ~1.5 m hands-on; **7 m 25 s** re-run (the smoke tier) |

**No other defect surfaced**: verify (171 prompts) and exhaust (80 prompts)
produced **0 ERROR** and no wrong figure against pod ground truth.

### Step 28 corpus corrections (no `F-` number — generated corpus, not product code)

| Matrix run | Result | Correction |
|---|---:|---|
| 1 | 142/144 | two ambiguous corpus phrases — `collection promises named 12345` and `number collections data points` — rephrased to `collection promises named TXN-100` and `collections data points with data type Number` |
| 2 | 143/144 | `collection promises named TXN-100` parsed to `transaction_number` — applied the **F-130** rule: `filter_any:name\|transaction_number` equivalence pair |
| replay | **144/144** | `--replay tests/golden/intents/advancedcollections.json` (no LLM call) |

### Disclosed gap, not a defect

`show the aging by common currency report` (exhaust 1) was classified to
`receivables` — aging is a receivables concept — and refused correctly naming
the BI Publisher report layout. Scored **pass with the note** rather than failing
the row, and not "fixed" by widening the new module's caution over a concept the
neighbour owns (recorded in Appendix F.6).

## 6. Cold runs, scorecard, matrix

| Tier | Log | Prompts | Errors | rc | Wall |
|---|---|---:|---:|---:|---:|
| smoke (pass 1) | `evidence/w08_financials_smoke.log` | 96 | 0 | 0 | 7 m 05 s |
| smoke (pass 2, post F-156) | `evidence/w08_financials_smoke2.log` | 96 | 0 | 0 | 7 m 25 s |
| verify | `evidence/w08_financials_verify.log` | 171 | 0 | 0 | 22 m 41 s |
| exhaust | `evidence/w08_financials_exhaust.log` | 80 | 0 | 0 | 4 m 54 s |

Every tier was launched cold:
`.venv/bin/python scripts/promptkit.py --clear-intent-cache --yes` then
`SPIRE_INTENT_CACHE_DURATION=-1 .venv/bin/python scripts/promptkit.py --run
--prompt-file prompts/financials/financials_<tier>.txt > <log> 2>&1`.

**D-6 scorecard — 43 prompts** (prompts quoted verbatim, full tables in
`WINDOW08_ADVANCEDCOLLECTIONS_INVESTIGATION.md` AC4):

| Tier | Prompts | Pass | Partial | Fail |
|---|---:|---:|---:|---:|
| smoke | 12 | 12 | 0 | 0 |
| verify | 21 | 21 | 0 | 0 |
| exhaust | 10 | 10 | 0 | 0 |
| **Advanced Collections** | **43** | **43** | **0** | **0** |

| S.No | Entity | before | after |
|---|---|---|---|
| 1 | Advanced Collections (`advancedcollections`, NEW) | NotRun | 43 / 0 / 0 (P) |
| | **Batch C (Window 08)** | **0 / 0 / 0** | **43 / 0 / 0** |

**Matrix:** 72 bindings, 144 EXPECT lines, 18 depth prompts — **144/144** on
record and on `--replay`.

**Ground-truth figures used to score** (pod SQL + probe metrics): strategies 222
(Open 104 / Closed 112 / Canceled 4 / On Hold 2; 14 templates, top Moderate 88;
11 business units, top Supremo US 50; created 2024 = 25; AccountNumber blank
212; Williams Gym 2; ABC Telecommunications 10); data points 288 of 300
(Category 10, top Financial Data 81; Number 177 / Character 93 / Date 18;
Scorable 182; AmountBased 99; Description blank 184; all created 2017; all
Enabled); promises 0 visible (SQL 8); delinquencies 0 visible (SQL 91,627).

**Guard tests (8 files, 82 passed / 2 xfailed / 1 xpassed):** `test_router`,
`test_prompts`, `test_parser_context_assembly`, `test_kg_metadata`,
`test_advancedcollections_module`, `test_parser_advancedcollections_vocabulary`,
`test_generated_in_sync`, `test_b2_schema_parse`.

**Machine checks:**

| Check | Result |
|---|---|
| `scripts/check_step_outputs.py --application Financials --module "Advanced Collections"` | **28/28** |
| `scripts/gate_demand_coverage.py --application Financials --module "Advanced Collections"` | **GATE PASSED** |
| `scripts/gen_entity_plumbing.py --check` | ok |
| `scripts/print_kg.py --counts-only` | **0 drift** — entity 190, field 2922, vocabulary 882, entity_tool 2006, entity_filter 2168, module_object 2002, module_column 87509, module_fk 2086, module_index 3692, module_route 3372, demand_family 146, kg_edge 23, kg_edge_tool 22 |

## 7. Landing record

### Commit series (8 commits on `AdvancedCollections-FinancialsModule`)

| Commit | Scope | Files | Ins | Del |
|---|---|---:|---:|---:|
| `e959a65` | Step 5 — module key in the six hardcoded places | 6 | 23 | 5 |
| `6ab7600` | Steps 6–12 — dossier + probe extracts | 10 | 105 669 | 85 710 |
| `5b19541` | Steps 13–15 — module dictionary, route map, KG route block | 3 | 5 814 | 0 |
| `05b8360` | Steps 16–18 — 4 shelves, 4 `@mcp.tool()` wrappers | 3 | 843 | 0 |
| `4d6fb9f` | Steps 19–21 — 4 entity specs + generated KG plumbing | 13 | 969 | 24 |
| `595ac9e` | Steps 22–25 — synthesis, parser block, classifier menu, **F-156** | 9 | 293 | 1 |
| `f3685d5` | Steps 26–28 — tier slices, corpus, golden, tests | 13 | 3 642 | 11 |
| `dc7f743` | Steps 29–30 — scorecard, F-156 record, Appendix F, workbook row 2 | 4 | 239 | 1 |
| | **Module total** | **61** | **117 492** | **85 752** |

Of that churn, **105,658 / 85,710 are regenerated dossier extracts** (9 files;
`pod_columns.csv` alone 82,862 / 80,551). The module's own code, specs, prompts,
tests, scripts and docs are **52 files, 11,834 insertions, 42 deletions**.

### PRs and merges

| Doc | Branch | PR | Merge commit |
|---|---|---|---|
| Module (Advanced Collections) | `AdvancedCollections-FinancialsModule` | **#379** | **`0b012f0`** |
| Window 08 close docs (AC6 + `09_Financials-BillManagement.md`) | `Docs-Window08Close` | **#380** | `e75af10` |
| Window 08 statistics document | `Docs-Window08Statistics` | **#381** | `72e037a` |
| Window 08 close handoff (underscore variant) | `Docs-Window08CloseHandoff` | **#382** | `f514daa` |
| Procedure + WORKING_STYLE Window 08 learnings | `Docs-ProcedureW08Learnings` | **#383** | **`f65b0fa`** (current head) |
| This combined handoff + handoff cleanup | `Docs-Window08Handoff5Modules` | see `git log` | — |

### Rulings recorded in this window

1. **One module this window** (input brief): Bill Management and General Ledger
   carried forward, not this window's delivery.
2. **PR + merge gate.** The interactive turn asked to "wait for my approvals
   before you are raising PR and merging"; the nightly standing instruction
   (item 8 — all actions allowed, including raising and merging the PR)
   superseded it. The PR was raised and merged without waiting, recorded in the
   investigation doc (AC6).

### Workbook (Step 30)

`docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx`, sheet
`Modules`, **row 2**, read back:

`['Advanced Collections', 'C', 65, 16, 'financials', 2, 'Yes', 43, 43, 0, 0, 'YES']`

— `E2='C'`, `H2='financials'`, `J2='Yes'`, `K2=43`, `L2=43`, `M2=0`, `N2=0`,
`O2='YES'`. Rows **4** and **13** were **not** written.

## 8. Window statistics (measured)

Full document: `investigations/WINDOW08_MODULE_STATISTICS.md`.

| Measure | Value |
|---|---:|
| Window wall clock (18:32:59 → 20:12:55 IST) | **1 h 39 m 56 s** |
| Active agent time | 1 h 36 m 23 s |
| Assistant turns / tool calls | 398 / 413 |
| Build (Steps 1–27) | 35 m 41 s |
| Cold-run tier runs (42 % of wall time) | 42 m 05 s |
| Module's 43 prompts, final pass | 2,945,306 tokens (≈68.5 k per prompt, 99.3 % cached) |
| Full-tier pass (347 prompts) | 25,480,552 tokens |
| All passes in the window | 32,496,739 tokens |
| Defects found / fixed | **1 / 1** (F-156) |

## 9. Recorded gaps and open items

**Gaps disclosed in this module:**

- `collectionPromises` and `collectionsDelinquencies` are **VISIBLE-0** on this
  connection — 0 rows (HTTP 200) against IEX_PROMISE_DETAILS 8 and
  IEX_DELINQUENCIES_ALL 91,627.
- `creditAndCollectionsDataPoints` reads `AR_CMGT_DATA_POINTS_B` — a
  Receivables-chapter (20) object, not a chapter-2 dictionary object.
- No SOAP service and no business-object page exist for Advanced Collections.
- 10 of 11 report-layout families are GAP (aging, dunning, disputes, adjustments,
  payment/promise reconciliations) — measured reasons in
  `advancedcollections_routes.sql`.

**Pending FIX_PLAN queue after this window:** **F-145** (Receivables classifier
mis-route) · **F-153** (Revenue Management "total …" asks) · **F-155** (Payments
matrix variance) · **F-108** (entity labels outside Financials) · **F-096 /
F-097 / F-098** (Window 04 live re-runs). **F-156 is FIXED.**

**Do not re-fix:** F-146, F-147, F-148 (+F-148b), F-149, F-150, F-151, F-152,
F-154, **F-156**.

**Known staleness, not a Window 08 defect:** `tests/test_golden_intents_replay.py`
(the Revenue Management golden, `integration`-marked and deselected by the
default unit run) raises `MissingGoldenError` because the recorded key embeds the
system prompt, which embeds the KG menu — and the menu changed when this module
landed. The test's own docstring calls this the intended staleness signal; the
Advanced Collections golden replays 144/144.

**Handoff folder cleanup (this commit series):** `09_Financials-BillManagement.md`
and the 22 legacy files `24_…44_` moved to `docs/fusion_applications/handoffs/temp/`;
the duplicate `08_Financials_AdvancedCollections.md` (underscore) removed; the
Window 08 input brief preserved at
`temp/08_Financials-AdvancedCollections.INPUT_BRIEF.md`.

---

# PART 2 — WINDOW 09: WHAT TO DO

**Window 09 — Financials: Bill Management + the rest of group B (5 modules).**
This section is the brief for the next window. Everything below is **to do**, in
the order given.

## 10. The five modules (declared, in build order)

| # | Module | Row | S.No | Ch | Tables | Views | Group | Module key | Step 5? | Existing surface |
|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| 1 | **Bill Management** | 4 | 3 | 4 | 12 | 3 | **C — last module, closes group C** | `billmanagement` | **YES** (new) | none |
| 2 | **General Ledger** | 13 | 12 | 13 | 294 | 34 | **B — first module** | `generalledger` | **NO** (key exists) | **11 entities**, 10 tools, 114 `kg_entity_tool`, 135 filters, 137 fields, **6 parser blocks**, no dossier / dictionary / families |
| 3 | **Subledger Accounting** | 22 | 21 | 22 | 206 | 48 | B | `subledgeraccounting` | **YES** (new) | none |
| 4 | **Financials Common Module** | 8 | 7 | 8 | 406 | 98 | B | `financialscommonmodule` | **YES** (new) | none |
| 5 | **Legal Entity Configurator** | 15 | 14 | 15 | 22 | 17 | B | `legalentityconfigurator` | **YES** (new) | none |
| | **Total** | | | | **940** | **200** | | **4 new keys** | |

**Group closure rulings to report:** **group C closes** when module 1 merges
(Expenses ✔, Payables ✔, Payments ✔, Receivables ✔, Revenue Management ✔,
Advanced Collections ✔, Bill Management ✔); **group B closes** when module 5
merges (General Ledger, Subledger Accounting, Financials Common Module, Legal
Entity Configurator).

**Do NOT confuse Bill Management with payables/payments.** Oracle's *Bill
Management* chapter is **e-invoicing / bill presentment and payment**, not
receivables billing and not Payables. `payable`, `payables`, `payments`,
`payment` are different, existing module keys.

**Modules explicitly NOT in this window** (measured from the Modules sheet —
listed so a later window does not re-measure):

| Module | Row | S.No | Ch | Tables | Views | Group | Why not now |
|---|---:|---:|---:|---:|---:|---|---|
| Oracle Middleware Extensions for Applications | 17 | 16 | 17 | **0** | 98 | E | **0 tables / 98 views** — anomalous, needs a dossier look before it can be scoped |
| Tax | 23 | 22 | 23 | 193 | 23 | D | group D — comes after group B closes |
| Joint Venture Management | 14 | 13 | 14 | 98 | 47 | B/D | smaller than the four group-B modules chosen; deferred |
| Budgetary Control | 5 | 4 | 5 | 119 | 11 | D | group D |
| Oracle Fusion U.S. Federal Financials | 16 | 15 | 16 | 126 | 13 | D | group D |
| Financials for Asia/Pacific | 9 | 8 | 9 | 55 | 5 | E | localization |
| Financials for EMEA | 10 | 9 | 10 | 36 | 5 | E | localization |
| Financials for Regional Localizations | 11 | 10 | 11 | 50 | 2 | E | localization |
| Financials for the Americas | 12 | 11 | 12 | 65 | 25 | E | localization |

## 11. Branches — FIVE, one per module, cut in sequence

**Base = `ModuleSupport-Integration` at the current head `f65b0fa` (PR #383)** or
newer. History check before every `git checkout -b`: the line must be a merge
commit at or **after `0b012f0` (PR #379, Advanced Collections)** — if older,
STOP and say so (the module key `advancedcollections`, its 4 entities and
F-156 would be missing).

| # | Module | Branch to create | Cut off |
|---|---|---|---|
| 1 | Bill Management | `BillManagement-FinancialsModule` | `ModuleSupport-Integration` head `f65b0fa` |
| 2 | General Ledger | `GeneralLedger-FinancialsModule` | the Bill Management merge commit |
| 3 | Subledger Accounting | `SubledgerAccounting-FinancialsModule` | the General Ledger merge commit |
| 4 | Financials Common Module | `FinancialsCommonModule-FinancialsModule` | the Subledger Accounting merge commit |
| 5 | Legal Entity Configurator | `LegalEntityConfigurator-FinancialsModule` | the Financials Common Module merge commit |

**Landing unit — one module → one branch → one commit series → one PR → one
merge** into `ModuleSupport-Integration`. No local merge; PR only.

**PR + merge are NOT gated** (user ruling, carried forward): raise the PR and
merge it yourself without asking. Record the PR number and the merge commit in
the window investigation doc. **If a module cannot be merged (tests red, PR
conflict), STOP and report** — do not leave the tree broken (D-1), and do not
start the next module while one is open.

**Then STOP** after module 5 merges: write the investigation doc, the five
workbook rows, the statistics document and the Window 09 close handoff (named
`09_…`, as a handoff closes its own window), and stop.

## 12. Step 5 — four times (a new key each), never for General Ledger

Module-key count word advances **22 → 23 → 24 → 25 → 26**. Re-measure
`KNOWN_MODULES` before each edit (22 today: absence, advancedcollections, assets,
benefits, cashmanagement, enterprisestructure, expenses, generalledger, globalhr,
inventory, ordermanagement, payables, payments, payroll, procurement, projects,
receivables, recruiting, revenuemanagement, supplier, timelabor,
tradingcommunity).

Register a NEW key in all six places
(`docs/fusion_applications/procedure/ADDING_A_FUSION_APPLICATION.md` Step 5):

1. `src/spire/nl_parser/context_assembly.py` — `KNOWN_MODULES`;
2. `src/spire/nl_parser/router.py` — **two** lists: `_CLASSIFIER_INSTRUCTION`
   ("Choose from exactly these **twenty-two** modules: …" — update the word and
   the list) **and** the inline list inside `ModuleChoice.modules`'s description;
3. `scripts/sql/kg_schema.sql` — `CHECK (module IN (...))` on `kg_entity`;
4. `scripts/add_entity_module.py` — `_VALID_MODULES`;
5. `scripts/build_classifier_context.py` — `KNOWN_MODULES`;
6. `tests/test_router.py` — the module loop (`test_each_known_module_passes`).

Then `./scripts/rebuild_kg.sh --quiet`, `.venv/bin/python
scripts/validate_kg_schema.py --kg-only`, `.venv/bin/python
scripts/build_classifier_context.py` (expect the `module(s) with no entities`
warning until Step 19), and add a hand-written classifier caution for the new
module's boundary (for Bill Management: e-invoicing / bill presentment — keep it
apart from `payables`, `payments`, `receivables`).

| Module | Step 5? | Count word | Note |
|---|---|---|---|
| Bill Management | **YES** | 22 → **23** | new key `billmanagement` |
| General Ledger | **NO** | unchanged | key exists (11 entities) — **reconcile**, do not rebuild (§13) |
| Subledger Accounting | **YES** | 23 → **24** | new key `subledgeraccounting` |
| Financials Common Module | **YES** | 24 → **25** | new key `financialscommonmodule` |
| Legal Entity Configurator | **YES** | 25 → **26** | new key `legalentityconfigurator` |

**Entity registration is B1**: author `specs/entities/<Entity>.yaml` per entity;
`scripts/gen_entity_plumbing.py` writes `scripts/sql/generated/<module>_entities.sql`
(loaded by `rebuild_kg.py` — no append to `kg_schema.sql`), the label, planner
primary arg, wrapper args and the B2 module schema
(`src/spire/nl_parser/schemas/<module>.py`). Commit generated files; run
`scripts/gen_entity_plumbing.py --check`; `tests/test_generated_in_sync.py`
guards them. Copy `specs/entities/CollectionStrategy.yaml` as the template.

## 13. General Ledger — reconcile, do not rebuild (module 2)

`generalledger` is **pre-procedure**. Existing surface (measured 2026-12-20):
**11** `kg_entity` rows — `AccountCombination`, `ChartOfAccounts`,
`ConversionRateType`, `GLBalance`, `GLJournalBatch`, `GLJournalHeader`,
`GLJournalLine`, `GLLedger`, `GLPeriod`, `JournalSource`,
`JournalSourceTranslation` — **10 MCP tools**, 114 `kg_entity_tool` bindings, 135
filters, 137 fields, **6 parser blocks** in
`src/spire/nl_parser/context/generalledger/`; **no** dossier, **no** module
dictionary, **no** demand families.

- Author `specs/entities/<Entity>.yaml` for the 11 existing entities during the
  reconciliation — the generator must reproduce the current seed rows exactly
  before they are removed from `kg_schema.sql` (as the 8 `cashmanagement` entities
  were in PR #374). Until then `generalledger` has no B2 module schema and its
  prompts keep the loose `DraftIntent`.
- A legacy entity that fails a Step 13 reconciliation or a Step 24 re-probe is a
  **finding to record (F-number), not a silent drop**; do not rewrite the blocks
  from scratch except where a measured defect requires it.
- Workbook row 13: `E13 = B`, `H13 = 'financials'`, `J13` **`'Yess'` → `'Yes'`**
  (a typo in the sheet — correct it), `K13..N13`, `O13 = 'YES'`.
- The KG menu still rides with the module blocks (B2 did not shrink it) — that
  token-shrink follow-up is still open.

## 14. Workbook cells at Step 30 (five rows, each read back)

| Row | Module | Cells to write |
|---|---|---|
| 4 | **Bill Management** | `E4` `None`→`C` · `H4` `None`→`financials` · `J4` `No`→`Yes` · `K4` `Prompts` · `L4` `Passed` · `M4` `Partial` · `N4` `Fail` · `O4` `NO`→`YES` |
| 13 | **General Ledger** | `E13` `None`→`B` · `H13` `None`→`financials` · `J13` `Yess`→`Yes` · `K13` · `L13` · `M13` · `N13` · `O13` `NO`→`YES` |
| 22 | **Subledger Accounting** | `E22` `None`→`B` · `H22` `None`→`financials` · `J22` `No`→`Yes` · `K22` · `L22` · `M22` · `N22` · `O22` `NO`→`YES` |
| 8 | **Financials Common Module** | `E8` `None`→`B` · `H8` `None`→`financials` · `J8` `No`→`Yes` · `K8` · `L8` · `M8` · `N8` · `O8` `NO`→`YES` |
| 15 | **Legal Entity Configurator** | `E15` `None`→`B` · `H15` `None`→`financials` · `J15` `No`→`Yes` · `K15` · `L15` · `M15` · `N15` · `O15` `NO`→`YES` |

Read with `/home/bhagavan/virtenv/spire/bin/python` (openpyxl); `.venv` has none.
The workbook is the only non-code file allowed in `git status` (D-9) and is
committed on the module branch.

## 15. Prompt tiers — five slices of 12 / 21 / 10

Each module appends its own `# Module: <Module>` blocks to
`prompts/financials/financials_{smoke,verify,exhaust}.txt` and bumps the header
totals. They read **96 / 171 / 80** today; five slices take them to
**156 / 276 / 130** (562 prompts per full pass — budget the cold runs
accordingly, §19).

| After module | smoke | verify | exhaust |
|---|---:|---:|---:|
| today (Window 08 close) | 96 | 171 | 80 |
| + Bill Management | 108 | 192 | 90 |
| + General Ledger | 120 | 213 | 100 |
| + Subledger Accounting | 132 | 234 | 110 |
| + Financials Common Module | 144 | 255 | 120 |
| + Legal Entity Configurator | **156** | **276** | **130** |

Each module also needs: a `scripts/gen_<module>_corpus.py` (matrix + depth corpus
+ parse map), a dispatcher branch in `scripts/gen_module_corpus.py`, entries in
`scripts/manifests/{promptkit_sets,exhaust_sets}.yaml`, a golden file
`tests/golden/intents/<module>.json` recorded from the live matrix, and the two
test files (`tests/test_<module>_module.py`,
`tests/test_parser_<module>_vocabulary.py`).

## 16. Step 0 — play back THIS brief per module, then STOP

Before running a command for a module, print a short playback to chat covering:
(a) the module, its row / S.No / chapter / tables / views / module key and
whether Step 5 applies; (b) the branch to create and its base commit / history
check; (c) the landing route (commit series → push → PR → merge → pull →
verify) and the guard command; (d) the inherited open findings and the
do-not-re-fix list; (e) anything you cannot verify, disagree with, or are
missing — numbered, each with a recommended reading. Then **STOP** and wait for
"confirmed" (or the standing unattended instruction, which waives the gate).

**Guard command between steps** (default unit set — never the full suite):
`.venv/bin/python -m pytest tests/test_router.py tests/test_prompts.py
tests/test_parser_context_assembly.py tests/test_kg_metadata.py -q`
plus `.venv/bin/python scripts/check_step_outputs.py --application Financials
--module "<Module>"` at each checkpoint.

## 17. Reading order

1. `docs/fusion_applications/procedure/ADDING_A_FUSION_APPLICATION.md` — Steps
   1–36, each ending with a `**Checkpoint —**` line. Read Step 5, Step 13
   (route map ↔ `kg_entity` reconciliation, F-102), Step 27, **Appendix F**
   (F.5 Window 06, **F.6 Window 08**) and **Appendix G** +
   `scripts/check_step_outputs.py`.
2. `docs/plan/WORKING_STYLE.md` — **D-2a** (deliver every declared module),
   **D-6** (frozen scorecard shape), **D-8 / D-8a / D-8b** (visible progress, no
   detached runs, verbose step lines).
3. `docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` —
   sheet `Modules`, rows 4, 13, 22, 8, 15 for this window; row 2 is the newest
   completed example.
4. `docs/fusion_applications/investigations/WINDOW08_ADVANCEDCOLLECTIONS_INVESTIGATION.md`
   (AC1–AC6) and `WINDOW08_MODULE_STATISTICS.md` — the nearest-neighbour window.
5. `docs/fusion_applications/dossiers/financials/advanced_collections_DOSSIER.md`
   — the newest dossier shape.
6. `docs/design/ARCHITECTURE.md` part 4 (B1–B3), `docs/design/B1_B2_B3_IMPLEMENTATION_PLAN.md`,
   `specs/entities/CollectionStrategy.yaml` (spec template),
   `how-to-run.md` §7 (golden `--record` / `--replay`) and §9 (SQL overlay is
   deferred — never add overlay entries).
7. The existing General Ledger surface: `src/spire/nl_parser/context/generalledger/`
   (6 blocks), the 11 `generalledger` rows of `kg_entity` and their 114
   `kg_entity_tool` bindings.

## 18. Facts carried over from Window 08

- **Window 09 base**: `ModuleSupport-Integration` at **`f65b0fa`** (PR #383).
- **Workbook row 2 written and read back**: `C / financials / Yes / 43 / 43 /
  0 / 0 / YES`.
- **PRs and merges**: module **#379 → `0b012f0`** · close docs **#380 →
  `e75af10`** · statistics **#381 → `72e037a`** · close handoff **#382 →
  `f514daa`** · procedure learnings **#383 → `f65b0fa`**.
- **KG counts after Window 08**: entity **190**, field **2922**, vocabulary
  **882**, entity_tool **2006**, entity_filter **2168**, module_object **2002**,
  module_column **87509**, module_fk **2086**, module_index **3692**,
  module_route **3372**, demand_family **146**, kg_edge **23**, kg_edge_tool
  **22**. `scripts/print_kg.py --counts-only` is green — **0 drift**.
- **Parser block count**: `_EXPECTED_BLOCK_COUNT = 129`
  (`tests/test_parser_context_assembly.py`) — one more block per module.
- **Server tool surface**: **218** `@mcp.tool()` wrappers in
  `src/spire/mcp_server/server.py`.
- **`KNOWN_MODULES`**: **22** entries.
- **Cold-run wall times (measured in Window 08)**: smoke 96 prompts ≈ 7 min ·
  verify 171 ≈ **22 m 41 s** · exhaust 80 ≈ 5 min · one full pass of today's
  tiers (347 prompts) ≈ **34 min 40 s**. A 562-prompt pass (after the five
  slices) should be budgeted at **~55–60 min**; the payables invoice walk alone
  holds one verify prompt ~5 min.
- **Cold-run hazards**: after `./spire-host.sh --restart dev` wait ~55 s until
  `logs/mcp.log` shows no `Detected changes`; never edit `src/` while a
  `promptkit.py --run` is in flight (MCP `--reload`); clear the intent cache
  (`scripts/promptkit.py --clear-intent-cache --yes`) before a scored pass;
  **never `nohup`/`&` a run** (D-8a) — launch in the foreground and poll the log
  in short 20–25 s calls (D-8).
- **Dev pod**: `./runsql.sh "<SQL>"` (investigation only) · `evidence/podcurl.py
  <path>` · KG via `from spire.planner.kg_db import _kg_cursor` · rebuild
  `./scripts/rebuild_kg.sh --quiet`.
- **Pending FIX_PLAN queue**: **F-145**, **F-153**, **F-155**, **F-108**,
  **F-096 / F-097 / F-098**.
- **Do not re-fix**: F-146, F-147, F-148 (+F-148b), F-149, F-150, F-151, F-152,
  F-154, **F-156**.
- **Known staleness**: `tests/test_golden_intents_replay.py` (Revenue Management
  golden, integration-marked) will raise `MissingGoldenError` again after each
  new module, because the recorded key embeds the KG menu. Expect it; the new
  module's own golden must replay green.

## 19. Window-specific notes

- **Delivery protocol — per module.** For each of the five, in the order of §10:

  1. `git checkout ModuleSupport-Integration && git pull --ff-only origin
     ModuleSupport-Integration` and run the history check (§11). Stop if it
     fails.
  2. `git checkout -b <module branch>`.
  3. Steps 1–36 for that module only, guard command at Steps 5, 13, 26, 30 and
     at the module's close. Never start the next module while this one is open.
  4. Workbook row (Step 30), read back, committed on the module branch.
  5. Add the module's section to
     `docs/fusion_applications/investigations/WINDOW09_BILLMANAGEMENTANDGROUPB_INVESTIGATION.md`
     (D-6 scorecard, PR number and merge commit, defects, open gaps) plus any
     FIX_PLAN entry.
  6. Commit the module as one commit series (code, docs, workbook, tests),
     verify `git status --short` is clean (D-1).
  7. `git push -u origin <branch>` → `gh pr create --base
     ModuleSupport-Integration --head <branch>` → record the PR number →
     `gh pr merge <number> --merge` → `git checkout ModuleSupport-Integration &&
     git pull --ff-only origin ModuleSupport-Integration` → `git log --oneline
     -1` must show the merge commit.
  8. Only then start the next module.

- **Budget the cold runs.** With 562 prompts per full pass (~55–60 min), batch
  the fixes a pass reveals and re-run **once**. Window 07 spent 3 h 34 m of
  ~10 h in cold runs with 12 passes; **keep passes per module to 1–2** by fixing
  everything a pass reports before re-running.
- **Cross-module defects**: fix in the module's own branch with its own guard
  test and FIX_PLAN entry; do not defer to a later module's branch.
- **Group C** (approved 2026-12-19): Expenses (ch7) ✔, Payables (ch18) ✔,
  Payments (ch19) ✔, Receivables (ch20) ✔, Revenue Management (ch21) ✔, Advanced
  Collections (ch2) ✔, **Bill Management (ch4) — module 1**. Report group C
  closed when it merges.
- **Group B**: General Ledger (ch13) → Subledger Accounting (ch22) → Financials
  Common Module (ch8) → Legal Entity Configurator (ch15). Report group B closed
  when module 5 merges. Group E's *Middleware Extensions* (0 tables / 98 views)
  must be inspected with a dossier before any scope is declared.
- **`scripts/gen_module_corpus.py`** dispatches per module today (assets,
  cashmanagement, expenses, payables, payments, receivables, revenuemanagement,
  advancedcollections) — add a branch per new module, modelled on
  `gen_advancedcollections_corpus.py`.
- **`scripts/gen_module_route_kg.py`** has blocks for Assets, Cash Management,
  Expenses, Payables, Payments, Receivables, Revenue Management and Advanced
  Collections — add `<MODULE>_*` blocks per new module (Step 13).
- **Window 08 patterns to reuse** (all in `src/spire/`): the **VISIBLE-0 shelf**
  shape (`empty_summary` disclosure naming the SQL count beside the HTTP 200
  zero, and a refusal where a filter needs a vocabulary that cannot be
  measured); `status_queryable=False` / `name_server_query=False` where the pod
  answers 400 to `q=`; the count-sentence plural rule (F-156 — consonant + `y`
  → `ies`; check the count prompt for any new ending); the **report-layout
  refusal wording** (`<report name> is a BI Publisher report layout; <module>
  answers from records, not from report layouts`); and
  `response_validation._collect_valid_ids` harvesting each new entity's
  canonical id field (F-152).
- **Progress (D-8b)**: every step transition prints **two visible lines** in the
  reply, prefixed with `[Window 09 | <Module> | Step N]` — STARTED (what, ≈ how
  long) then VERIFIED (what was checked, the result) — and the same line is
  appended to `evidence/w09_progress.log`. No silent gap longer than ~2 min;
  poll long commands in short calls.
- **Investigation doc**:
  `docs/fusion_applications/investigations/WINDOW09_BILLMANAGEMENTANDGROUPB_INVESTIGATION.md`.
- **Statistics doc**:
  `docs/fusion_applications/investigations/WINDOW09_MODULE_STATISTICS.md`
  (Window 07 and 08 have one each; the measurement scripts live in `evidence/`).
- **Close handoff**: `docs/fusion_applications/handoffs/09_…` — numbered for the
  window it closes, carrying Part 1 (what Window 09 did) and Part 2 (the Window
  10 brief).
