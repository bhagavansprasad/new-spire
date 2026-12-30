# Adding a Fusion application to SPIRE — the complete procedure

**Purpose:** the repeatable procedure for taking **one Oracle Fusion
application** (e.g. Financials, Procurement, HCM) from *documented in Oracle's
books* to *supported in SPIRE*. The application is the deliverable; the module
is the unit of execution. The application is added **one module at a time**, in
approved groups, and is supported only when every module it lists has cleared
the module definition of done.

**Audience:** the person (or window) adding an application — or continuing the
module work inside it. Read it once, then work from the step headings. The
application is the tracking/reporting unit; the module is the inner loop's
unit; the KG rows inside a module are still keyed by **entity** (a schema fact —
see *Architecture*). A module may span **more than one window** — the scope
decided in Step 3 follows the module until it is done.

**Origin:** distilled from Windows 20–44 plus the Financials application
procedure. Every rule below was paid for by a defect that recurred or cost a
window. Where a fact is a pod measurement it carries its source (e.g. "measured
Window 42 on dev37").

**Read in this order:** *Application vs module* → *Inputs* → *Output and
artefacts* → *Steps at a glance* → *Architecture*, then the steps (groups A–I,
Steps 0–36) and **group J (Steps 37–42, cross-module integration)** — J runs
*inside* every module window, not at the end of the application. Before any bug
fix read **section H** (the nine questions) and before the cold run walk
**Appendix I** (the recurring defect families); **Appendix F** is the per-window
history behind them. The measured record is in the same folder:
`FINANCIALS_BUG_LEDGER.md` (every defect, grouped) and `REPEAT_FIX_POC.md` (the
three worked proofs).

**Cross-module integration is part of the module window (Section J, added after
the Windows 12–17 cross-module wave).** The joins a module creates are measured
during discovery (Step 37), declared in the KG as the module is built (Step 38),
swept against every module already added (Step 39), guarded before the cold run
(Step 40), written into the prompt set in the same window (Step 41) and closed
with the matrix (Step 42). Do **not** leave them for an end-of-application
cross-module run: that wave cost six windows (F-190…F-200, Appendix F.8).

**The design rules are binding and come first.** `docs/plan/WORKING_STYLE.md`
opens with *Design rules — SPIRE architecture*: SPIRE is **prompt → data** over
the REST API and a few SOAP APIs only; **no SQL at runtime** (no generation,
no execution, no SQL backend target); a missing join is composed **locally
across the allowed endpoints**; every table/column/view of the module is
plotted; prompts are written in SPIRE's own vocabulary. Read those rules before
following any step here — where the two disagree, the rules win.

**Every step ends with a `**Checkpoint —**` line.** It names the artefacts (paths)
and the commands that must be true before the next step starts — a window that
cannot show them is not done with that step. The full output table is
**Appendix G**; `scripts/check_step_outputs.py` checks the machine-checkable
subset against a module (Window 04 added both, because three output groups
were silently skipped and only found at the close-out recheck).

**Every step transition is printed, not just logged (D-8c).** Each step prints
three lines — `[HH:MM:SS | W<NN> | <Application> | <Module> | Step N of 42 | STARTED]`,
then `IN PROGRESS`, then `CLOSED` — and **the whole step table is re-printed in
the same reply**, so the latest message always says which application, module
and step is running and what is finished. Every line is also appended to
`evidence/wNN_progress.log`. A bug fix prints its own `FIXING` / `FIXED` line
naming the F-NNN. See `docs/plan/WORKING_STYLE.md` D-8c.

**Two levels — read this before anything else:**

---

## Application vs module — the unit of work

| Level | What it is | Example (Financials) | Where it lives |
|---|---|---|---|
| **Application** | what this procedure delivers: one Oracle Fusion application, its whole module list and grouping | Financials — 22 modules | the tracking workbook (`Applications`, `Modules`, `Status`, `Pillar_Summary`) |
| **Group** | a logical bundle of the application's modules, used to sequence the work; the grouping rule is ours | e.g. record-to-report, procure-to-pay, order-to-cash | `Modules` `Group` column |
| **Module** | the unit of execution: one Fusion sub-area with its REST resource(s), table(s)/view(s) and entities | Payables, Receivables, Tax | KG (`kg_entity.module`) and the six hardcoded module places (Step 5) |
| **Entity** | the query target: one row in `kg_entity` + `kg_entity_tool` | `APInvoice` | KG |

Rules of the two levels:

1. **This document is application-level and permanent.** It describes how to
   add a Fusion *application*. The module loop (Steps 1–36) is the inner loop
   and is run once per module — the module procedure is not re-derived per
   application.
2. **The application has a declared inventory.** Every module the application's
   Oracle books list is recorded in `Modules` (Tables, Views,
   `In_SPIRE`, `TOC_Chapter`) and rolled up on `Applications` **before** any build
   starts — Step 3.
3. **The modules are grouped before the build.** The grouping rule is free
   (business flow, Oracle chapter order, sub-area family). The agent **proposes**
   the grouping and **waits for the user's approval**; the approved groups (and
   the rule that produced them) are recorded in the workbook.
4. **Adding is per group, not per module forever.** Work through the groups;
   inside a group, work through its modules with the module loop. Adding a module
   is a **one-time setup** — the work is done once and is not repeated for another
   application that shares its schema source (`Shares_With` on `Applications`,
   Module_Count 0 means: use the parent's module list).
5. **The application is supported** only when every module in every group has
   cleared the *module* definition of done — see *What "supported" means*.
6. **Bootstrap (the first application).** The first time, the work is opened
   with **one module as a single group** — a pilot that proves the procedure end
   to end — and the remaining groups follow. Opening with a single module is a
   bootstrap choice, not the operating model: the groups are then worked as a set.

### New prompts arriving after the baseline set

The prompt set (Step 27) is a **sample of demand**, not a fence around coverage.
It says which questions are asked; it does not say which questions may be asked.
A prompt that the baseline set does not contain is handled like this:

1. **It is a defect, not a gap.** A refusal where an SME could answer (the
   prompt names a real record, filter or date window) is a **defect** — see the
   SME rule. It is never closed as "not in the prompt set".
2. **Coverage is inventory-driven, not prompt-driven.** Per module, the query
   targets come from the module's table / REST-resource list (Step 3 inventory,
   dossier in Step 6), **not** from the prompt file. The prompt set never
   shrinks what a module must cover (module DoD items 2–5).
3. **The route (Step 31 diagnose → entity-sized work):**
   - entity + argument + filter already exist ⇒ fix the layer that failed
     (parser, filter mapping, synthesis, renderer) and cold-run the prompt;
   - the argument or entity does not exist yet ⇒ add it as **entity-sized work**
     inside the module (Steps 13–33), then cold-run the prompt;
   - the prompt names an object the pod cannot expose ⇒ disclose the gap with
     the measured reason (rule 5), not a guess.
4. **Record it.** Add the prompt to the workbook row and, where the set is the
   baseline (`prompts/<application>/…`), add it to the matching tier file with
   its `# Report:` / `# Source:` header, or note it as a new prompt without a
   report citation.

**Sizes of work — read *Architecture* before choosing a window:**

| Case | What it is | Cost |
|---|---|---|
| **Entity inside an existing module** | the module already exists (e.g. `payables`, `inventory`); you add one entity to it | entity-sized: Steps 13–33 for one entity, no module registration |
| **New module** | no module exists yet (e.g. adding `tax`, `assets`, or a `manufacturing` module the first time) | module-sized: the six hardcoded module edits (Step 5) come **first**, then the module dossier and the entity loop |
| **New application** | no application is supported yet (Financials first): the inventory and groups are declared (Step 3), then the module loop runs per module, group by group | application-sized: Step 3, then **one module-sized pass per module** — the first application is opened with one module as a single group (bootstrap, rule 6) |

**Companion documents (do not duplicate; cite them):**

| Document | What it covers |
|---|---|
| `docs/fusion_applications/reference/financials_application.md` | the navigation map to Oracle's Fusion 26D books (`oedmf` Tables and Views, `farfa` REST API, `fabof` Business Objects, `oeswf` SOAP, plus the shared `applications-common` books). The input catalogue for Step 6. |
| `docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` | the application inventory: `Applications`, `Modules` (module, `Group`, Tables, Views, `In_SPIRE`), `Status`, `Pillar_Summary`. The record Step 3 reads and writes. |
| `docs/fusion_applications/reference/SCHEMA_DISCOVERY_METHOD.md` | the full SQL schema-discovery method (three layers, the exact queries, worked four-module example) |
| `docs/plan/WORKING_STYLE.md` | behaviour, editing mechanics, D-2a / D-5 / D-6 / D-8a — **the one Fusion-application companion that stays outside this folder** |
| `docs/reference/spire_fusion_endpoints_reference.md` | the Fusion quirks catalogue + copy-paste curls (source of most pod traps) |
| `docs/design/ARCHITECTURE.md` | pipeline shape, components |
| `docs/fusion_applications/fixes/FIX_PLAN.md` | the working defect ledger (F-NNN entries) and the live fix queue |
| `docs/fusion_applications/procedure/FINANCIALS_BUG_LEDGER.md` | the collected record of every Financials defect, grouped by what the user saw and by repetition family (Part 5). Read it with Appendix I |
| `docs/fusion_applications/procedure/REPEAT_FIX_POC.md` | the three worked proofs (F-165, F-202, F-206) — what we did before, why the bug came back, the control run that proves the fix is general |

**Where the Fusion-application documents live — everything under this folder**
(one level of subfolders; nothing Fusion-application-related lives elsewhere):

| Folder | Holds |
|---|---|
| `procedure/` | this procedure, the bug ledger `FINANCIALS_BUG_LEDGER.md` and the repeat-fix proofs `REPEAT_FIX_POC.md` |
| `dossiers/` | the module dossiers + machine-readable extracts (tables, views, reports, REST resources, business objects, pod probes) |
| `reference/` | the Oracle book maps, the schema-discovery method, the KG role maps |
| `investigations/` | every `WINDOW<N>_..._INVESTIGATION.md`, `BATCH_*_DEFECT_INVESTIGATION.md`, scorecards and progress notes |
| `fixes/` | the defect ledger `FIX_PLAN.md` + the live fix queue |
| `plans/` | phase plans (e.g. `PHASED_PLAN_ASSETS_REFUSALS.md`) |
| `handoffs/` | one D-5 handoff per window (`<NN>_<Name>.md`) |
| `tracking/` | the application/module tracking workbook |
| `templates/` | reusable skeletons |

The only exceptions are SPIRE-wide: `docs/plan/WORKING_STYLE.md` (the rulebook),
`docs/design/` (pipeline design), `docs/reference/` (shared Fusion endpoints),
`evidence/` (probe output, gitignored). `docs/Fusion_Entity_Generatiion/` is the
retired entity track — not touched, scheduled for deletion.

---

## What "supported" means (definition of done)

Two definition-of-done checklists: the **module** (the inner loop) and the
**application** (the deliverable). The application's checklist uses the module's.

### Module definition of done

A **module** is supported only when **all** of these are true:

1. The module exists in the six hardcoded module places (Step 5) — or was
   already one of the 17 existing modules — and the classifier menu routes to
   it.
2. Every **query target** of the module is in `kg_entity` **and**
   `kg_entity_tool` (`SELECT DISTINCT entity_name FROM kg_entity_tool` returns
   it). A row in `kg_entity` alone is **not** a target — this cost Window 20
   and Window 28.
3. Every tool argument is **declared in the KG** (`kg_entity_filter` +
   `kg_entity_tool`), **named in the parser block**, and **accepted + forwarded
   by the MCP wrapper** (`server.py`) — all three in the same commit.
4. Synthesis registrations exist for every target (schema or shared generic
   route, system prompt, count noun, response validator, renderer branch;
   aggregation trio if grouped).
5. There is **no SQL-overlay entry to write**: the SQL emitter is a **deferred**
   feature (design rule 2a, `docs/plan/WORKING_STYLE.md`) and a new entity is
   not registered in `sql_overlay.py`. Record the physical carriers you
   verified (Fusion table, column, key, join) in the module dossier so the
   emitter can use them later. A question the allowed interfaces cannot answer
   is a recorded gap with a measured reason, never a generated SELECT.
6. The module's **prompt set** has been written and run **cold**,
   `N PROMPT / 0 ERROR`, and scored in the D-6 shape. (For modules where prompt
   files do not yet exist, the baseline set is derived from Oracle's prebuilt
   report inventory in Step 27 — it is the acceptance test, not a blocker to
   the build.)
7. Every non-pass is either fixed or **disclosed as a recorded gap** (a genuine
   pod gap is a pass with a disclosed gap, per the user's rule 5; a refusal
   where an SME could answer is a **defect**).
8. The KG rebuilt cleanly, all validators pass, and the guard tests pass.
9. The investigation document is written, the workbook row is updated, and the
   branch is merged into the integration line (`master` or the current
   integration branch) — the window that raises the PR merges it.
10. **Cross-module (Section J) is part of the module, not a later stage:** the
    join surface is in the dossier (Step 37); every join key is an edge, a
    compose recipe or a matrix gap (Step 38); the cross-module matrix rows for
    this module × every already-added module are appended (Step 39); the
    triggered cross-module guards have tests (Step 40); the cross-module prompt
    block and its measured-gap refusal file exist (Step 41).

"Supported" is a **per-module, measured status**. "Financials is supported" is
only sayable when every module in scope has cleared the above; a module-level
row is the unit to report.

### Application definition of done

A **Fusion application** is supported only when **all** of these are true:

1. The application's module inventory is declared from Oracle's books and
   recorded in `Modules` (every module listed, with Tables / Views
   counts, `TOC_Chapter`, `In_SPIRE`) — Step 3. An application that shares its
   schema source (`Shares_With` ≠ `Own`, Module_Count 0) carries no list of its
   own; it is supported when its parent's modules are.
2. Every module is in an **approved group**; the grouping rule is recorded.
3. **Every module in every group** has cleared the module definition of done
   above.
4. The workbook's `Status` sheet shows 0 `NO` for the application and the
   `Pillar_Summary` sheet roll-up is updated.
5. The application's prompt set exists (Step 27) — `smoke` / `verify` / `exhaust`
   under `prompts/<application>/` — and has been cold-run and scored.
6. The **cross-module set** exists (Step 41 appended per module) — the answering
   file and the measured-gap refusal file — with the application's
   **cross-module matrix** (Step 39) carrying a verdict, an evidence file and the
   measured seconds for every module pair, and every `gap-*` row citing the
   command that measured it.

"Supported" is a **per-module, measured status**. "Financials is supported" is
only sayable when every module in scope has cleared the above; a module-level
row is the unit to report.

---

## Inputs — what you are given to start

In simple terms, adding a module (the unit of execution inside an application)
means being given these inputs:

| # | Input | Example (`Item` in `inventory`) | Where it comes from |
|---|---|---|---|
| 0 | **Application name** — the Fusion application this module belongs to | Financials | the ask; its module list and groups from the workbook (Step 3) |
| 1 | **Module name** — lowercase, spelled in full (`tax`, `assets`, `payments`, `subledgeraccounting`, ...) **or** an existing module | `inventory` | the ask; Step 5 if new |
| 2 | **Oracle sub-area chapter** — matching chapter of *Tables and Views for Financials* (`oedmf`) | chapter *Inventory* (or the Fin chapter) | `docs/fusion_applications/reference/financials_application.md` §1, §2 |
| 3 | **Tables / views** — names, schema, owner, type, columns, key columns, view `Query` | `EGP_SYSTEM_ITEMS_B`, `EGP_SYSTEM_ITEMS_TL`, `EGO_ITEM_EFF_B`, `EGP_SYSTEM_ITEMS` | the `oedmf` chapter (no pod needed to read it) |
| 4 | **REST resources** — resource names, paths, operations, subcategories/children | `/fscmRestApi/.../items` | `farfa` `rest-endpoints.html` / `api-*.html` |
| 5 | **Business objects** — business-object → table/view mapping | the `fabof` book | `docs/fusion_applications/reference/financials_application.md` §2 |
| 6 | **Prompt set** — the prompts for this module/entities | `prompts/archive/sme/entity_123_Item_10.txt` (existing) or `prompts/financials/01_financials_smoke.txt` (baseline) | archived sets for existing entities; a **report-derived baseline set written in Step 27** for a new module |
| 7 | **Pod facts** — live visibility/quirk measurements when the docs are not enough (or user-supplied facts) | case-sensitive LIKE, finder-only, data-security 0 rows | Step 7–9 probe |

Two working inputs, always:

- **Approval to start** — the D-5 playback gate when a brief is pasted; D-2a makes
  every module/entity declared for the window a commitment.
- **Window scope** — which module, which entities, what closes this window; the
  module itself continues across windows until its scope is done.

### The environment the procedure needs (already available; read, do not invent)

| Need | Where |
|---|---|
| Fusion REST access + credentials | shell env `IKS_FUSION_BASE_URL`, `IKS_FUSION_USERNAME`, `IKS_FUSION_PASSWORD`; persona `default_dev` in `personas.yaml` |
| Fusion SQL access — **investigation helper only, never at runtime** | `./runsql.sh "<SQL>"` (BI Publisher `SQL_Runner`); smoke test `./runsql.sh "SELECT 1 FROM DUAL"`. Used in Steps 6/10 to probe the schema; it is never called by SPIRE at runtime (design rule 2) |
| The live KG | the local Oracle container, `from spire.planner.kg_db import _kg_cursor` |
| The dev stack (MCP 4001 · API 4002 · UI 4003) | `PATH="$PWD/.venv/bin:$PATH" ./spire-host.sh --restart dev` |
| The KG seed + the generator template | `scripts/sql/kg_schema.sql`; the newest `scripts/sql/gen_wNN_kg.py` — copy it, do not hand-edit the seed |
| The parse-context manifest and module list | `src/spire/nl_parser/context/order.manifest`; `context_assembly.KNOWN_MODULES` |
| The Fusion quirks catalogue and copy-paste curls | `docs/reference/spire_fusion_endpoints_reference.md` |
| The SQL schema-discovery method | `docs/fusion_applications/reference/SCHEMA_DISCOVERY_METHOD.md` |
| The working-style rules (D-2a, D-5, D-6, D-8a) | `docs/plan/WORKING_STYLE.md` |

**If the target module is NEW**, exactly one input changes shape: the module name
has to be chosen and added to the six hardcoded module places (Step 5) **before**
any entity work starts. Everything else in the table above is identical.

---

## Output and artefacts — what "adding the module" produces

### The capability

After the procedure, a natural-language prompt **in that module/entity's scope**
works end-to-end without the requester naming the tool, the endpoint or a column:

```
"Show me all items that are currently active or enabled, with item number,
 item description, item status, primary UOM, item class, and organization."
        │
        ├─ classify → module 'inventory'
        ├─ parse    → Intent(target_entity='Item', filters=[active_only, fields: ...])
        ├─ plan     → search_items(...)
        ├─ execute  → MCP tool → Fusion REST
        └─ render   → validated table + total + disclosures about any gap
```

and the entity is a **query target** — `SELECT DISTINCT entity_name FROM
kg_entity_tool` returns it. Prompts *outside* that scope are unaffected (this is an
additive change).

### The artefacts — what exists at the end

| # | Artefact | Location |
|---|---|---|
| 1 | Module dossier (new modules; Oracle docs + probe) | `docs/fusion_applications/dossiers/financials/<module>_DOSSIER.md` (or the agreed path) |
| 2 | Tool function | `src/spire/mcp_server/tools/<module>_...py` |
| 3 | MCP wrapper exposing **every** tool argument | `src/spire/mcp_server/server.py` |
| 4 | KG generator + appended seed block (entity, fields, tools, filters, synonyms) → rebuilt live KG | `scripts/sql/gen_wNN_kg.py`, `scripts/sql/kg_schema.sql` |
| 5 | Parse block + manifest entry + bumped block count (121) | `src/spire/nl_parser/context/<module>/b_<name>.sysprompt`, `order.manifest`, `tests/test_parser_context_assembly.py` |
| 6 | Regenerated classifier menu | `src/spire/nl_parser/context/routing/classifier_menu.sysprompt` |
| 7 | Synthesis registrations (schema, system prompt, count noun, validator, renderer branch; `_HCM_LAYOUT`/`_HCM_TITLES` if the shared HCM response; aggregation trio if grouped) | `synthesizer/synthesizer.py`, `synthesizer/prompts.py`, `synthesizer/response_validation.py`, `synthesizer/hcm.py`, `rendering/formatters.py` |
| 8 | Route/gap record (how each table/column is reached over REST/SOAP, or the measured gap) | KG `kg_module_route` + `kg_demand_family` (seeded by `scripts/sql/gen_module_route_kg.py` → `scripts/sql/modules/<app>/<module>_routes.sql`); gate: `scripts/gate_demand_coverage.py` |
| 9 | Tripwire updates (entity list + module map + row counts) | `tests/test_kg_metadata.py` |
| 10 | Cold-run evidence + probe evidence + verdict | `evidence/wNN_probe*.txt`, `evidence/wNN_eNN_<Entity>.log` |
| 11 | D-6 scorecard (`N pass / N partial / N fail`, prompts verbatim) | `docs/fusion_applications/investigations/WINDOW<N>_..._INVESTIGATION.md` |
| 12 | Workbook row updated (score, status, evidence) | `docs/Fusion_Entity_Generatiion/Spire_Entity_Tracking_v.01.xlsx` |
| 13 | Handoff for the next window | `docs/fusion_applications/handoffs/<NN>_<Name>.md` |
| 14 | Merged PR | GitHub — the window that raises the PR merges it |
| 15 | Join surface section (join columns, measured queryability, key shape, anchors, gap classes) | module dossier + `evidence/wNN_joins_<Entity>.txt` (Step 37) |
| 16 | Join graph: the module's edges / compose recipes (or its matrix gaps) | `scripts/sql/kg_schema.sql`, `scripts/sql/post_generated/*.sql`, `scripts/sql/modules/<app>/*_compose.sql` (Step 38) |
| 17 | Application cross-module matrix, appended per module window | `docs/fusion_applications/dossiers/<app>/<app>_CROSS_MODULE_MATRIX.md` (Step 39) |
| 18 | Cross-module prompt block + measured-gap refusal file | `prompts/<app>/<app>_cross_module.txt`, `prompts/<app>/<app>_cross_module_refusals.txt` (Step 41) |

### What it is NOT

- Not a new endpoint, API or service — the entity reuses the existing MCP tool →
  Fusion REST path.
- Not "tool exists" — an entity can have a tool and a synthesis schema and still
  **not be a query target** (`kg_entity_tool` is what makes it one).
- Not "it runs" — the bar is: a scored cold run in the D-6 shape against the
  REST/SOAP answer (the emitted SQL is a deferred side feature, never the
  answer).
- Not a silent gap — every missing column/collection is either a **disclosed gap**
  (pass with disclosure) or a **defect** (refusal where an SME could answer).
- Not "Financials is supported" from the documentation alone — support lands one
  module at a time, measured.

---

## Architecture

### The pipeline

```
prompt ──► classify ──► parse ──► plan ──► execute ──► synthesize ──► render
             (router)    (intent)  (plan)   (MCP tools)  (pydantic)    (table)
```

- **classify** (`nl_parser/router.py::classify_modules`) → returns a list of module
  names, using the **generated** classifier menu
  (`nl_parser/context/routing/classifier_menu.sysprompt`).
- **parse** (`nl_parser/parser.py`) → returns an `Intent` (`target_entity`, `filters`,
  `include`, `aggregate`, …), using the **hand-written** parse blocks under
  `nl_parser/context/<module>/b_*.sysprompt` assembled by `context_assembly.py` in
  `order.manifest` order.
- **plan** (`planner/`) → turns the `Intent` into `Plan` steps (tool + args). Each
  filter type must be declared in the KG (`kg_entity_filter`) or a tool in
  `kg_entity_tool`, **or the prompt is refused before planning** as
  `unsupported_filter` / `unsupported_operation`.
- **execute** (`graph/pipeline.py::execute_node`) → calls the MCP tool via the running
  MCP server (`session.call_tool`). Iteration sentinel: `"$iteration_value"`.
- **synthesize** (`synthesizer/`) → validates the rows against a pydantic response
  schema and builds the answer.
- **render** (`rendering/formatters.py`) → prints the table/answer.

### The two kinds of prompt SPIRE uses (do not confuse them)

| Kind | Artefact | Produced by |
|---|---|---|
| **Routing / classification prompt** | `nl_parser/context/routing/classifier_menu.sysprompt` | **Generated** by `scripts/build_classifier_context.py` from `kg_entity.entity_name` / `kg_entity.module` and `kg_vocabulary` (`entity_synonym`). Add an entity + synonyms in a known module → rebuild KG → re-run the generator. **No router code change per entity.** |
| **Entity-identification / parse prompt** | `nl_parser/context/<module>/b_*.sysprompt` + an entry in `nl_parser/context/order.manifest` | **Hand-written block.** Assembled by `context_assembly.py`; the KG menu is injected separately (`_format_menu`). |

**The test prompts** (`prompts/archive/sme/entity_NN_<Entity>_10.txt`, registered in
`scripts/manifests/promptkit_sets.yaml`) are **inputs we read and measure** — they are
not generated by us, and the procedure does not ask the user to write new ones.
For a brand-new module the baseline set is derived from Oracle's prebuilt report
inventory in Step 27.

### The hierarchy this procedure works on

```
Application: Financials (ERP pillar)
└── Module (22 modules under the 23 oedmf chapters — 1 Overview + 22; the
    count is read from the Oracle TOC, never hardcoded — e.g. Tax, Assets,
    Payments, ...)
    ├── REST resource(s)   -> one or more SPIRE "entity" query targets
    ├── Tables / views     -> schema, columns, view Query (from oedmf)
    ├── Business objects   -> map business object -> tables/views (from fabof)
    └── SOAP services      -> one of the two ALLOWED interfaces (REST + SOAP only)
```

SPIRE's internal unit is the **entity** (`kg_entity` PK; `kg_entity_tool` PK
`(entity_name, filter_type)`; planner looks up an entity; parser emits
`target_entity`). The **module** is the routing group (`KNOWN_MODULES`), the
parse-context directory (`nl_parser/context/<module>/`), and the tracking unit.
There is no module-keyed tool/filter table, so a module is built as one or more
entity query targets inside it.

### What Oracle's documentation gives — and what it does not

| Data | In the Oracle docs? | Source / how it is obtained |
|---|---|---|
| Application → sub-areas → tables/views | **Yes** | `oedmf` chapters |
| Table/view schema, owner, type, columns, key columns | **Yes** | object pages in `oedmf` |
| View definition (`Query` → base tables/joins) | **Yes** | `oedmf` view pages |
| REST resource names, paths, operations, subcategories | **Yes** | `farfa` `api-*.html` |
| Business object → table/view mapping | **Yes** | `fabof` |
| Shared/common objects (FND, HZ, ...) | **Yes** | `applications-common` books |
| SOAP services | Yes | `oeswf` — one of the two **allowed** interfaces; mine it in Step 6 alongside `farfa` |
| **Which entities SPIRE should expose as query targets** | **No** | design decision (Step 13) |
| **The table → REST resource → entity mapping** | **No** | derived in Steps 6 and 13 from `fabof` + resource subcategories + object pages; recorded in the dossier |
| **Live pod behaviour** (visibility, finder-only/500/403, `q=` support, `orderBy` casing, `LIKE` case, composite `q=`, limit-dependent `totalResults`) | **No** | Steps 7–9 probe, or user-supplied facts |
| **Whether an endpoint exposes a table/column** | **No** | the route map — REST/SOAP discovery, with `./runsql.sh` used only as an **investigation** probe |
| **The prebuilt report inventory** (report names/descriptions) | **Yes** | the application's Analyze and Report page and its report inventory (`.xls` / predefined-report books); Step 27 |
| **The prompt set** | **No** | derived from the report inventory in Step 27 — never invented |
| Parser rules, synthesis prompts, count noun, synonyms | **No** | hand-written per module/entity (Steps 22, 24) |

**Rule:** never invent a column, path, or behaviour. Cite the Oracle page (URL
or doc ID) for doc facts and a command + output for pod facts.

### SQL emission — a deferred secondary feature

SPIRE is **prompt → data** over the allowed interfaces only: the Fusion REST
API and a few SOAP APIs. SPIRE never sends SQL to Fusion and never executes
emitted SQL; there is no SQL backend query target and no `metadata.sql`.
`./runsql.sh` is an **investigation helper** (Steps 6/10) and is never called at
runtime.

The **SQL emitter** is a second, deferred feature: given a prompt it produces
the equivalent SQL query as an **output artifact for another application** to
consume. It stays in the tree **deprecated** — `src/spire/kg/sql_overlay.py`,
`src/spire/rendering/sql_emitter.py`, `src/spire/kg/kg_sql_loader.py`,
`scripts/validate_sql_coverage.py`, the `kg_entity_sql` / `kg_sql_column` /
`kg_derived_projection` tables, `metadata.sql`, `--show-sql` — and is not part
of this procedure's steps. Do not add a new entity to it now; do record the
**physical carrier** of every verified fact (Fusion table, column, key, join,
derivation) in the module dossier so the emitter is never re-mined
(`../plans/PHASED_PLAN_ASSETS_REFUSALS.md` Phase 0; design rule 2a).

A question the allowed interfaces cannot answer is a **recorded gap** with the
measured reason — which table/column it would need and which interfaces were
checked — never a guessed query. The route map (the phased plan in
`../plans/PHASED_PLAN_ASSETS_REFUSALS.md`) records that verdict for every
table/column of the module.

### The knowledge graph (KG) — the tables SPIRE uses

Seeded **only** from `scripts/sql/kg_schema.sql` (via `./scripts/rebuild_kg.sh`,
which drops then re-inserts — a bad row empties the KG).

> The three SQL-emission tables (`kg_entity_sql`, `kg_sql_column`,
> `kg_derived_projection`) belong to the **deferred** SQL-emitter feature
> (design rule 2a) and stay in place, unused by the prompt → data path.

| Table | Holds | Who reads it |
|---|---|---|
| `kg_entity` | entity name (PK), canonical id field, display field, REST path, description (≤ 2000 chars), **module** | classifier menu, planner, vocabulary |
| `kg_entity_field` | (entity, field, **role**, filter_type, note) — role ∈ `projection, canonical_id, reference, display_name, date, status, display_id, amount` | synthesizer column resolution, parser vocabulary |
| `kg_edge` | parent→child relation (join fields, cardinality, hint) | planner (child traversal) |
| `kg_edge_tool` | edge → its MCP tool | planner (child traversal) |
| `kg_pattern` | reusable query patterns (shape, parameters, mechanics, example) | planner |
| `kg_vocabulary` | (`entity_synonym` | `field_synonym` | …), term, canonical value, note | classifier menu, parser |
| `kg_pattern_binding` | (entity, filter_type) → pattern + parameter bindings | planner |
| `kg_entity_tool` | (entity, filter_type) → **mcp_tool_name** — this is what makes an entity a **query target**; `filter_type='none'` is the default fetcher | planner |
| `kg_entity_filter` | (entity, filter_type) → mechanism (`entity_level` / `edge_traversal`), `tool_arg_name`, `tool_arg_name_hi`, `filter_field`, `filter_op`, `query_style`, notes | planner (maps filter → tool arg) |
| `kg_module_object` | **module dictionary** — one row per Fusion table/view of the module: `object_name` (PK), application, module, `object_type` TABLE\|VIEW, owner, schema, description, `page_url`, `primary_key_cols`, `base_tables`, `view_query`, `source_release`, `source_doc`, `module_role` PRIMARY\|DEPENDENCY, `verified` | this procedure; the deferred SQL emitter |
| `kg_module_column` | **module dictionary** — one row per column: (object_name, column_name) PK, ordinal, datatype, `data_length`, `data_precision`, `data_scale`, `not_null`, description, `flexfield_mapping`, `datatype_source` DOC\|DERIVED\|PROBE\|UNKNOWN, `verified` | this procedure; the deferred SQL emitter |
| `kg_module_fk` | **module dictionary — joins** — one row per FK from the oedmf *Foreign Keys* section: (child_object, fk_columns, parent_object) PK, `parent_in_dict` Y\|N, `parent_columns` (derived: the parent's PK, or its unique index that matches), `parent_match` `PK` \| `UK:<name>` \| `UK_POS:<name>`, `source` DOC\|POD | this procedure; Phase 3 local joins |
| `kg_module_index` | **module dictionary** — one row per index from the oedmf *Indexes* section: (object_name, index_name) PK, `uniqueness` Unique\|Non Unique, `index_tablespace`, `index_columns` | this procedure |
| `kg_module_route` | **route map** — for every object/column, which allowed interface reaches it: (object_name, scope) PK (`scope='*'` = the object default), `route` REST\|SOAP\|HANDLE\|NONE, `reach` LIST\|KEYED (NULL for NONE), `endpoint`, `operation`, `verified`, `reason`, `evidence` | this procedure; the gate |
| `kg_demand_family` | **demand families** — one row per Oracle report layout: (application, module, family) PK, `report_subtype`, `description`, `source_row`, `verdict` COVERED\|GAP, `covered_by`, `reason` | `scripts/gate_demand_coverage.py` |
| `kg_module_compose` | **composition (local join)** — one row per composed query target: `target_name` (PK), application, module, description, `endpoint_path` (`composite://<Target>` — not a URL), `key_sets` (`;` = AND, `\|` = OR, `*` = no key), `max_calls`, `cache_ttl_sec` | this procedure; the executor |
| `kg_module_compose_leg` | **composition legs** — (target_name, seq) PK: `tool_name`, `reach` KEYED\|LIST, `fanout`, `fanout_from`, `arg_map`, `carry`, `count_as` | this procedure; the executor |

**Module dictionary seed.** The dictionary tables (objects, columns, FKs, indexes)
are seeded **not** from `kg_schema.sql` but from one generated file per module —
`scripts/sql/modules/<application>/<module>.sql`, built by
`scripts/sql/gen_module_dict_kg.py` from the dossier plus the pod probe
(`ALL_OBJECTS` + `ALL_TAB_COLUMNS`) — and `./scripts/rebuild_kg.sh` loads every
`scripts/sql/modules/*/*.sql` after the core schema. One file per module
because `kg_schema.sql` is already 17k lines; the module file carries its own
`DELETE` so it can be re-seeded alone with `--sql`.

**Pass the module (P-W04-2).** `gen_module_dict_kg.py` must be given the module
(`_load_dossier(dossier, module=...)`): with a second module in the same dossier
the unfiltered loader matched BOTH and wrote a union. A view whose published
query runs past 4,000 characters raises ORA-01704 — the writer chunks it with
`TO_CLOB` (`_sql_clob`). Cash Management seeded 180 objects / 6,309 columns /
119 FKs / 289 indexes.

The **Foreign Keys** and **Indexes** sections of the oedmf pages are scraped by
`scripts/scrape_oedmf_constraints.py` (cached page HTML under `temp/oedmf_cache/`);
the pod cannot supply them — `ALL_CONSTRAINTS` returns no `P`/`R` rows for `FA_*`
(measured Window 03, 2026-12-18: only 16 `O` rows). A FK whose parent is outside
the module is kept with `parent_in_dict='N'` so the dependency is visible
(`GL_LEDGERS`, `PER_PERSONS`, `POZ_SUPPLIERS`, …).

**Route map seed.** `scripts/sql/gen_module_route_kg.py` writes
`scripts/sql/modules/<application>/<module>_routes.sql` — the `kg_module_route`
rows (one `scope='*'` per object + a row per reachable column) and the
`kg_demand_family` rows (one per `Report Layout` in `reports.json`).

**Module dispatch (P-W04-3).** The generator was Assets-hardcoded: a new module
adds its own resource/LOV/family tables and a module switch, and the Assets
route SQL is verified byte-identical afterwards. The route
map reads the tracked dossier only: `pod_handles.json` (what each erpintegrations
handle returns), `soap_operations.json` (the `oeswf` book + the pod service
catalog, built by `scripts/scrape_oeswf_soap.py`), `reports.json`, and the
dictionary. `scripts/gate_demand_coverage.py` prints the family table and exits
non-zero when an object has no route verdict, a family has neither a COVERED
route nor a GAP reason, or a column row names a non-existent column.

**Composition seed.** `scripts/sql/gen_module_compose_kg.py` writes
`scripts/sql/modules/<application>/<module>_compose.sql` — the
`kg_module_compose` + `kg_module_compose_leg` rows for the composed targets.
The recipe is **data**: the executor
(`src/spire/mcp_server/tools/module_compose.py::run_composition`) reads the KG
and knows only generic leg mechanics (key gate, call cap, fan-out, disclosure,
cache) — no module logic in Python. Three rules a recipe must respect:

- `endpoint_path` is `composite://<Target>` — deliberately **not** a URL, so a
  composed target is never mistaken for a Fusion endpoint SPIRE calls.
- `max_calls` is a hard cap; a fan-out that would exceed it is refused with the
  measured arithmetic rather than truncated.
- `cache_ttl_sec > 0` caches **KEYED** legs only. A LIST leg is never cached:
  its result depends on the caller's `limit`.

The generator asserts each leg's tool exists in the executor registry and each
`carry`/`count_as` column exists in `kg_module_column` before writing.

### The registry map — every file a new query-target entity touches

| # | What | File | When |
|---|---|---|---|
| 1 | Tool function | `src/spire/mcp_server/tools/<module>_...py` | always |
| 2 | MCP wrapper (every arg!) | `src/spire/mcp_server/server.py` | always |
| 3 | KG seed block | `scripts/sql/gen_wNN_kg.py` → append to `scripts/sql/kg_schema.sql` | always |
| 4 | Synthesis schema | `src/spire/synthesizer/synthesizer.py` `SYNTHESIS_SCHEMAS` (or `HcmEntityResponse` route) | always |
| 5 | System prompt | `src/spire/synthesizer/prompts.py` `_SYSTEM_PROMPT_BY_ENTITY` | always |
| 6 | Count noun | `synthesizer.py` `_ENTITY_LABEL` (and `hcm.py` `_HCM_LAYOUT` label if HcmEntityResponse) | always |
| 7 | Response validator | `src/spire/synthesizer/response_validation.py` `_VALIDATORS` + id set in `_collect_valid_ids` | always |
| 8 | Renderer branch | `src/spire/rendering/formatters.py::_format_synthesized` | always |
| 9 | HCM layout | `src/spire/synthesizer/hcm.py` `_HCM_LAYOUT` + `_HCM_TITLES` | if the shared summary+records response is used |
| 10 | Parser block | `src/spire/nl_parser/context/<module>/b_<name>.sysprompt` | always |
| 11 | Parse block order | `src/spire/nl_parser/context/order.manifest` | always |
| 12 | Block count tripwire | `tests/test_parser_context_assembly.py::_EXPECTED_BLOCK_COUNT` (currently **121**) | always |
| 13 | No SQL-overlay entry (emitter deferred — design rule 2a); the verified physical carrier goes in the dossier instead | `dossiers/<app>/<MODULE>_CATALOGUE.json` | when a table/column is verified |
| 14 | Aggregation | `SYNTHESIS_SCHEMAS`/`AGGREGATION_SCHEMAS` + `_LOCAL_AGGREGATION_BUILDERS` + a KG filter row | only if grouped shapes are supported |
| 15 | Classifier menu | regenerated by `scripts/build_classifier_context.py` | after KG rebuild |
| 16 | KG row-count tripwires | `tests/test_kg_metadata.py` (entity list + module map + row counts) | always |
| 17 | Workbook row | `docs/Fusion_Entity_Generatiion/Spire_Entity_Tracking_v.01.xlsx` | at scoring |
| 18 | Investigation doc | `docs/fusion_applications/investigations/WINDOW<N>_..._INVESTIGATION.md` | at close |

A **new module** adds, before any of that, the six hardcoded module places — see
Step 5.

---

## Steps at a glance

**A — Setup and module scope**
1. Step 0 playback — confirm the brief (D-5)
2. Preconditions and environment
3. Declare the application, its module inventory and groups; pick the module for
   this window (may span more than one window)
4. Create the branch
5. Register a new module in the six hardcoded places

**B — Discovery**
6. Build the module dossier from Oracle's documentation
7. Confirm the REST resource exists (`/describe`)
8. Measure collection metrics
9. Probe REST behaviour (`q=`, `orderBy`, `fields=`, `expand=`, keyed)
10. SQL schema discovery (only when needed)
11. Measure the REST ↔ SQL gap
12. Record the discovery verdict

**C — Tool and wrapper**
13. Read the prompt set, or note it is to be written later
14. Build the tool function
15. Use the shelf helper for list/reference collections
16. Handle the boolean-argument trap
17. Follow the tool house rules
18. Expose the MCP wrapper (every argument)

**D — Knowledge graph**
19. Write the KG generator
20. Run the generator's five assertions
21. Append the seed block, rebuild and verify the KG

**E — Answer side**
22. Wire the synthesis response
23. Register the SQL overlay coverage
24. Write the parser context block
25. Regenerate the classifier prompt

**F — Validate the build**
26. Rebuild, run validators and guard tests, restart the stack

**G — Prompts and scoring**
27. Generate the prompt set from Oracle's report baseline
28. Cold-run the prompt file
29. Score the cold run (D-6 shape)
30. Update the workbook

**H — Investigate and fix**
31. Diagnose the failing layer
32. Probe the layer and fix in one commit
33. Record findings (FIX_PLAN entry or disclosed gap)

**I — Close**
34. Assemble evidence and write the investigation document
35. Update the handoff and close (commit, PR, merge) — per window
36. Walk the definition-of-done checklist (module, then application)

**J — Cross-module integration (run INSIDE every module window)**
37. Capture the module's join surface (inside Step 9)
38. Declare the join graph in the KG as the module is built (inside Step 19)
39. Run the cross-module join sweep against every already-added module
    (inside Step 26)
40. Verify the cross-module guard set (inside Step 26)
41. Write the module's cross-module prompt block (inside Step 27)
42. Close with the cross-module matrix and the disclosed-gap list
    (inside Steps 34–36)

**Section J is NOT an end-of-project section.** Each J step runs in the module
window that created the join, at the point named in its title — so the
application-level cross-module picture is assembled module by module, and no
cross-module discovery wave is left for the end of the application. A module
window is not closed until its J steps are done (Appendix E).

**Read Appendix F before starting.** It indexes every defect that changed a step
— root cause, fix and guard-rail — so the next module does not re-discover it.
The full table is at the bottom of this document; each step also carries its
own "Learnings" block with the F-NNN cited. **F.8 (Windows 12–17,
F-190…F-200) is the cross-module wave** — read it with F.1–F.6 even if your
module adds no link of its own, because the join graph is built incrementally.

**Read Appendix I before the cold run.** It turns the 135 recorded defects into
the recurring families and the one check that prevents each — and the "nine
questions" checklist at the top of section H is what every fix must answer
before it is written.

---

## A — Setup and module scope

### Step 1 — Step 0 playback: confirm the brief (D-5)

If you received a brief, restate it and wait for "confirmed". Do not run a
command before that.

**Checkpoint —** the brief is restated in your own words and the user has replied "confirmed"; no command has run yet.

### Step 2 — Preconditions and environment

- **Environment**
  - repo Python is `.venv/bin/python` (3.14). The `venv/spire` interpreter
    (`/home/bhagavan/virtenv/spire/bin/python`) has `openpyxl` — use it for workbook
    reads. `.venv` does not.
  - dev stack: `PATH="$PWD/.venv/bin:$PATH" ./spire-host.sh --restart dev`
    (MCP 4001 · API 4002 · UI 4003). At the windows measured it is often NOT
    running at start: Steps 2–12 (discovery) call curl directly and do not need
    it; it is needed from Step 26 onward.
  - Fusion creds are in the shell (`IKS_FUSION_*`); `./runsql.sh "SELECT 1 FROM DUAL"`
    works directly.
  - KG lives in the local Oracle container; reachable with
    `from spire.planner.kg_db import _kg_cursor`.
  - **Pod resolution trap:** `personas.yaml` (`default_dev`) is what Spire uses; a
    running MCP server snapshotted it at startup and never re-reads it. Restarting the
    stack can silently switch the pod. Compare `ps -o lstart` vs `ls -l personas.yaml`
    before trusting a before/after comparison.

**Checkpoint —** recorded in the window notes: `.venv/bin/python -V` (3.14.x), `./runsql.sh "SELECT 1 FROM DUAL"` returns a row, the dev stack state (up/down) and the `personas.yaml` mtime vs the server's `ps -o lstart`.

### Step 3 — Declare the application, its module inventory and groups

The application is what this document delivers; the module is what the steps
execute. Before any module work:

1. **Name the application** (e.g. Financials) and read its module list from the
   workbook — the `Modules` rows for the application (module, Tables,
   Views, `TOC_Chapter`) and the `Applications` row. An application whose
   `Shares_With` is not `Own` (Module_Count 0) has **no list of its own**: work
   is done on the parent's modules and the row stays `N/A`.
2. **Group the modules** logically — the grouping rule is free (business flow,
   Oracle chapter order, sub-area family). The agent **proposes** the grouping
   and **waits for the user's approval** before it is recorded; the rule is
   written down next to the groups. Record an approved group in
   `Modules` (`Group` column).
3. **Bootstrap exception (the first application):** the first time, add **one
   module as a single group** — a pilot that proves the procedure end to end —
   then complete the remaining groups. One module at a time is how a module is
   built; the unit of progress for the application is the **group**. During the
   bootstrap only the pilot group is recorded in `Modules` (`Group`); the other
   rows stay `None` until their group is approved — note 'partial grouping in
   progress' next to the row so it does not read as an unapproved leftover.
4. **Pick what this window takes:** the module (and its entities) from the next
   unfinished group, and record the window's share of it. A module is **not**
   limited to one window — its scope survives across windows until the module
   definition of done is met.
5. Completion is the **application** definition of done (see *What "supported"
   means*): every module in every group cleared.

For the module chosen:

- If the module already exists among the 17
  (`payables`, `procurement`, `receivables`, `supplier`, `globalhr`, `absence`,
  `timelabor`, `generalledger`, `cashmanagement`, `payroll`, `recruiting`,
  `benefits`, `inventory`, `ordermanagement`, `enterprisestructure`, `projects`,
  `tradingcommunity`), this is entity-sized work inside that module.
- If the module is new (e.g. `tax`, `assets`), Step 5 comes **first**.

Write down the module scope (which entities, which resources) and record the
window's share of it.

**Checkpoint —** the workbook `Modules` row for the module carries the approved `Group` (`Group` still `None` only for an unapproved bootstrap group, with the note), and the window's share — entity names and resources — is written in the handoff/investigation.

### Step 4 — Create the branch

`git checkout -b <Area>-<Descriptive>` off the current integration line (`master`
or the current integration branch), e.g. `Inventory-OrderManagement-Keyed`,
`Tax-Module`. **Branch before the first edit**; never commit to `master` and
reset. One branch/window continues the module scope across windows.

**Checkpoint —** `git branch --show-current` prints `<Area>-<Descriptive>` (not `master` / the integration branch) and the branch was created before the first edit.

### Step 5 — Register a new module (six hardcoded lists) and its entities (spec + generator)

Skip this step if the module already exists.

**Module-level registration — a module is not data; it is six hardcoded lists
that must agree (verified locations, 2026-12-16):**

1. `src/spire/nl_parser/context_assembly.py` — `KNOWN_MODULES` (add the new
   module name).
2. `src/spire/nl_parser/router.py` — **TWO module lists** must agree:
   `_CLASSIFIER_INSTRUCTION` ("Choose from exactly these **<count word>**
   modules: ..." — update the word and the list) **and** the inline module list inside
   `ModuleChoice.modules`'s description. Miss one and the classifier still names
   the old set. **Measure the count word, do not copy a stale example:** the
   Window 08 handoff still said "seventeen" when the live list was 21; after
   Advanced Collections it is **twenty-two** (22). `KNOWN_MODULES` in
   `context_assembly.py` is the source — count it, then write the word and the
   list on the same line.
3. `scripts/sql/kg_schema.sql` — `CHECK (module IN (...))` on `kg_entity` (add
   the name).
4. `scripts/add_entity_module.py` — `_VALID_MODULES` (note: the script is stale
   and not run, but the constant must be kept in step).
5. `scripts/build_classifier_context.py` — `KNOWN_MODULES` (add the name).
6. `tests/test_router.py` — the module loop (`test_each_known_module_passes`).

Then:

- rebuild the KG (`./scripts/rebuild_kg.sh`);
- regenerate the classifier menu (`scripts/build_classifier_context.py`) — the
  warning `module(s) with no entities: <name>` is expected until the entity is
  mapped (Step 19+);
- add a hand-written classifier caution for any confusion the new module has
  with existing modules (e.g. journals sourced from Payables still route to
  `generalledger`).

The parser context block (`context/<module>/b_*.sysprompt`), the `order.manifest`
entry and the `_EXPECTED_BLOCK_COUNT` bump belong to **Step 24** — do them there,
not here (the block needs the module's entities).

Naming: lowercase, spelled in full (`generalledger`, not `gl`;
`subledgeraccounting`, not `sla`).

**Entity-level registration (B1, 2026-12-20) — the per-entity plumbing is generated.**
The six lists above register the MODULE. The entities inside it are NOT
hand-registered: for each entity of the module author
`specs/entities/<Entity>.yaml` during the investigation (fields, synonyms,
filters, tool bindings, tool args, label, the entity description — see
**Appendix H**) and run the generator:

```bash
.venv/bin/python scripts/gen_entity_plumbing.py            # render + write
.venv/bin/python scripts/gen_entity_plumbing.py --check    # digest guard
```

It writes `scripts/sql/generated/<module>_entities.sql` (KG seed rows),
`src/spire/nl_parser/generated_labels.py`, `src/spire/planner/generated_tool_args.py`
and `src/spire/mcp_server/generated/<module>_wrappers.py` — commit them; do
not hand-edit a generated file. `scripts/rebuild_kg.py` loads
`scripts/sql/generated/*_entities.sql` after `kg_schema.sql` and the module
seeds, so the rows reach the KG without editing the seed; the generated label
and primary arg are merged into `capability._ENTITY_LABELS` and
`planner.registries._TOOL_PRIMARY_ARG` at import. What stays hand-written: the
tool body, the SQL carriers and the parser block (Step 24).

**Two cases for the entities:**

- **A new entity** — the spec is the source from day one; nothing hand-written
  exists to compare against.
- **A converted entity** — the entity is already hand-registered in
  `scripts/sql/kg_schema.sql`. The generator must first reproduce those rows
  exactly (the `tests/test_generated_in_sync.py` oracle), and then the hand
  rows are **removed** from `kg_schema.sql` — the spec is the single source,
  and seed + generated rows would collide on the KG primary keys. The test
  then guards the other direction: the seed registers **no** spec entity.

---

## B — Discovery

A claim without a command and its output (or an Oracle page citation) is not
evidence. Everything below is captured to `evidence/wNN_*.txt` and/or the
module dossier.

**Checkpoint —** `grep -n <module> src/spire/nl_parser/context_assembly.py src/spire/nl_parser/router.py scripts/sql/kg_schema.sql scripts/add_entity_module.py scripts/build_classifier_context.py tests/test_router.py` names it in all six; `scripts/validate_kg_schema.py` exits 0; the classifier menu lists the module; `-m pytest tests/test_router.py -q` passes (the "module with no entities" warning is expected until Step 19).

### Step 6 — Build the module dossier from Oracle's documentation

Use `docs/fusion_applications/reference/financials_application.md` as the navigation
map. For the chosen sub-area:

**Tables and views (`oedmf`).** Open the matching chapter of *Tables and Views
for Financials* (see `financials_application.md` §1 for the chapter list — 23
oedmf chapters = 1 Overview + 22 module chapters, read from the Oracle TOC rather
than hardcoded — and §2 for URLs). For each table/view in the chapter capture:

- name, schema, object owner, object type (TABLE/VIEW);
- column list (types, key columns);
- for views: the `Query` section — base tables and joins.

**The scraper (P-W04-1).** `scripts/scrape_oedmf_chapter.py --application
<App> --module <Module> --chapter <N> [--pod-columns-csv <pod_columns.csv>]`
reads the chapter TOC and then each table/view page (Details, Columns, Primary
Key, Query, Foreign Keys, Indexes) and merges the rows into `tables.json` /
`views.json` tagged with `module`. Two pages of the Cash Management chapter
publish their column cells as CONCATENATED strings (measured: `CE_BANK_VAL_GT`,
`CE_CLEARING_PARAMS_GT`) — pass `--pod-columns-csv` so the split is resolved
against the pod's real column names. Commit the scraper: Window 03 left it
uncommitted and Window 04 had to rewrite it.

**REST resources (`farfa`).** Open `rest-endpoints.html`, the
`api-<resource>.html` pages for the sub-area, **and the book's Use Cases
pages** — some operations are not named resources at all but ride on a shared
endpoint. Measured (Assets, 26D): the REST surface is *Use Cases → Manage Fixed
Assets REST Operations*, every call
`POST /fscmRestApi/resources/11.13.18.05/erpintegrations` with
`{"OperationName":"processTransaction-<handle>","ParameterList":"{...}"}` —
5 READ handles + 13 WRITE handles, with no named resource for `/describe` to
find. For each resource / use-case operation capture:

- resource name, description;
- endpoint table: operation, HTTP method, path (e.g.
  `/fscmRestApi/resources/11.13.18.05/<resource>`);
- subcategories (child resources) and their paths;
- attributes if the resource page lists them;
- for a use-case operation: the handle name, its parameters and whether it is
  READ or WRITE (a WRITE handle must never be called by a SPIRE tool).

**SOAP services (`oeswf`).** One of the two allowed interfaces — mine it in the
same pass and record the operations relevant to the sub-area. `scripts/scrape_oeswf_soap.py`
does it: it walks the `oeswf` table of contents for the module's pages, extracts
per page the QName, WSDL URL, lifecycle, logical business object, operations
(with request/response payload) and attribute count, and with `--probe` also
calls the pod's `ServiceCatalogService` (`getAllServiceEndPoints`) and tries the
candidate service WSDLs. Output: `dossiers/<app>/soap_operations.json`.

**Measured for Assets (26D, 2026-12-18):** the `oeswf` book has 5 Assets pages —
one service (`Fixed Asset` → `AddAssetService`, QName
`{http://xmlns.oracle.com/apps/financials/assets/additions/addAssetService/}AddAssetService`,
WSDL `/fscmService/AddAssetService?WSDL`, Active) and 4 SDOs (Fixed Asset
Addition Interface 111 attributes, Fixed Asset Addition Distribution Interface
6, Asset Category Global Descriptive Flexfield 4, Asset Invoice Global
Descriptive Flexfield 4). The service has **one operation, `addAsset` — write
only**; no `get`/`find`. The pod service catalog lists 319 services, 11
Financials, **1** asset-related; `AddAssetService` WSDL 200, and
`AssetService` / `FixedAssetService` / `AssetsService` / `AssetAdditionService` /
`AssetRetirementService` all 404.

**Read vs write — a property of the service, not of SOAP.** Do not generalise
"SOAP is write-only": SOAP business-object services carry the standard
`get`/`find`/`create`/`update`/`delete` operations (the book documents them).
Measured contrast on the same pod: `InvoiceService` has `getInvoiceStatus`,
`findInvoiceStatus`, `getInvoiceInstallments` (read) plus writes;
`CashPositionService` has `getEntityList`/`getDfltObjAttrHints`; Assets simply
ships a write-only service. Record the read/write verdict **per service** in the
route map (`kg_module_route.route = SOAP`, `reach = LIST|KEYED`; a write-only
service gives every object `NONE` with that reason).

**REST read vs write.** The `farfa` book publishes two kinds of resource: a
business resource (listable; GET list / keyed GET, and usually POST/PATCH too)
and a **LOV** resource (`fixedAssetBooksLOV`, `fixedAssetCategoriesLOV` —
read-only lookups, `/describe` `usage: "LOV"`, no primary key). For Assets the
entire published REST surface is the two LOVs, so REST is read-only **there**;
that is a measurement about the module, not a rule about REST.

If the books publish **no business REST resource for the sub-area** (Assets:
only two LOVs, `fixedAssetBooksLOV` and `fixedAssetCategoriesLOV`), record that
explicitly in the dossier — the procedure assumes a REST path and the verdict
must say so (Step 12).

**Business objects (`fabof`).** Use *Business Objects for Oracle Fusion Cloud
Financials* for its business objects / views / **fields**. In 26D the BO pages
publish the business view, the Data Source (read-optimized store) and the field
list — **not** a table mapping; no `FA_*` table is named. So the BO→table
mapping must come from pod metadata (Step 10 `ALL_VIEWS` / view `Query`), not
from `fabof`. **Repeat this extract for EVERY module** — Cash Management's BO
names were not extracted (P-W04-5, recorded gap): a module with no BO extract
has no business-view field list to cross-check its columns against.

**Shared objects.** For FND/HZ/common objects use the `applications-common`
books (*Tables and Views for Common Features*, *REST API for Common Features*,
*SOAP Web Services for Common Features*).

**Write the dossier.** `docs/fusion_applications/dossiers/financials/<module>_DOSSIER.md`
(or the agreed path; create the directory in the window's branch). Record at the
top: release (`26D`), book prefixes (`oedmf`, `farfa`, `fabof`), doc IDs, and
fetch date. Every row must cite its Oracle page (URL or doc ID). Separate
Financials-owned objects from Common Features objects. End with an "Open
questions / to confirm on pod" list.

**Machine-readable extracts.** The same sources are also stored in machine-readable
form, so later work (the route map, the catalogue) never re-fetches the docs.
Format: **`.json`** (nested columns/Query need it); files live in
`docs/fusion_applications/dossiers/<application>/` and each carries a `meta`
block with `application`, `module`, release, book, doc id and fetch date —
extracts are keyed by the application directory, with `module` recorded per row
and in `meta`, so later modules append/merge:

| Source | Captured per object | Stored at |
|---|---|---|
| **Tables** (`oedmf` etc.) | name, schema, owner, type, columns (name, type, nullable, key), primary key, **foreign keys**, **indexes**, source chapter + page URL | `docs/fusion_applications/dossiers/<application>/tables.json` |
| **Views** (`oedmf` etc.) | as tables **plus** the `Query`/join definition (base tables + join keys) | `.../views.json` |
| **Reports** (the application's report inventory) | name, description, module, columns, filters, data source, citation (url / xls sheet) — **collected in Step 27**, not here | `.../reports.json` |

Storage rules:

1. **One row per distinct object name**, deduplicated — a table named by the
   tables book, the views book and a report definition is one row.
2. A **`Named_By`** column records which of the three sources named the object
   (`tables`, `views`, `report`), so provenance survives the merge.
3. The **raw per-source counts** (e.g. Financials: 3,204 tables / 909 views,
   plus the report count) are stored alongside the deduplicated total, so the
   workbook's Tables / Views counts stay self-evident.
4. Nothing is dropped: an object with no column detail is still a row, with the
   missing fields empty and a note.
5. The per-module `Columns` / `Joins` summary is recorded in the dossier (the
   tracking workbook's `Modules` sheet has no such columns — measured Window 03).
6. **Joins come from the documented Foreign Keys, never from guesswork.** The
   oedmf *Foreign Keys* section lists both the object's outgoing FKs and the
   FKs that point at it from other tables; keep the outgoing ones (the child is
   the page object) and record the child's column list. The referenced columns
   are derived — the parent's PK when the widths match, else a documented unique
   index — and marked in `parent_match`. The pod has no PK/FK metadata for `FA_*`.

This is collection only: nothing here becomes a runtime query (design rule 2) —
the physical carriers that are verified feed the **deferred** SQL emitter (see
"SQL emission — a deferred secondary feature" above).

**Checkpoint —** `dossiers/<application>/<module>_DOSSIER.md` exists with a citation per row, `tables.json` / `views.json` / `soap_operations.json` carry the `meta` block, and the raw per-source counts (tables / views / reports) are written beside the deduplicated totals.

### Step 7 — Confirm the REST resource exists (`/describe`)

**Probe with per-resource `/describe`** — never with a guessed `GET <collection>`.

```bash
curl -s -u "$IKS_FUSION_USERNAME:$IKS_FUSION_PASSWORD" \
  "$IKS_FUSION_BASE_URL/fscmRestApi/resources/11.13.18.05/items/describe" \
  -o evidence/wNN_describe_items.json
wc -c evidence/wNN_describe_items.json
```

- `200` ⇒ the resource exists; the JSON lists the **described** attributes and
  their types. **Check for a primaryKey explicitly** — a LOV resource describes
  none. And the description can **omit attributes that rows actually return**
  (measured: `fixedAssetCategoriesLOV` describes 5 attributes; rows carry 7, the
  extra `_MAJOR_CATEGORY` / `_MINOR_CATEGORY`). So take the returned shape from
  a sampled page too (Step 8).
- A failed `/describe` name probe does **not** prove absence for a **use-case
  operation** — check the book's Use Cases pages first (Step 6).
- `404` ⇒ does **not** exist at that name. Try 2+ candidate names before concluding
  absence.
- **A 500 is never an absence.** `workScheduleAssignments` answered 500 on every
  variant; `/describe` = 200 — it is real, only finder-only (needs `ResourceId` +
  `EndDate`; exposes 3 columns). It classifies with `ledgerBalances` as "not
  enumerable", not as absent.
- **A top-level 404 on a child is correct.** `bankAccountUses` 404s at top level but
  answers 200 with 1 row per account under its parent.
- **The 809-resource `/latest/describe` catalogue cannot prove absence** — it is
  truncated server-side at ~14.4 MB, alphabetically through `dataSecurities`. A live
  resource (`workPatterns`, 200/100 rows) is absent from it.

**Checkpoint —** `evidence/wNN_describe_<resource>.json` exists per candidate name and the `200 / 400 / 404 / 500` verdict per name is in the probe verdict — no absence is recorded on fewer than 2 tried names, and a 500 is never called an absence.

### Step 8 — Measure collection metrics

```bash
curl -s -u "$IKS_FUSION_USERNAME:$IKS_FUSION_PASSWORD" \
  "$IKS_FUSION_BASE_URL/fscmRestApi/resources/11.13.18.05/items?limit=1&totalResults=true&onlyData=true"
```

Record: `totalResults`, page size, attribute count, one sample row (write the id
list, not the row — you will need it for a fixture).

**Counts are not always what they look like:**

| Pod fact | Meaning |
|---|---|
| `/standardCosts` `totalResults` **1,142** but paging to exhaustion = **570** | `row_count_authoritative` on the shelf: the walked count is the truth |
| `/personNames` 262 at `limit=1`, 253 at `limit=10`, 132 at `limit>=132` | HCM `totalResults` is limit-dependent — never read a count off a `limit=1` probe |
| `/receivablesAdjustments` 400 on multi-row pages | one row per request; walk with `limit=1&offset=N&orderBy=AdjustmentId:asc` |
| `/externalBankAccounts` 200, 39 attributes, **0 rows** for the integration user, SQL `IBY_EXT_BANK_ACCOUNTS` = **801** | **a resource can be real and invisible** — REST applies the persona's data security, SQL does not |
| `/pickSlipDetails` 200, 12 attributes, 0 visible rows, SQL `INV_PICK_SLIP_NUMBERS` = **8,405** | same class: data-visibility limit, not absence |

The tool must say "none **visible to this connection**" and prove which case it is
(re-probe the collection unscoped when a scoped fetch is empty).

**Checkpoint —** `evidence/wNN_metrics.json` holds per resource the `totalResults`, page size, attribute count and a sample id, and any count that disagrees across limits is explained (which count is authoritative).

### Step 9 — Probe REST behaviour (`q=`, `orderBy`, `fields=`, `expand=`, keyed)

For the collection, measure and write down:

- **`q=` single clause** — which attributes are queryable. Try the candidates:
  `q=ItemId>0` (enumeration), `q=ItemStatusValue='Active'`, `q=ItemDescription LIKE 'Sentinel%'`.
- **Composite `q=`** — does `a;b` AND-combine? It does **not** on some FSCM
  collections (tools send ONE most-selective clause and filter the rest in Python).
  On `/inventoryCompletedTransactions` composites **do** work.
- **The word `AND` in `q=` is a SILENT zero-row trap**: `q=BookClass='TAX' AND
  CurrencyCode='USD'` is accepted with HTTP 200 and returns **0 rows** (measured
  on `fixedAssetBooksLOV`; the `;` form returned 9). Use `;` — and treat a `q=`
  containing ` AND ` as suspect.
- **Case sensitivity of `LIKE`** — FSCM is **case-sensitive**
  (Supplier `%Dell%` → 1255, `%DELL%` → 1906, `%dell%` → 0); HCM is
  **case-insensitive**.
- **`orderBy`** — accepted casing is **per collection**: PascalCase on most FSCM
  (`InvoiceId:asc`), **camelCase** on `/payablesPaymentTerms`, **lowercase only**
  on HCM `/timeRecords`. Verify with an **asc/desc pair**.
- **`fields=`** — a single invalid name 400s the **whole** request; it also strips an
  expanded child's attributes (`expand=addresses&fields=...` lost `CountryCode`).
  **An attribute returned in rows may still be rejected (400) in `fields=` AND in
  `q=`** — measured on `fixedAssetCategoriesLOV`: `_MAJOR_CATEGORY` /
  `_MINOR_CATEGORY` are returned in rows but 400 in both. Check `queryable` in
  `/describe`, and trust a sampled row for the returned shape.
- **`expand=`** — child collections are `expand=` walks on the parent (e.g.
  `/inventoryOnhandBalances?q=OrganizationId>0&expand=lots`), never assumed flat.
- **Keyed collections** — a bare GET answers 400; find the minimal `q=` that
  enumerates (`q=TransactionId>0` for `/inventoryCompletedTransactions`;
  `q=ItemId>0` for `/items`). **A LOV's published keyed path can 404** on the pod
  (`/fixedAssetBooksLOV/AU%20CORP`, `/fixedAssetCategoriesLOV/300000047479141`)
  while the collection GET answers 200 — do not read the keyed 404 as absence;
  enumerate with `q=` on the collection.
- **Status is often NOT an enum column**: `/inventoryOrganizations` answers
  `q=Status='Active'` with **0** against 180 Active rows (status test must be
  client-side, `Shelf.status_queryable=False`); some rows have **no** status column
  at all — derive from dates (`EndDate < today` ⇒ Expired) or state the gap.
- **Pagination stability** — page to exhaustion with `orderBy`; without an order key
  rows duplicate and drop (F-092 — 12,609 fetched → 10,513 distinct).

**Checkpoint —** the dossier states per collection the working `q=`, the accepted `orderBy` casing (verified with an asc/desc pair), what `fields=` accepts, the `expand=` children and the enumeration key.

**Cross-module hook — run Step 37 here.** While the collections are still open,
record for every collection of this module the **join keys its rows carry**
(supplier number, invoice number, ledger id, account combination, business unit
name, bank account name, payment-process-request name, person id, …) and the
probe result of whether the pod can query on them. Two modules are joined later
through a key that was measured here — not guessed from Oracle's docs (F-196,
F-197, F-199).

### Step 10 — SQL schema discovery (only when needed)

`./runsql.sh` executes one statement through BI Publisher's `SQL_Runner`
(`SELECT DBMS_XMLGEN.GETXML(:P_SQL) FROM DUAL`), so Oracle's own `<ROWSET>` XML is
returned and rendered.

```bash
./runsql.sh "SELECT 1 FROM DUAL"                          # smoke
./runsql.sh -f query.sql                                  # from file
./runsql.sh -p default_dev "SELECT ..."                   # explicit persona
```

If the table schema is already supplied by the Oracle docs (Step 6), you do
not need to re-discover it on the pod. Use `runsql.sh` only to:

- verify a documented column is actually populated (existence ≠ populated —
  `SELECT COUNT(*) FROM AP_INVOICES_ALL WHERE INVOICE_AMOUNT IS NULL`);
- confirm a join key is real on both sides;
- measure the REST↔SQL gap (Step 11).

`runsql.sh` is an **investigation helper only** — SPIRE never calls SQL at runtime
(design rule 2). Nothing from this step becomes a runtime query; the verified
physical carriers are recorded in the dossier for the deferred SQL emitter.

**Three layers, in order** (full method: `docs/fusion_applications/reference/SCHEMA_DISCOVERY_METHOD.md`):

**Layer 1 — objects.** `ALL_TABLES` **∪** `ALL_VIEWS` **∪** `ALL_SYNONYMS`.
`ALL_TABLES` alone misses every view-exposed object. Use `ESCAPE '\'` for `_`.

**The book's "Object type: TABLE" is a pod VIEW.** Measured for Assets on dev37:
all 231 documented chapter-3 objects expose as **VIEW** in the FUSION schema
(0 tables). The pod also holds 25 views NOT in the book chapter — `*_SEC`
row-security views and `*_<instance-id>` suffixed copies. Record them, but do
not count them as the module's documented objects.

```sql
SELECT OWNER, TABLE_NAME, 'TABLE' FROM ALL_TABLES
WHERE OWNER='FUSION' AND TABLE_NAME LIKE 'INV\_%' ESCAPE '\'
UNION ALL
SELECT OWNER, VIEW_NAME, 'VIEW' FROM ALL_VIEWS
WHERE OWNER='FUSION' AND VIEW_NAME LIKE 'INV\_%' ESCAPE '\'
UNION ALL
SELECT OWNER, SYNONYM_NAME, 'SYNONYM' FROM ALL_SYNONYMS
WHERE OWNER='FUSION' AND SYNONYM_NAME LIKE 'INV\_%' ESCAPE '\'
ORDER BY 2
```

**Layer 2 — columns.**

```sql
SELECT COLUMN_NAME, DATA_TYPE, DATA_LENGTH, DATA_PRECISION, DATA_SCALE,
       NULLABLE, COLUMN_ID
FROM ALL_TAB_COLUMNS
WHERE OWNER='FUSION' AND TABLE_NAME='INV_MATERIAL_TXNS'
ORDER BY COLUMN_ID
```

**Layer 3 — relationships + population.**

- Verify the join-key columns are real on **both** sides.
- Count NULLs before binding a role (especially an amount/measure).
- **REST attributes ≠ physical column names.** Both namespaces are needed:
  REST `SupplierNumber` ↔ SQL `SEGMENT1`; REST `CreationDate` ↔ SQL `CREATION_DATE`.
  Map role → physical column once, in the module's route map (the phased plan in
  `../plans/PHASED_PLAN_ASSETS_REFUSALS.md`) — not in a SQL emitter.

**Checkpoint —** the documented table/column list is confirmed on the pod (or the reason the SQL runner cannot answer is recorded) — the SQL you ran and its output are in the evidence file; nothing from this step became a runtime query.

### Step 11 — Measure the REST ↔ SQL gap

Write both counts into the evidence file and state which world the answer will
report:

| Measurement (Window 42, dev37) | REST | SQL |
|---|---|---|
| completed inventory transactions | 3,614 rows over `q=TransactionId>0` | `INV_MATERIAL_TXNS` 36,510 / `INV_UNIT_TRANSACTIONS` 80,023 |
| pick slips | 0 visible rows | `INV_PICK_SLIP_NUMBERS` 8,405 |
| external bank accounts | 0 visible rows | `IBY_EXT_BANK_ACCOUNTS` 801 |
| payables payments | 8,475 | `AP_CHECKS_ALL` 8,475 (agrees) |

When REST < SQL, this is **data security**, not absence. When REST = SQL, the two
worlds agree on the population. When the pod's SQL runner cannot execute
(`SELECT 1 FROM DUAL` rejected), **record that** in the route map — never guess
a column name (the F-070 rule). The gap is recorded as a gap, never emitted as a
query.

**Checkpoint —** the REST↔SQL count table (both numbers, and rows/pages) is in the evidence file and the verdict states which world the answer will report.

### Step 12 — Record the discovery verdict

- `evidence/wNN_probe*.txt` — raw probe output.
- `evidence/wNN_probe_VERDICT.md` — one line per candidate resource: EXISTS / ABSENT
  (with how many names tried) / NOT ENUMERABLE (why) / FINDER-ONLY / VISIBLE-0, plus
  the counts.
- `evidence/wNN_metrics.json` — the counts you will quote in the docs.
- The module dossier (Step 6) with provenance.
- **The verdict class.** Name it explicitly, including the two classes measured
  in Window 03 for Assets:
  - `REST-BLOCKED (LOV-ONLY)` — the module has no business REST resource at all
    (only LOV collections); a SPIRE query target cannot be built on LOVs alone.
  - `REST LOOKUP-ONLY` — single-record lookups (e.g. the `erpintegrations`
    READ handles) and LOVs exist, but **no list, totals, depreciation-by-period
    or proceeds / gain-loss** over REST. The module cannot clear the module DoD
    over REST alone; the gap is recorded and the route is the phased plan
    (`../plans/PHASED_PLAN_ASSETS_REFUSALS.md`).

**No tool is written and no KG row is seeded until this verdict/dossier exists.**

---

## C — Tool and wrapper

**Checkpoint —** `evidence/wNN_probe_VERDICT.md` (one line per resource: EXISTS / ABSENT / NOT ENUMERABLE / FINDER-ONLY / VISIBLE-0) and `evidence/wNN_metrics.json` exist and the **verdict class is named** before any tool or KG row is written.

### Step 13 — Read the prompt set, or note it is to be written later

For an existing entity, open `prompts/archive/sme/entity_NN_<Entity>_10.txt` and, for
each of the 10 prompts, write down which
`target_entity`/filters/`include`/`aggregate` it must produce. The prompts are
the **specification** of the tool's argument surface. Before running any prompt
file, replace any `{PLACEHOLDER}` fixture with a real pod value — curl the
fixture ids first (`entity_02` once measured PO 55040, which is 404 on dev37) —
and record the ground truth in the file header comment.

For a brand-new module with no prompt files yet, the baseline set is generated in
Step 27 — use the **standard template shapes** below as the specification of the
tool argument surface.

Typical shapes (they repeat across entities):
1. list the collection (a bounded sample + total);
2. a status-filtered list (active / inactive / expired / a bare status word);
3. "a specific X" — by id/number/name;
4. a date window ("created this year", "effective between March and June");
5. "missing required details" — rows where a required column is blank;
6. "share the status" / breakdown / grouped count;
7. "history" / "recent activity";
8. "summary" — count only;

**A keyed-lookup entity is a second template class.** Shapes 1, 2, 4, 5, 6, 8 and
9 assume a listable collection. A lookup-only entity (Assets `getAssetInformation`,
`getAssetTransactionHistory`, ...) has no list to ask them of; its surface is the
**key argument(s)**, and the only answerable shape is "a specific X by key".
Anything else must produce a named, specific refusal saying **which key** is
needed — and, per the house rule, what the lookup cannot do even with the key.
9. a scope question (business unit / organization / country);
10. an unanswerable question — the refusal must be specific, not generic.

The standard arguments **every** entity's standard file asks for (they are declared
on every tool for this reason): `created_from`/`created_to`, `missing_records`,
`status`, `active_only`, `inactive_only` (with parser aliases `active`/`inactive`),
`scope_contains`, `group_by`, and the entity-specific ones.

**Run the demand-coverage gate — it closes Step 13.** Before any tool is written,
the module's demand must be accounted for against what the allowed interfaces can
actually reach; this is the step that would have caught the 32.6 % at the start
of the window instead of at Step 29:

```bash
.venv/bin/python scripts/gate_demand_coverage.py --application <Application> --module <Module>
```

The gate reads the KG only (`kg_module_object`, `kg_module_column`,
`kg_module_route`, `kg_demand_family`), prints the summary and the 47-family
table, and **exits 1** on any violation:

- an object of the module dictionary with no route verdict (scope `'*'`)
- a column-level route row naming a column not in the dictionary
- **no demand families seeded** — without them the gate would pass vacuously
- a family verdict other than `COVERED` / `GAP` (an "unknown" family cannot
  clear the gate)
- a `COVERED` family with no `covered_by`, or whose `covered_by` names an object
  that is not in the dictionary or whose object-level route is `NONE` — a
  COVERED claim must point at a real route
- a `GAP` family with no measured reason

A family with **no route and no recorded gap record fails the gate**: it is
neither answered nor disclosed. **Record the gate result (the command, the
counts, and the family table) in the module dossier** before moving to Step 14 —
the dossier is where the verdict of "what this module can and cannot answer"
lives. [Worked example: `../dossiers/financials/assets_DOSSIER.md` §11 —
231 objects, 128 reachable columns on 10 objects, 47 families all GAP, exit 0.]

**Learnings — the gate is not the only reconciliation (F-102, P-W04-3).**
- The gate proves every OBJECT has a route verdict; it does not prove every
  LIVE collection has an ENTITY. For Cash Management the route map already
  named the `cashPools` resource (2 rows) yet the KG carried no `CashPool`
  entity, so `list the cash pools` was refused `unknown_entity` (F-102).
  Before Step 26: list every route row whose `reach` is LIST and check each
  reached collection has a `kg_entity` row with a `('none', tool)` binding —
  the route map vs the KG is the diff that finds a missing tool.
- `scripts/sql/gen_module_route_kg.py` was Assets-hardcoded: a second module
  sharing the dossier needs its own builder and a module dispatch
  (P-W04-3). Check the `module` the generator writes before trusting its
  output.

**Checkpoint —** each of the 10 prompt shapes is mapped in writing to `target_entity` + filters/args, and `scripts/gate_demand_coverage.py --application <App> --module <Module>` exits 0 with its family table pasted into the dossier.

### Step 14 — Build the tool function

`src/spire/mcp_server/tools/<module>_...py`. Reference implementations:

| Pattern | Example file |
|---|---|
| Shared "shelf" for a plain list/reference collection | `src/spire/mcp_server/tools/inventory_w42_shelves.py` (uses `shelf.py`) |
| Child/edge tool | `procurement_children.py`, `ap_invoice_lines.py` |
| Bespoke aggregation | `aggregate_invoices.py`, `aggregate_outstanding_invoices.py` |
| Shared generic response (`HcmEntityResponse`) | `hcm_globalhr.py`, `absence.py` |

**When the entity sits behind a use-case operation** (Step 6: `POST
/erpintegrations` with `OperationName: processTransaction-<handle>`), add the
missing HTTP verb to `src/spire/fusion/client.py` first (`FusionClient.post`;
Window 03 added it — the client had only `get`/`total_results`), and call the
handle through a **code-level allow-list of READ handles**
(`_READ_HANDLES`): the same endpoint also carries WRITE handles that commit
immediately (Assets: 13 write handles). Never take the handle name from user
input, and never parameterise the allow-list.

**Use-case wire contract** (measured Window 03, 2026-12-17):

- HTTP **201** on success — `raise_for_status()` never fires on a pod error.
- response `ParameterList` is a **JSON string inside JSON** (double parse); keys
  are `X_`-prefixed and **every value is a string** (numbers not converted, keep
  verbatim).
- multi-row results are comma-joined parallel `*_TBL` lists, blank positions
  kept (`',299'`).
- dates arrive in three shapes, including **DD-MM-YYYY** (`03-01-2014 09:24:20`
  = `FA_RETIREMENTS.DATE_EFFECTIVE` 2014-01-03) — normalise to ISO and verify the
  day order against SQL once.
- errors are **HTTP 201 + `X_RETURN_STATUS='E'`** — the tool must convert them to
  an empty `ToolResult` carrying the pod message in `notes` and `empty_summary`.
- on single-row handles keep each `*_TBL` field VERBATIM under its own name
  (never split, never overwrite a scalar: `X_UNITS` vs `X_UNITS_TBL`, and 127
  asset descriptions contain a comma while the handle does not quote values).
  On list handles verify all parallel lists have equal length and **REFUSE**
  (do not mis-align) when they differ.

**Keyed-lookup parameters** — probe which parameters are optional, what the
default is, and what an unknown key returns before writing the tool; disclose a
defaulted argument in `notes`. Measured: `getAssetInformation` answers S with
66 keys when `P_BOOK_TYPE_CODE` is omitted (adds `X_CORP_BOOK_TYPE_CODE`) and 65
with a book; the two histories and the book-period handle **require** a book
(empty book → E from `FA_BOOK_CONTROLS`); `getMassAddition` answers S with only
`X_RETURN_STATUS` for an unknown id (so a returned row belongs to the id asked
for — stamp that id onto the row and disclose it; a handle that returns no id
field of its own still needs a `canonical_id_field`, so declare the stamped one).

**A key shape the pod rejects is not an error to transfer to the reader.**
Measured: `ASSET_ID 141010` has `ASSET_NUMBER 111069` (ids and numbers diverge),
and both a real number sent as `P_ASSET_ID` and an id sent as `P_ASSET_NUMBER`
answer the same generic bad-key E. A keyed lookup whose two key shapes differ
needs a documented **fallback** (number → id, id → number) with a disclosure
note, not a bare pod error.

**No-rows answer shapes are not stable.** Measured for
`getAssetRetirementHistory`: E + `X_MSG_COUNT='0'` + no message, and E +
`X_MSG_COUNT='1'` + "couldn't be completed" — both mean no rows for an existing
asset; a bad key carries `ORA-01403` / "must enter a valid value" and must be
reported as an error. Use the `ORA-01403`/"must enter a valid value" fragment as
the bad-key veto.

A tool's shape:

```python
async def search_items(
    client: FusionClient,
    item_id: int | None = None,
    item_number: str | None = None,
    name_contains: str | None = None,
    item_class: str | None = None,
    organization_code: str | None = None,
    status: str | None = None,
    active_only: bool | None = None,
    inactive_only: bool | None = None,
    created_from: str | None = None,
    created_to: str | None = None,
    missing_records: bool | None = None,
    scope_contains: str | None = None,
    group_by_status: bool | None = None,
    group_by: str | None = None,
    limit: int = 25,
) -> ToolResult:
    ...
```

**Contract** (`src/spire/mcp_server/tools/tool_result.py`):
`ToolResult(items, total_available, limit_applied, truncated)` — the four core
fields — plus optional `notes` (reader-facing caveats) and `empty_summary` (the
sentence shown when the result is a verdict over an empty set — **a
`count_only` question reads it too**: when the count is zero and the step
supplied one, that sentence is the summary, never "There are 0 …").
`truncated` is True only when the total is known and exceeds the returned items;
`total_available` must be the **filtered** count, never the pod total.

**An error inside a 2xx body becomes an empty `ToolResult`** — never an exception
thrown to the reader.

**Learnings — the standard arguments and the shared matchers (F-099, F-101).**
- **Every tool of the module accepts the standard arguments** (Step 13's list:
  `created_date`, `missing_records`, `status`, `active_only`, `inactive_only`,
  `scope_contains`, `group_by_*`) or refuses them with a named reason. A tool
  built by hand without `missing_records` refused `show the bank accounts with
  missing details` as `unsupported_filter` (F-099) although the route existed.
  After building a tool, diff `inspect.signature(fn).parameters` against the
  standard set.
- **One country matcher, never a local equality.** The parser emits ISO codes
  (`'US'`); the pod stores display names (`'United States'`). A new tool that
  used `_same(row['CountryName'], 'US')` matched 0 of 99 banks (F-101) while
  its sibling already used `_country_matches`. Reuse the shared matcher for
  every country predicate.

**Checkpoint —** the tool file exists; `inspect.signature(fn).parameters` covers the standard argument set (Step 13's list) and a direct call returns a `ToolResult` whose count matches the measured pod count.

### Step 15 — Use the shelf helper for list/reference collections

`shelf.py` gives `Shelf` (the measured shape of one collection) and
`query_shelf(...)`. Key `Shelf` fields and why they exist:

| Field | Meaning / measured reason |
|---|---|
| `path`, `label`, `fields`, `order_by`, `entity_noun`, `id_field`, `name_field` | identity + projection |
| `status_field`, `active_codes`, `inactive_codes` | status filter/grouping |
| `scope_field`, `date_field` | scope + created-range filters |
| `max_pages`, `page_size` (500) | fetch budget; `max_pages=1` for a list answer with `totalResults`, raised for count/group |
| `missing_fields` | the "missing required details" columns |
| `default_clause` | a `q=` sent only when no more selective clause applies (collections that return 0 unfiltered but page with `q=`) |
| `status_queryable` | whether `q=<status>` works server-side (`/inventoryOrganizations` answers 0 ⇒ False) |
| `name_server_query` | whether LIKE may be pushed (FSCM is case-sensitive ⇒ usually False) |
| `date_server_query` | whether the date column is queryable server-side (HCM `/locations` answers 400 for `CreationDate` ⇒ False) |
| `derived_status` / `active_predicate` | when the row has no status column, derive it (EndDate < today ⇒ Expired) |
| `row_count_authoritative` | the walked count wins over an overstated `totalResults` |

`query_shelf` returns a `ToolResult` or a grouped dict (shape tag in
`AGGREGATION_SCHEMAS`, builder in `_LOCAL_AGGREGATION_BUILDERS`).

**When to use `query_shelf` vs `query_prefetched_rows`.** `query_shelf` always
sends `fields=shelf.fields`. Use `query_prefetched_rows` instead when (a) any
shelf field is 400 in `fields=` (measured: `fixedAssetCategoriesLOV`
`_MAJOR_CATEGORY`/`_MINOR_CATEGORY`) — walk with `page_all(fields=None)` — or
(b) the key is **non-numeric** (`query_shelf(id_value=…)` pushes
`f"{id_field}={int(id_value)}"`, so the string key `BookTypeCode` cannot be
expressed; use `extra_equals` / `name_contains`).

**The helper accepts `empty_summary=`** (on both `query_shelf` and
`query_prefetched_rows`). When the collection has no usable date column, the
shelf's `empty_summary` states the whole-collection read and that no newest-row
date exists instead of quoting one. The sentence must be **self-contained**: if it
names the conditions, it must print them; a locally-applied condition writes no
note, so never say "see the notes for the conditions".

**A boolean group flag arrives as the dimension name.** The parser can emit
`group_by_currency='CurrencyCode'`; `first_group` must treat a truthy string as a
request for that flag's dimension (and an explicit `false`/`no` as unset), while a
boolean generic `group_by` is still a refusal (`blocker`), never a silent
fallback. The wrapper args for the `group_by_*` flags are typed `str | bool | None`
for the same reason.

**Trap:** `str(r.get(f) or "")` turns a boolean `False` into `""` — an
`inactive_only` filter over an `ActiveFlag` shelf returned 0 rows for a real `False`
row. In shelf predicates use `("" if r.get(f) is None else str(r.get(f)))`.

**Learnings — the disclosures a filtered/grouped answer owes (F-104, F-105,
F-107).**
- **A substring match over a name discloses the split when more than one
  distinct name matches.** `bank_contains='Bank of America'` matched 31
  accounts over 3 bank names while 27 carry the exact name; the answer said
  31 (F-104). The branch tool already named the split, the account tool did
  not. A phrase-match count is a disclosure, not a bare number.
- **A disjunction reports the per-flag counts.** The use-flag partition
  printed "133 disbursement (PayUseAllowedFlag or ApUseAllowedFlag)" — the
  reader cannot see 67 vs 128 (F-105). When the predicate is an OR, print
  each flag's count too.
- **A local-filter note names the local filters.** `query_shelf` printed "17 of
  them do not satisfy the condition" (F-107), which reads as if the server
  `q=` clause failed. `_local_filter_labels()` now names each client-side
  filter ("CountryCode = 'AE'; RequiredFlag = 'true'") and states that the
  server clause matched all 25.

**Checkpoint —** the Shelf fields are filled from the Step 8–9 measurements, the `query_shelf` vs `query_prefetched_rows` decision is recorded, and the disclosures (a name-match split, per-flag counts for an OR predicate, the local-filter labels) print in the tool's `notes`.

### Step 16 — Handle the boolean-argument trap

The parser can emit an unbound filter as the **boolean `True`** (e.g. a date range
named with no dates). FastMCP validates arguments before the tool runs, so a
`str`-typed arg rejects `True` as
`Input should be a valid string [input_value=True]`.

Two rules:
- Wrapper signature types date/name args as `str | bool | None`; the shelf
  coerces booleans to `None`.
- A KG filter's `tool_arg_name` must point at a **boolean** arg for an implicitly
  valued filter (`active_only`, `missing_records`, `on_hold`), never a string arg.

**A boolean is not a value — and a filter that cannot be applied is a REFUSAL.**
Measured on the Assets shelf:

- `normalise_status(True, …)` returned `(None, True, None)` because `str(True)
  .casefold() == 'true'` is an active alias — so `status=True` silently became
  `active_only=True` (categories 78 instead of 79). **A boolean `status` is
  ignored**, not aliased.
- `created_from` / `created_to` / `name_contains` / `status` / `scope_contains` /
  `id_value` / `extra_equals` / `extra_contains` given a boolean were silently
  set to `None` and the whole collection was returned with `notes=None`. They must
  be **blockers**: an empty `ToolResult` whose `notes` + `empty_summary` name the
  filter ("…was requested without a value (a flag was sent, not text), so it
  cannot be applied"). A bool generic `group_by` reports the dimension as not
  recorded.
- Root causes of "filter not applied": (1) the bool-to-active alias above;
  (2) the parser emitting a value-less flag (`value: true`) that is forwarded as
  `True` into a string arg; (3) the shelf dropping bools and absent-column
  filters to `None` and returning the whole collection. Each needs a test.

**Learnings — the argument-shape trap is wider than booleans (F-100, F-098).**
- A wrapper arg the parser can emit in more than one shape must accept every
  shape at the boundary: `created_date` arrived as a bare ISO string for
  `transfers in 2026` and FastMCP raised `Input should be a valid dictionary
  [created_date]` before the tool ran (F-100). Type it
  `dict | str | bool | None` and coerce inside the tool.
- **F-098 (fixed 2026-12-19): a LIST-typed arg the parser can emit as a
  scalar.** `search_gl_balances` rejected `periods: '6'` ("the last 6
  months") with `Input should be a valid list`. Type it
  `list | str | int | bool | None`, coerce in the tool — and read a bare digit
  as a COUNT of periods, not a period name — and set the value from the
  supplied list BEFORE the no-period fallback (a trend question names a window
  and no single period).
- The durable fix belongs in the shared argument-coercion layer, not one tool
  at a time — when you add an arg, list the shapes the parser can emit for it
  and accept them all.

**Checkpoint —** every wrapper arg the parser can emit in more than one shape is typed as a union, each shape has a guard test, and a boolean sent to a string arg is a blocker (never a silent `None`).

### Step 17 — Follow the tool house rules

- **Declare + name + accept + forward in ONE commit.** (KG filter row **and**
  parser-block mention **and** MCP wrapper arg.) Window 36 lost 19 prompts by doing
  them in three passes.
- **Accept the parser's filter-type aliases** — the parser emits `active` / `inactive`,
  not `active_only` / `inactive_only`. Declare both; `tool_arg_name` points at the
  real arg.
- **Return `total_available` filtered**, and disclose samples (`sampled` note,
  `truncated`).
- **Every accepted argument must be exposed on the MCP wrapper** (Step 18) — the
  wrapper signature is what FastMCP validates against, and its default **shadows**
  the tool's default.
- **Drop placeholder scope values** (`selected`, `applicable scope`) —
  `shelf.placeholder_scope()` does it + note; the note's wording is conditional
  on the shelf carrying a `scope_field` (never say "show the scope column" for a
  shelf with no scope column).
- **A filter pushed as `q=` is re-tested locally too.** Never skip the local
  predicate because a server clause was sent: if the pod ignores or widens the
  clause, rows that fail the condition come back with no signal. When the local
  test removes rows, a note says the filter was applied locally; `total_available`
  keeps the pod total only if the local test removed nothing.
- An empty grid is stated with the **newest row date** ("nothing after 2026-09-01"),
  never a bare "none" — or, where the collection has no date column, say so.
- **Every tool accepts the standard arguments** (F-099: a hand-built tool
  without `missing_records` refused `show the bank accounts with missing
  details` as `unsupported_filter`). Before the cold run, loop the module's
  tools and check `created_date`, `missing_records`, `status`, `active_only`,
  `inactive_only`, `scope_contains` and the `group_by_*` flags are accepted —
  or refuse with a named reason rather than an `unsupported_filter`.

**Checkpoint —** the module's tools looped against the standard argument list: every arg accepted or refused with a named reason — no `unsupported_filter` on a declared filter.

### Step 18 — Expose the MCP wrapper (every argument)

For every new tool add a `@mcp.tool()` wrapper in
`src/spire/mcp_server/server.py` exposing **every** argument and forwarding
**every** one:

```python
@mcp.tool()
async def search_items(
    item_id: int | None = None,
    item_number: str | None = None,
    name_contains: str | None = None,
    item_class: str | None = None,
    organization_code: str | None = None,
    status: str | None = None,
    active_only: bool | None = None,
    inactive_only: bool | None = None,
    created_from: str | bool | None = None,
    created_to: str | bool | None = None,
    missing_records: bool | None = None,
    scope_contains: str | None = None,
    group_by_status: bool | None = None,
    group_by: str | None = None,
    limit: int = 25,
) -> dict:
    """List ITEMS ... (describe the measured shape and gaps)."""
    async with FusionClient(_persona) as client:
        result = await _search_items(
            client, item_id=item_id, item_number=item_number,
            name_contains=name_contains, item_class=item_class,
            organization_code=organization_code, status=status,
            active_only=active_only, inactive_only=inactive_only,
            created_from=created_from, created_to=created_to,
            missing_records=missing_records, scope_contains=scope_contains,
            group_by_status=group_by_status, group_by=group_by, limit=limit)
        return result if isinstance(result, dict) else result.to_dict()
```

Also add the tool to the module docstring's tool list at the top of `server.py`.

**Check:** `grep -n "async def <tool>" src/spire/mcp_server/server.py` shows every
parameter of the tool function — a missing one is a pydantic
`unexpected_keyword_argument` **after a clean parse** (it looks like a planner bug,
not a wiring one).

**Learning (F-100): the wrapper signature is what FastMCP validates.** A parser
shape the signature does not accept is a runtime `Input should be a valid …`
ERROR before the tool runs. Type each argument as the union of the shapes the
parser can emit (`dict | str | bool | None` for a date range, `str | bool | None`
for a name, `int | str | None` for an id), and add a guard test per shape.

---

## D — Knowledge graph

**Checkpoint —** `grep -n "async def <tool>" src/spire/mcp_server/server.py` shows every argument of the tool function on the wrapper, and the module docstring's tool list names the tool.

### Step 19 — Write the KG generator

**B1 (2026-12-20): the entity rows come from the entity spec, not a hand-written
generator.** The entity-level KG rows (`kg_entity`, `kg_entity_field`,
`kg_entity_filter`, `kg_entity_tool`, `kg_vocabulary`) are rendered by
`scripts/gen_entity_plumbing.py` from `specs/entities/<Entity>.yaml` into
`scripts/sql/generated/<module>_entities.sql` (Step 5, Appendix H) — commit
that file; do not hand-edit it. `scripts/rebuild_kg.py` loads
`scripts/sql/generated/*_entities.sql` after `kg_schema.sql` and the module
seeds; a converted entity's hand rows are removed from `kg_schema.sql` (the
spec is the single source — both would collide on the KG primary keys).

What still needs a hand-written generator: the module dictionary and route-map
rows (`scripts/sql/modules/<application>/<module>.sql`,
`scripts/sql/gen_module_dict_kg.py` / `gen_module_route_kg.py` — Steps 13 and
15). When a generator is still needed it writes `/tmp/wNN_kg_block.sql`; append
that block to `scripts/sql/kg_schema.sql` and rebuild. Hand-editing the seed is
how drift and silent-empty KG happen.

*Note: a planned one-time change splits the seed into per-module fragments
(`scripts/sql/seed/<module>.sql` + an ordered manifest). When it lands, this
step writes the fragment instead of appending to `kg_schema.sql`, and a spare
step is inserted after Step 21.*

Generator anatomy:

```python
ENTITIES = {
  "Item": (search_items_fn, "search_items", "ItemId", "ItemNumber",
           FSCM + "/items", "inventory",
           "AN ITEM — ... measured description: keyed-ish, q=ItemId>0 enumerates "
           "9,888 rows (20 pages of 500, 146 s), 489 attributes, statuses ..."),
}
FIELDS = {
  # (field, role, data_type_hint, description) — the 3rd element is a
  # data_type_hint ('string' / 'numeric' / 'iso_date'), NOT a filter type.
  "Item": [("ItemNumber", "canonical_id", "string", "Item number."),
           ("ItemStatusValue", "status", "string", "Active 8,903 ..."), ...],
}
FILTERS = {
  "Item": [("by_id", "item_id", None, "ItemId", "Exact ItemId."),
           ("created_date", "created_from", "created_to", "CreationDate",
            "CreationDate range."),
           ("missing_records", "missing_records", None, "...",
            "Rows missing number/description/class/status."),
           ("status", "status", None, "ItemStatusValue", "..."),
           ("active_only", "active_only", None, "ItemStatusValue", "Active (8,903)."),
           ("inactive_only", "inactive_only", None, "ItemStatusValue",
            "Inactive (7) + Development (33)."),
           ("active", "active_only", None, "ItemStatusValue", "Alias of active_only."),
           ("inactive", "inactive_only", None, "ItemStatusValue", "Alias."),
           ("scope", "scope_contains", None, "OrganizationCode", "...")],
}
GROUPS = {"Item": ["group_by_status", "group_by_item_class", ...]}
SYNONYMS = {"Item": [("item", "Row 109."), ("items", "Plural."), ...]}
```

`main()` writes, in order:

1. `INSERT INTO kg_entity VALUES (name, pk, display, path, description, module)`
   (assert the description is **≤ 2000** chars).
2. `kg_entity_field` rows.
3. For every entity: a `filter_type='none'` **default fetcher** row in
   `kg_entity_tool`, one row per filter type, one row per group arg. For a
   **keyed-only** entity still declare a `('none', lookup_tool)` row: with no
   row at all a filter-less question reaches `find_entity_tool(entity,'none')`
   and raises `KeyError` (a planner error, not a refusal); with the row the tool
   answers its own specific refusal.
4. `kg_entity_filter` rows for every filter and group arg.
5. `kg_vocabulary` `entity_synonym` rows.
6. `COMMIT;` and a `PROMPT Seeded Window NN: ...` banner.

(No SQL rows: the SQL emitter is deferred (design rule 2a), so a new entity
adds no `sql_overlay` entry — record its physical carriers in the dossier.)

**When the handle returns no id field of its own**, stamp the requested key onto
both/row as `canonical_id_field` (measured: `getMassAddition` returns no mass
addition id; the tool stamps `MASS_ADDITION_ID` from `P_MASS_ADDITION_ID`) and
disclose it in `notes`.

**The generator is ONE-SHOT.** After the block has been appended to
`kg_schema.sql`, re-running it dies on assertion 5 (synonym collision — a
correct guard against a duplicate PK after the drop). To re-run, test against a
pre-block copy of the seed.

**Learnings — the dictionary generator and the missing entity (P-W04-2, F-102).**
- `scripts/sql/gen_module_dict_kg.py` loaded the whole dossier and matched
  BOTH modules once a second module shared it. Pass the module
  (`_load_dossier(dossier, module=...)`); a view whose published query runs
  past 4,000 characters raises ORA-01704 — the writer chunks it with
  `TO_CLOB` (`_sql_clob`). Cash Management seeded 180 objects / 6,309 columns
  / 119 FKs / 289 indexes.
- **A live collection the route map already names still needs an entity**
  (F-102: `/cashPools` returned 2 rows with no `CashPool` entity, so the
  prompt refused `unknown_entity`). Reconcile the route map against
  `kg_entity` before Step 26; build the tool, wrapper, synthesis row, KG
  block, parser rule and classifier regeneration together.

**Checkpoint —** `scripts/sql/gen_wNN_kg.py` emits the hand-written block (module dictionary / route rows) from data and the block is appended to `scripts/sql/kg_schema.sql` (`grep -c <Entity> scripts/sql/kg_schema.sql` is non-zero for a hand-written entity); a spec entity's rows are in `scripts/sql/generated/<module>_entities.sql` and the seed holds none of them.

### Step 20 — Run the generator's five assertions

The generator asserts these **before** writing (because the rebuild drops first and
then aborts):

1. **Every tool argument has a declared filter.** Read via
   `inspect.signature(fn).parameters` minus `{"client"}` and control args (`limit`).
   An undeclared arg is refused at plan time as `unsupported_filter`.
2. **Every role is one of** `projection, canonical_id, reference, display_name,
   date, status, display_id, amount` — a role of e.g. `metric` aborts with
   `ORA-02290` (CHECK) **after the drop**.
3. **No duplicate filter type per entity** — `PK_KG_ENTITY_TOOL` is
   `(entity_name, filter_type)` so a duplicate is `ORA-00001`. (Aliases like
   `active` must be distinct filter types whose `tool_arg_name` is `active_only`.)
4. **All filter column names ≤ 64 characters** — `kg_entity_filter.filter_field` is
   `VARCHAR2(64)`; a 73-char comma list died `ORA-12899` after the drop.
5. **No synonym term duplicates** another new term or an existing term in the seed.

**Checkpoint —** the generator ran with all five assertions satisfied and `/tmp/wNN_kg_block.sql` exists; no `ORA-` error was left behind from an earlier failed run.

### Step 21 — Append the seed block, rebuild and verify the KG

```bash
.venv/bin/python scripts/sql/gen_wNN_kg.py             # writes /tmp/wNN_kg_block.sql
cat /tmp/wNN_kg_block.sql >> scripts/sql/kg_schema.sql
./scripts/rebuild_kg.sh
```

`rebuild_kg.sh` is a thin wrapper around `scripts/rebuild_kg.py` (reads the whole
`kg_schema.sql`, then the module seeds, then `scripts/sql/generated/*_entities.sql`).
It uses `/home/bhagavan/virtenv/spire/bin/python` by
default; `--quiet` is passed through. A spec entity needs no append to
`kg_schema.sql` — the generated file is what loads it; a converted entity's
hand rows are removed from the seed instead.

Verify with `scripts/print_kg.py` (**row counts vs the expected numbers**) **and**
with the authoritative row-count test in `tests/test_kg_metadata.py` — bump BOTH
when a module adds rows. `print_kg.py`'s `expected_rows` are hand-maintained: they
lagged by 9 windows and reported drift on a correct KG while still exiting 0
(`--counts-only`), so it is not a gate on its own. Query the KG
(`SELECT COUNT(*) FROM kg_entity` ...) and update the entity list + module map at
their sorted positions (the POD's binary collation: `ARAdjustment` sorts before
`AccountCreditMemo`).

---

## E — Answer side

**Checkpoint —** `./scripts/rebuild_kg.sh --quiet` is clean, `scripts/print_kg.py --counts-only` prints all ok, `-m pytest tests/test_kg_metadata.py -q` passes, `tests/test_generated_in_sync.py` passes (every spec entity is generated across the five KG tables; the seed registers no spec entity), `scripts/gen_entity_plumbing.py --check` exits 0, and `scripts/build_classifier_context.py` was **re-run after the rebuild**.

**Cross-module hook — run Step 38 here.** Every join key measured in Step 37
must leave this section as a declared **edge** (an include chain), a declared
**compose recipe** (a fan-out join) or a recorded **measured gap** — never as an
unwritten pass of the eyes (F-192, F-198, F-199).

### Step 22 — Wire the synthesis response

The rows the tool returns must become a typed, validated response. Prefer one
shared generic response over a bespoke model per entity when many entities share
a list shape.

1. **Shared generic route** (e.g. `HcmEntityResponse`):
   - `src/spire/synthesizer/hcm.py` — `_HCM_LAYOUT[entity] = (id_field, columns, label)`
     and `_HCM_TITLES[entity] = "Title"`. For these entities the printed count noun
     comes from `_HCM_LAYOUT[entity][2]`, **not** from `_ENTITY_LABEL`.
   - **The columns tuple must NOT repeat `id_field`**: `hcm_table()` prepends
     `id` itself, so a layout that also lists the id prints it twice (measured
     on 4 of the 7 Assets layouts, Step 22, Window 03). A test asserting
     `id_field not in columns` catches it.
2. **Or bespoke registrations:**
   - **`SYNTHESIS_SCHEMAS`** (`synthesizer.py`) — `entity → ResponseClass`.
   - **`_SYSTEM_PROMPT_BY_ENTITY`** (`synthesizer/prompts.py`) — one prompt per
     entity, **naming its gaps explicitly** (and nothing it cannot say).
   - **`_ENTITY_LABEL`** (`synthesizer.py`) — the count noun (F-097: an entity
     answered from another collection carries **that** collection's noun; an
     `APInvoiceBatch` answered from `/invoices` is "invoices").
   - **`response_validation.py`** — `_VALIDATORS` entry + an id set in
     `_collect_valid_ids`; else "No hallucination validator for response type
     XResponse" **after** the fetch succeeded. When a deterministic builder
     coerces an id to `int` (e.g. `build_hcm_list_response._identity()` emits an
     all-digit id as int while the handle returns every value as a STRING),
     harvest **both** representations (string + int) in `_collect_valid_ids` —
     otherwise correct answers die with `HallucinationError: hcm_ids=[100081]`.
   - **`rendering/formatters.py::_format_synthesized`** — an `isinstance` branch;
     without it the answer is `(Unrecognized response shape.)` + the raw pydantic
     repr. (`render_answer` and `render_cli_stdout` both reach it.)
3. **Grouped shapes need THREE registrations** — `AGGREGATION_SCHEMAS` tag (with
   its response class + builder name), `_LOCAL_AGGREGATION_BUILDERS` row, and a KG
   `kg_entity_filter` row. Two of three renders one row with `id: 0`.

**Worked example of a `_SYSTEM_PROMPT_BY_ENTITY` block** (keep the gaps named,
and say that the SUMMARY must say so too):

```
"This is a FIXED-ASSET lookup (the erpintegrations handle getAssetInformation —
 ONE asset by asset_id, asset_number or tag_number, book_type_code optional).
 Rows carry ASSET_NUMBER, DESCRIPTION, COST, DEPRN_RESERVE, SALVAGE_VALUE ...
 The handle returns every value as the pod's string — copy verbatim.
 REST IS LOOKUP-ONLY FOR ASSETS: no REST call lists the register, so a question
 about the whole register or totals is NOT answerable here — say so and name
 the gap; the SUMMARY must say so too."
```

**Learnings — the label table and the refusal list (F-108; F-097 carried).**
- Every entity this module exposes needs a plain-English plural in
  `nl_parser/capability.py::_ENTITY_LABELS` (and its own synthesis label when
  it does not use the shared route). The table covered 22 entities; the
  unknown-entity refusal printed `those records` **135** times (F-108). The
  refusal builder now dedupes the labels and drops the placeholder, so an
  unlabelled entity is OMITTED from "What I do have".
- **Scope the labels to the application you build and record the rest as
  pending.** Window 04 labelled Assets + Cash Management (18); **116 root
  entities remain unlabelled**, listed by module in `FIX_PLAN.md` F-108. The
  window that builds a module labels its entities and removes them from that
  list.
- `tests/test_nl_parser_capability.py::KNOWN_KG_ENTITIES` is a static copy of
  the table — add the same names there, or the guard fails.
- **F-097 (fixed 2026-12-19): the count noun is the ROW GRAIN.** A prompt that
  asks "how many employees" over ENROLLMENT rows printed 5,152 employees (591
  distinct people). A person noun is replaced by the entity's own noun when
  the entity is not a person, and the tool's distinct-count note rides on
  `CountResponse.truncation_notes` (which the count renderer now prints).
  `_ENTITY_LABEL` is the counted COLLECTION's noun — never the prompt's word.

**Checkpoint —** per entity: `SYNTHESIS_SCHEMAS`, `_SYSTEM_PROMPT_BY_ENTITY`, `_ENTITY_LABEL` (or the shared `_HCM_LAYOUT`), a `_VALIDATORS` entry, a `_format_synthesized` branch, and a plural in `nl_parser/capability.py::_ENTITY_LABELS` + `tests/test_nl_parser_capability.py::KNOWN_KG_ENTITIES`.

### Step 23 — Deferred (the SQL emitter is a later feature)

This step used to register every tool in `src/spire/kg/sql_overlay.py`
(`EntitySpec` or `not_expressible`). The SQL emitter is **deferred** (design
rule 2a in `docs/plan/WORKING_STYLE.md`): do not add a new entity to it here.
Instead record in the dossier the **physical carriers** you verified — Fusion
table, column, key, join, derivation — so the emitter can be built later from
the same investigation without re-mining. Keep the step number so later
references stay valid.

**Checkpoint —** the dossier records each entity's physical carrier (table, column, key, join, derivation) and `git diff src/spire/kg/sql_overlay.py` is empty for the new entity.

### Step 24 — Write the parser context block

Add `src/spire/nl_parser/context/<module>/b_<entity>.sysprompt` (one per module
covering all its entities, or per entity as existing modules do) and register it
in `src/spire/nl_parser/context/order.manifest`. Bump
`tests/test_parser_context_assembly.py::_EXPECTED_BLOCK_COUNT` (currently **121**).

**The SHAPE is the generated schema (B2, 2026-12-20).** When the module has a
generated draft schema (`src/spire/nl_parser/schemas/<module>.py`, emitted
from the same `specs/entities/*.yaml` as the B1 plumbing), the parser's
target_entity and filter types are enforced there — an undeclared filter is
rejected (re-asked once, then refused), not repaired. The block keeps only
what a schema cannot carry (disclosures, "never refuse this", what a row
cannot say); do not restate the filter catalogue as prose. A module with no
generated schema still uses the loose `DraftIntent`.

House rules for the block (each is a paid-for defect):

- **Lead with the rule to emit the draft**, never with what the entity lacks.
  ("The collection is empty and has no status column" made the model refuse 3
  answerable prompts.)
- **Name what the prompt asks for → what the row has**, instead of declaring it
  missing:
  ```
  - 'due day rules' / 'due days'  IS `cutoffDay`. Project `cutoffDay`.
  - 'status' / 'active'            IS `enabledFlag`; never say status is unavailable.
  ```
- **Always end with the standard-arguments paragraph** (the ten-prompt file's
  standard args): `created_date` → `{"from","to"}` ISO, `missing_records`,
  `inactive_only` (four words for one reading on a row with no status column),
  `active_only`, a bare status word → a `status` filter, `group_by_status`,
  and "history/recent activity" answered from the row's own dates.
- **`include` takes ENTITY names only** — never "set include_customer in include".
- **A supported shape must be SAID to be supported** — the model refused hold
  grouping as "unsupported aggregation" until the block said otherwise.
- **A boolean group flag is emitted with the value `true`** — "with
  `group_by_status` set to true". A dimension name put in the VALUE
  (`group_by_currency='CurrencyCode'`) is a pydantic `bool_parsing` ERROR at the
  MCP boundary (measured on the Assets cold run, verify 9/10).
- **A bare value whose column is ambiguous goes to the name/fragment filter** —
  never to an exact column the prompt did not name. "show me the MANUFACTURING
  asset categories" → `by_name` (matches major or minor); an exact
  `by_major_category` answered EMPTY (verify 13).
- **A lookup-only module's no-identifier answer states the gap**, not just the
  missing key — and a "missing key" message must also state the SCOPE LIMIT
  (what the lookup cannot do even with the key): e.g. "this reads ONE asset's
  history in ONE book; no REST collection lists these rows across assets".
- **An `empty_summary` must be self-contained** — if it names the conditions,
  it must print them (`(missing required details only)`); never say "see the
  notes for the conditions" when a locally-applied condition writes no note.

**Learnings from Window 04 — four rules, four defects.**

- **Copy an identifier VERBATIM (F-103).** "account BofA-2869" reached the
  model as "BofA" and the substring match returned 500 of 591 transactions
  instead of 322. The block must say: copy the name the prompt gives
  VERBATIM; never shorten it to a fragment.
- **Forbid the wrong filter explicitly (F-106).** `transfer 19021` parsed as
  `from_account: 'BO_BOA_USA'` on one run and as `transfer_number` on the
  next. Two guards: the rule says NEVER emit `from_account`/`to_account` for
  a bare transfer number, and `parser.py::_apply_transfer_number` rewrites
  an account filter the prompt never mentioned into `transfer_number`.
- **A date filter uses the row's own date column (F-109).** "transfers in
  2026" emitted `created_date`, which the tool applies to `TransactionDate`;
  the rule now emits the row's declared `date_from`/`date_to` and the tool
  discloses the bound ("TransactionDate bounded to 2026-01-01 ..
  2027-01-01: 11 of 13 remain"). Keep `created_date` for "created during a
  date range" and for rows whose only date is CreationDate.
- **Name every filter the prompts will ask for (F-102, F-104).** The
  cash-in-transit and cash-to-GL shapes were `unparseable`/`unknown_entity`
  until the block named the filters (`uncleared_only`,
  `statements_requested`). Reuse the phrase -> filter pattern and name the
  gap; do not rely on the model to invent a name.

Example (`payables/b_payment_terms.sysprompt`, excerpt):

```
- 'show me the payment terms' / 'list payment terms' / 'what payment terms exist'
  -> target_entity 'PaymentTerms' with NO filter. This is a LIST (114 rows);
  answer it, never refuse it.

- 'which payment terms are enabled' / 'active' -> target_entity 'PaymentTerms'
  with an 'enabled_only' filter set to true. ...
```

`context_assembly.py` reads the manifest once (`_manifest_pairs`) and fails loudly
if any listed block is missing. `scripts/build_parser_context.py` was the one-time
carve of the old monolith — **not** used for new blocks.

**Checkpoint —** the block file exists, `grep -n <block> src/spire/nl_parser/context/order.manifest` finds it, and `-m pytest tests/test_parser_context_assembly.py -q` passes with the bumped `_EXPECTED_BLOCK_COUNT`.

### Step 25 — Regenerate the classifier prompt

After the KG rebuild, regenerate the classifier menu:

```bash
.venv/bin/python scripts/build_classifier_context.py
```

It reads `kg_entity.entity_name`, `kg_entity.module` and `kg_vocabulary`
(`vocab_kind='entity_synonym'` only — the other vocab kinds do not inform module
choice) and writes `nl_parser/context/routing/classifier_menu.sysprompt`. The router
reads it once at import. **Regenerate it by hand after every KG rebuild** — there
is no tripwire test keeping the menu in sync (checked: no test references the
menu), so a stale menu passes the guard set silently.

Synonyms matter: a prompt phrased with a term not in `entity_synonym` will not route
to the module. Add the colloquial terms ("vendor", "bill", "invoice") in the
generator's `SYNONYMS`.

**Learning (F-102): a new entity is invisible to the router until this step
runs.** The `CashPool` entity was built and its synonyms seeded, but the menu
still refused it until `build_classifier_context.py` was re-run by hand. Do not
skip this step after a partial or second rebuild.

---

## F — Validate the build

**Checkpoint —** `scripts/build_classifier_context.py` re-run after the last KG rebuild and `grep -c <Entity> src/spire/nl_parser/context/routing/classifier_menu.sysprompt` counts the new entity's synonyms.

### Step 26 — Rebuild, run validators and guard tests, restart the stack

```bash
./scripts/rebuild_kg.sh
.venv/bin/python scripts/build_classifier_context.py
.venv/bin/python scripts/validate_kg_schema.py

.venv/bin/python -m pytest tests/test_kg_metadata.py \
       tests/test_nl_parser.py tests/test_router.py \
       tests/test_prompts.py tests/test_parser_context_assembly.py -q

PATH="$PWD/.venv/bin:$PATH" ./spire-host.sh --restart dev
```

Do **not** run the full `pytest` (some files hit the pod and hang — F-087). Run the
guard set above plus any test file you touched.

**Learnings — what the guard set must now include (F-099..F-102, F-108, P-W04-2,
P-W04-6).**
- A **module guard test** asserting the module's dictionary counts (objects,
  columns, FKs, indexes), its route rows, its demand families, the prompt
  slice counts, the wrapper parity (`inspect.signature` includes every tool
  arg) and the synthesis registration. Template:
  `tests/test_cash_management_module.py` (180/6,309/119/289 columns; 333
  route rows; 4 families; 12/21/10 prompt slice).
- Run the route-map vs `kg_entity` reconciliation (Step 13): every live LIST
  collection has an entity bound to a `('none', ...)` tool (F-102).
- `tests/test_nl_parser_capability.py` carries `KNOWN_KG_ENTITIES` (static
  copy of the KG entity set) and `_ENTITY_LABELS`; a new labelled entity
  needs both (F-108).
- Add a guard per argument SHAPE the parser can emit (the F-100 `created_date`
  `dict | str | bool | None` union) — the cold run is too late.
- **F-087 (fixed 2026-12-19): the default `pytest` run must never touch a live
  service.** `tests/conftest.py` deselects `integration`-marked tests unless a
  file is NAMED, `SPIRE_LIVE_TESTS=1`, or `-m` is given; the filter is NOT in
  `addopts` (a marker expression there also deselected a named file). Every
  live-service test file carries the marker, and
  `tests/test_f087_live_tests_are_marked.py` fails when one does not. Run the
  guard set by NAME (the named-file rule is what keeps it runnable).

---

## G — Prompts and scoring

**Checkpoint —** `scripts/validate_kg_schema.py` exits 0, every guard file listed above passes, the module guard test exists, the route-map vs `kg_entity` reconciliation is clean, and the stack was restarted (record its start time).

**Cross-module hook — run Steps 39 and 40 here, before the cold run.**
Step 39 measures every join this module made and appends its rows to the
application's **cross-module capability matrix**; Step 40 runs the generic
cross-module guard set (renderer identity harvest, aggregation both-halves,
planner-refusal termination, uncovered-module disclosure, multi-module routing,
projection of an included child). Both are far cheaper here than after a
60-prompt cross-module cold run (F-190, F-191, F-193, F-198, F-200).

### Step 27 — Generate the prompt set from Oracle's report baseline

The prompt set is **derived from Oracle Fusion's own prebuilt reports**, not
invented: the reports Oracle ships for an application are the baseline of what
that application's users ask for. The step is written for **any** application;
the Financials inventory (`financials-reports.xls`) is only the worked example.

Output — one folder per **application**, named after the application:

| File | Tier | Meaning |
|---|---|---|
| `prompts/<application>/<application>_smoke.txt` | smoke | litmus — the most basic question per report family |
| `prompts/<application>/<application>_verify.txt` | verify | medium — filters, grouping, date windows, parameters |
| `prompts/<application>/<application>_exhaust.txt` | exhaust | hard — multi-source, exceptions, boundary cases, ambiguous phrasing |

Sizes: `smoke` 10–15 (large application) / 5–8 (small); `verify` 20–30;
`exhaust` 8–15. Floor **20 prompts** per application; target **45–60** for a
large application. Scale with the application's report count and its Tables /
Views count (module tracking workbook), not a single constant.

**Module scope.** One file per APPLICATION, built module slice by module slice: a
module appends its prompts into the application's matching tier file, each block
carrying `# Module: <module>`. When only one module of the application is built
(the bootstrap pilot), the same sizes apply to that module slice — record the
module in the file header.

**Learning (P-W04-6).** The tier files are shared per application: a module
APPENDS its slice and leaves the previous module's prompts untouched (Assets'
46 stayed as they were; Cash Management added 12 / 21 / 10). Any prompt-count
guard on the tier file must count by `# Module:` block — hardcoding the earlier
total broke the guard tests the moment a second module was added.

1. Open the application's **Analyze and Report** page —
   `https://docs.oracle.com/en/cloud/saas/<portal>/<release>/analyze-and-report.html`
   (Financials: `https://docs.oracle.com/en/cloud/saas/financials/26d/analyze-and-report.html`).
2. Follow the prebuilt-report links to the report inventory — for Financials the
   `financials-reports.xls` and the per-module predefined-report books (GL,
   Payables, Receivables, other Financials, Financial Reporting Center
   statements). Use only the official inventory; do not invent report names.
3. For each report read its name, description and module/sub-area, and — where
   published — its documented columns, filters and data source (report doc / BI
   subject area reference). **The Financials inventory
   (`financials-reports.xls`) publishes none of columns / filters / data source**
   — record those three as `null` and let the prompt cover only what the
   description states; ground truth must be probed from the pod. Store the report
   extract (name, description, type/subtype, catalog location, sample, run type,
   roles + citation) per the storage rules in Step 6. (The `.xls` is legacy BIFF
   — read it with `xlrd`, not openpyxl.)
4. Map each report to its module in `Modules` so per-module coverage is
   visible.
5. Write the prompts. One prompt per report family/section for `smoke`;
   filter/grouping/date-window variants for `verify`; multi-source, exception
   and boundary cases for `exhaust`.
6. Each prompt block carries a header:

   ```
   # Report: <report name>
   # Source: <url or xls sheet>
   # Module: <module>
   # Tier: <smoke|verify|exhaust>
   # Ground truth: <the probed pod value or expected gap>
   <the prompt, one line>
   ```

7. Replace every `{PLACEHOLDER}` fixture with a real pod value (probe it first)
   and record the ground truth **per prompt** in the `# Ground truth:` line.
8. Register the new set files in `scripts/manifests/promptkit_sets.yaml` (and the
   three tier manifests `smoke_sets.yaml` / `verify_sets.yaml` /
   `exhaust_sets.yaml`) so the batch runs include them — **and bump the
   hand-maintained `# Split of promptkit_sets.yaml: smoke=N, …` count line at the
   top of each tier file**.
9. Stop here — this step **generates** the set only. Running and scoring are
   Steps 28–29; comparing the new baseline against the current prompt set is
   separate work. A prompt that arrives later and is not in this set follows
   *New prompts arriving after the baseline set* (see *Application vs module*).

**A larger corpus beside the baseline (Phase 4, Assets worked example).** The
three tier files are the comparison baseline — once a module has been scored
against them they are not rewritten. Test depth comes from two ADDITIONAL
generated files, so the baseline stays comparable while the coverage grows:

| File | What it holds | Consumed by |
|---|---|---|
| `prompts/<app>/<app>_assets_matrix.txt` | `EXPECT=... \|\| prompt` lines, **complete over `kg_entity_tool`** for the module — one case per `(entity, filter_type)` plus the multi-filter spans and the refusals | `scripts/score_parser_prompts.py --file` (parser only, no tools) |
| `prompts/<app>/<app>_assets_depth.txt` | the full-pipeline corpus in the block format above (`# Tier: depth`) — composed targets, gaps, key forms, disclosures, refusals | `scripts/run_prompt_set.py --prompt-file` |

Both are generated (`scripts/gen_phase4_assets_corpus.py`), with the prompt →
expected-parse map in `evidence/…_parse_map.json`, so the corpus is diffable and
regenerable. A test asserts the matrix covers every KG binding — a binding with
no case fails the suite. **A refusal case must be a prompt nothing can answer**:
"show the open purchase orders" is NOT a refusal under the full assembly (it
routes to `PurchaseOrder/status`), so refusal prompts are probed before they are
written into the corpus.

**Corpus phrases must be unambiguous (Window 08, no `F-` id — generated corpus,
not product code).** Two phrases failed on first record and were fixed in the
generator, not the parser: `collection promises named 12345` (a bare id after
`named`) and `number collections data points` (a bare type word). Use a concrete
nullable value (`… named TXN-100`) and a full synonym (`… data points with data
type Number`). When the parser has a **valid alternative** parse (here
`transaction_number` for the `name` filter), encode both with `filter_any:<a>|<b>`
(the F-130 rule) rather than rephrasing until only one answer is accepted.

**The corpus folder name is a SLUG, not the module key (2026-12-24).** The
folder is `prompts/<app>/<slug>/` with files `financials_<slug>_{matrix,depth,parse_map}`,
where `<slug>` is the module key unless `scripts/prompt_slugs.py` maps it to a
shorter one (the long module keys were shortened 2026-12-24: `financialsforasiapacific`
→ `apac`, `oraclemiddlewareextensionsforapplications` → `middlewareext`,
`financialsforregionallocalizations` → `regional`, ...). The **module key** is
never shortened — it stays the KG / router identity, the `.sysprompt` folder,
the test-file stem and the generator script name. Generators write through
`prompt_slug(<key>)`; `scripts/check_step_outputs.py` looks through the same
function; the promptkit manifests name the file by path. The full file/folder
reference is `prompts/PROMPT_SETS.md`.

**Checkpoint —** the three tier files carry the module block (`# Module: <module>`, Report/Source/Tier/Ground-truth header lines), the per-block prompt counts are recorded, the manifests register the files and the `# Split of promptkit_sets.yaml` line is bumped — plus, once the module has been scored on the baseline, the Phase 4 `_matrix.txt` + `_depth.txt` files, their generator (`scripts/gen_module_corpus.py`) and the completeness test beside them.

**Cross-module hook — run Step 41 here.** The new module's cross-module prompt
block is written in THIS window, beside its own prompts — one or two prompts per
already-shipped module pair, each anchored on a Step 37 fixture and carrying the
measured Step 39 verdict as its ground truth. Waiting until the end of the
application to write the cross-module set is what turned one module addition
into a six-window discovery wave (Windows 12–17).

**Record the golden (B3, 2026-12-20).** Once the module's matrix passes on
the live parse, freeze it so a later deterministic change can be verified
without the LLM:

```bash
.venv/bin/python scripts/score_parser_prompts.py \
  --file prompts/<application>/<module>/<application>_<module>_matrix.txt \
  --record tests/golden/intents/<module>.json
```

Commit the golden file. It is a snapshot (record date / provider / model are
stamped in it) — re-record when the prompt block, the model, the provider or
the KG changes (a KG or vocabulary change invalidates every key loudly, by
design). The replay lane is described at Step 28.

**Recording one module invalidates every earlier module's golden** (Window 08):
the key is a hash of the full system prompt, which embeds the KG menu — so the
menu change that registers a new module's synonyms breaks every older golden.
The observable is `tests/test_golden_intents_replay.py` (the Revenue Management
golden, `integration`-marked, deselected by the default unit run) raising
`MissingGoldenError`. Do one of two things in the same window: **re-record** each
affected golden (`--record`, same matrix, live key — cheap: the matrix itself is
replayed from the new golden, no extra logic), or record the staleness in the
close. Do not leave it unexplained.

### Step 28 — Cold-run the prompt file

One prompt file per invocation, foreground, cache off (D-8a: no `nohup`, no `&`):

```bash
SPIRE_INTENT_CACHE_DURATION=-1 .venv/bin/python scripts/promptkit.py \
  --run --prompt-file prompts/<application>/<application>_smoke.txt \
  > evidence/wNN_eNN_<Entity>.log 2>&1
echo "rc=$?"
grep -c '^PROMPT:' evidence/wNN_eNN_<Entity>.log    # must be 10 (or the file's count)
grep -c '^ERROR'   evidence/wNN_eNN_<Entity>.log    # must be 0
```

**Invariants before scoring (never score an environment error):**
- Expected `PROMPT:` count, `0 ERROR`.

**Measured cost of the cold tier (Window 08, 2026-12-20 — budget from these
numbers, they are the fixed tax of every module):**

| Run | Prompts | Wall time (measured) |
|---|---:|---:|
| one full pass (smoke + verify + exhaust) | 347 | **~34–35 m** |
| smoke | 96 | ~7 m |
| verify | 171 | ~23 m |
| exhaust | 80 | ~5 m |

The tiers run **every** Financials module, and the new module's slice is the
**last** 12 / 21 / 10 prompts (slices are appended) — so a defect found in a
verify pass costs ~23 m before the 21 prompts it affects are even reached. An
iteration run of the module's own slice (`prompts/<app>/<module>/…`) is cheap
(~1 m for 12 smoke prompts) and may be used while fixing, **but the scored
evidence is always the full-tier cold run** (Step 29); never score a slice-only
run as the gate. A fix that touches `src/spire` invalidates the last pass —
batch fixes, then re-run the tier once.
- A refusal is a **valid outcome**, not an error — but an **SME-answerable refusal is
  a defect**, not a coverage gap.
- `Temporary failure in name resolution` / `Connection closed` kills individual
  prompts mid-file while the `PROMPT:` count still reads 10 — re-run, do not score.
- **A boundary validation ERROR is a defect, not an environment kill**: e.g.
  `ERROR: execute: 1 validation error for call[...] group_by_currency  Input should
  be a valid boolean` is a parser/wrapper drift (step-level defect). Fix it
  (Step 31) and re-run the whole tier cold into a **new** log (keep the before
  log) before scoring — do not score the remaining prompts over a broken file.
- **After any fix, restart the stack** (`./spire-host.sh --restart dev`) and re-run
  the whole tier cold into a new log file; nothing marks a log as pre-fix.
- The same run may legitimately change a few answers run-to-run (LLM drift); disclose
  it rather than absorb it silently.

**Learnings — non-determinism is a test input, not an excuse (F-101, F-103).**
A prompt has answered correctly on one run and wrongly on the next through the
same code: `which banks are in the United States` returned 31 banks on run 1
and 0 on run 2 (F-101 — the country matcher), `show the bank statement for
account BofA-2869` returned 322 rows on run 1 and 500 on run 2 (F-103 — the
name truncated to `BofA`). Therefore:
- score the LOG you just wrote, never a remembered result;
- after a parser fix, re-run the tier cold into a NEW log and confirm BEFORE
  declaring the fix done (the stack must be restarted first);
- when a defect shows on the second run only, fix it in a deterministic rule
  or post-parse repair (Step 32) — not in model wording.

**Checkpoint —** the run log shows the expected `PROMPT:` count and `0 ERROR`, and the file was run cold (cache off) in the foreground after a stack restart.

**Replay lane (B3) — opt-in, for deterministic code changes only.** Once a
golden file exists for the prompt set, a change to a post-parse repair, the
planner, a validator, the emitter, the renderer or synthesis can be verified
with no provider and no pod:

```bash
.venv/bin/python scripts/score_parser_prompts.py \
  --file prompts/<application>/<module>/<application>_<module>_matrix.txt \
  --replay tests/golden/intents/<module>.json
```

The golden file is recorded from a live matrix run (same command with
`--record <path>` instead of `--replay`). No flag = today's live behaviour. A
missing recording is an ERROR — there is no silent fallback to live. This lane
is regression only: a prompt-block, model or provider change still needs the
live cold run (Step 28) and the live cold run remains the gate at module close.

### Step 29 — Score the cold run (D-6 shape)

Per prompt file:

| # | Prompt (VERBATIM) | Verdict | What happened |
|---|---|---|---|
| 1 | `list the payment terms` | pass | … |

`**Result: N pass / N partial / N fail**`

Roll-up:

| S.No | Entity | before | after |
|---|---|---|---|
| 1 | PaymentTerms | 0/0/10 | 9/1/0 |

`| | **Batch <X>** | **P / p / f** | **P / p / f** |`

Prompt column is **the prompt text verbatim**, never a paraphrase.

**Verdict rules**
- **Pass** — correct rows/count, every requested column rendered (a genuinely absent
  column is a **pass with a disclosed gap**, per the user's rule 5 — record the gap).
  Label such a verdict `pass (disclosed gap)` in the What-happened column and keep
  the roll-up as `N pass / 0 partial / 0 fail`; record how many prompts are gap
  passes (measured: 15 of the 46 Assets prompts).
- **Partial** — right answer, missing a material disclosure/narration/detail.
- **Fail** — wrong data, invented data, a refusal where an answer was possible, or
  silently missing rows/truncation.

There is no SQL to verify (design rule 1). Verify the REST/SOAP answer against a
direct curl of the endpoint (the answer text and the pod data must agree).

**Checkpoint —** the D-6 scorecard (prompts VERBATIM), the `**Result: N pass / N partial / N fail**` line and the `| S.No | Entity | before | after |` roll-up with its `**Batch <X>**` totals line are in the investigation document, and every FAIL names its layer.

**Replaying the golden (B3).** A replayed matrix run must reproduce the
recorded run's case lines and summary exactly — diff them, do not assume. A
recorded golden is regression evidence, not pod truth: the live cold run stays
the gate at module close.

### Step 30 — Update the workbook

There are **two** workbooks and this step means the first for a module row, the
second only for a per-entity row:

| Workbook | What you write |
|---|---|
| `docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` — sheet `Modules` | the **module** row: `Prompts_Path`, `In_SPIRE`, `Prompts`, `Passed`, `Partial`, `Fail`, `Supported` (`NO` → `YES`). This is the row this step is about. |
| `docs/Fusion_Entity_Generatiion/Spire_Entity_Tracking_v.01.xlsx` — sheets `Entity_Track.v1`, `SME_Answerability`, `NonPass_Prompts` | only when the module was built entity-by-entity (older entity-level rows). |

Correction (Window 03 close, 2026-12-18): this step used to name only the
entity workbook, which has no `Prompts_Path` / `Supported` columns — the module
row lives in `tracking/Spire_Application_Tracking_v.01.xlsx`. Found while
walking Step 30 for Assets.

- The `Modules` header is **row 1**; data rows start at row 2 (Assets = row 3).
  `Supported` takes `NO` / `YES` / `N/A` — the `Status` sheet counts it with
  `COUNTIFS(...,"YES")`, so the value must be exactly `YES`, and `In_SPIRE`
  takes `Yes` / `No`.
- The file is **tracked and user-owned**: write the cells with openpyxl via
  `/home/bhagavan/virtenv/spire/bin/python` (`.venv` has no openpyxl), verify the
  cell content afterwards, and say in the handoff which cells you wrote.
- Cells of the entity workbook are **`inlineStr`**, not shared strings — a
  sharedStrings-based updater silently fails there. Read it with
  `evidence/read_workbook.py` (stdlib) or openpyxl. It may be byte-different
  from HEAD but cell-identical after an Excel/LibreOffice save — diff cell
  content before assuming user edits.

---

## H — Investigate and fix

Fixing is hypothesis-driven: read the cold-run output, decide the **layer**, probe
that layer, fix in **one commit**, re-run cold.

**Checkpoint —** the workbook's `Modules` row is written and read back (`Prompts_Path`, `In_SPIRE`, `Prompts`, `Passed`, `Partial`, `Fail`, `Supported` = exactly `YES`), and the cells you wrote are named in the handoff.

### The nine questions every fix must answer (read this BEFORE writing the fix)

A fix that answers these is done once. A fix that does not is how a family of
bugs comes back under a different prompt. Write the answers down — in the FIX_PLAN
entry, the commit message, or the investigation doc — and stop before coding if
any answer is "I don't know yet".

| # | Question | What a good answer looks like |
|---:|---|---|
| 1 | **What is the root cause?** | The defective line and WHY it is wrong (a wrong key, a filter never forwarded, a ceiling read as a total, a word read two ways). "It returned the wrong rows" is not a cause. **How to find it:** **Step 31** (symptom → layer table) and **Step 32** (the three evidence sources: cold run, REST probe, SQL probe); the recurring causes are **Appendix I** |
| 2 | **Which pipeline level fixes it?** | The EARLIEST stage that can detect the error — see *fix at the seam* below. Not where the symptom printed. **How to tell:** the *Layer at fault* column of **Step 31** names the layer for this symptom; the table below names where the fix belongs |
| 3 | **What is the planned fix?** | The change, in one sentence per file, and what it makes impossible |
| 4 | **Localized or generalized?** | Which it is, and why that is right. If localized: name the excluded set (count + names) as a pending item |
| 5 | **What proof is given?** | A **control run** (revert the fix → the guard FAILS → restore → PASSES), **SQL truth** (`./runsql.sh` or the pod's own count), and the prompt re-run cold into a new log. "It passes now" is not proof |
| 6 | **Can it be made more general?** | The one step from this prompt to the family: the shared helper, the class guard, the vocabulary. Say what would cover the next instance |
| 7 | **How is it tested — and what similar prompts were added?** | The guard test that fails without the fix, plus 2–3 prompts of the same shape (a different status, a different period, a filtered + grouped variant) so the fix is measured on more than the one sentence that found it |
| 8 | **Was a similar bug fixed before?** | Search `FINANCIALS_BUG_LEDGER.md` Part 5 (families) and `FIX_PLAN.md` for the same family. If yes: name the earlier F-NNN, and say whether the two fixes are one rule now — a rule written twice cannot be proved fixed (a duplicate was deleted and ONE definition kept: `tools/account_match.py`, F-157 → F-197) |
| 9 | **Where is the learning recorded?** | The FIX_PLAN F-NNN entry (root cause → fix → proof) AND a line in **Appendix F** AND a family row in **Appendix I** if it is a new family. The ledger says what was wrong; the appendix says how to not repeat it |

**Fix at the seam — the rule the Window 19 sweep proved.** A defect has a layer
where it is *created* and a layer where it *shows*. Fix where it is created:

| Where it is created | Fix it there | Not there |
|---|---|---|
| a phrase read two ways | the **parse** step, once, deterministically (F-202) | the tool, guessing from the rows |
| a value the pod reports vs the rows it pages | the **shared shelf layer**, detected from the walk (F-165) | each tool with its own cap note |
| the K of a lookup (combination, ledger, period spelling) | the **key-builder** (F-206) | raising the probe bound again |
| a missing link between two entities | the **KG** edge, the same way as every other edge (F-207) | the tool, joining by hand |
| a filter the parser emits and the tool drops | the **tool's filter list**, plus a class guard (F-208) | the prompt |
| a rule the code already knows | **one definition**, imported by both callers (F-157/F-197) | a second copy in the second module |

**A number is either counted from the rows we have, or taken from the pod and
said to be partial.** Never a page reported as the collection total (F-086 →
F-091 → F-121 → F-133 → F-163 → F-165; family D).

**When a lookup answers "not found", check how the KEY was built before raising
a limit or adding a retry** (F-206): each segment, its order, the ledger, the
period spelling. A wrong key answers 0 no matter how many times you try.

**A refusal is a defect when an SME could answer it** — and a wrong answer with a
disclosure is worse than a refusal, because it reads as a fact.

### Step 31 — Diagnose the failing layer

**Answering Q1 (root cause) and Q2 (which layer) of the nine questions starts here:**
read the symptom from the cold run, find its row below — that row names the
layer at fault and the first place to look. Then confirm it with the three
evidence sources in Step 32; the recurring causes are Appendix I.

| What you see | Layer at fault | First place to look |
|---|---|---|
| `Router: modules=['payables']` misses/extra | classify | classifier menu synonyms; `router.py` instruction |
| `refusal: unparseable`; `Intent:` has `target_entity:` empty | parse | parser block missing the rule; KG menu |
| `refusal: unparseable` naming a schema validation error (filter not declared for entity / entity not in module) | schema-constrained parse (B2) | the generated schema is narrower than the parser vocabulary — fix the B1 spec and re-run `gen_entity_plumbing.py`; do not patch the draft in code |
| `refusal: unsupported_filter — Filter target 'X' is not reachable from 'Y'` | KG edge/filter declaration | `kg_entity_filter` / `kg_edge`; a filter on an unreachable entity |
| `refusal: unsupported_operation` | aggregation registration | `AGGREGATION_SCHEMAS` + `_LOCAL_AGGREGATION_BUILDERS` + KG filter |
| `refusal: missing_identifier` | the entity guard | `planner.py` unscoped-root filter list |
| `Plan:` names the right tool but a wrong/absent arg | planner/KG mapping | `kg_entity_filter.tool_arg_name`; `_TOOL_PRIMARY_ARG` |
| `unexpected_keyword_argument` / `Input should be a valid …` | MCP wrapper | `server.py` signature (arg missing or wrong type — bool trap, Step 16) |
| `Outputs:` right, `Answer:` wrong/missing | synthesize/render | `_SYSTEM_PROMPT_BY_ENTITY`, `SYNTHESIS_SCHEMAS`, `_VALIDATORS`, `_format_synthesized` branch, `_ENTITY_LABEL`/`_HCM_LAYOUT` noun |
| answer says "column X isn't available" over a table showing X | `kg_entity_field` declaration or `_FIELDS_SATISFIED_BY_INCLUDE` | declare the enriched column |
| wrong count / dropped rows | paging | missing `orderBy` (F-092); `total_available` = filtered count |
| `refusal: unknown_entity` for a collection the route map already names | KG entity missing | route map vs `kg_entity` (F-102); build entity + wrapper + synthesis + parser + re-run the classifier (Step 25) |
| `refusal: unsupported_filter missing_records` | tool lacks a standard arg | add the arg + the KG tool/filter rows (F-099) |
| `Input should be a valid dictionary [created_date]` (or another parser shape) | wrapper/tool type | union type at the boundary (F-100, F-098) |
| a country filter returns 0 although rows exist | tool predicate (ISO code vs display name) | reuse `_country_matches` (F-101) |
| answer rows/count are right but the `Intent:` filter is wrong | parse + no post-parse repair | deterministic repair in `parser.py` (F-106 `_apply_transfer_number`) — "right by luck" is a defect |
| a count is a substring match over several names | tool note missing | disclose the match split (F-104); for an OR predicate print per-flag counts (F-105) |
| note says "do not satisfy the condition" without naming it | shared shelf note | `_local_filter_labels()` names the local filters (F-107) |
| `Solution: What I do have: those records, those records, …` | capability label table | add the label; the list dedupes and drops placeholders (F-108) |
| a date filter binds the wrong column (`created_date` on TransactionDate) | parser rule / arg naming | emit the row's own `date_from`/`date_to` (F-109) |
| `Input should be a valid list [input_value='6']` on a list-typed arg | wrapper/tool type | union `list \| str \| int \| bool \| None` + coerce in the tool (F-098) |
| answer says a record "does not exist" while a child route shows it | the by-id/keyed route | answer a keyed 404 from the child route before calling anything absent; miss wording says "on this connection" (F-096) |
| count headline prints a person word over a row count | count path | the count noun is the row grain — a person noun becomes the entity's noun + the distinct-count note (F-097) |

**Checkpoint —** the failing prompt's layer is named from the table above, with the evidence line quoted (`Router:` / `Intent:` / `Plan:` / `Outputs:` / `Answer:`).

### Step 32 — Probe the layer and fix in one commit

The three evidence sources during a fix (same as Step 6–12, aimed at one defect):

1. **The cold run** — `Intent:` / `Plan:` / `Outputs:` / `Answer:`
   (enable with `--show-all`, or per-flag `--show-parser`, `--show-planner`,
   `--show-raw-output`).
2. **REST/SOAP probe** (curl, not through Spire) — `/describe`, `q=`, `orderBy` asc/desc
   pair, `fields=`, `expand=`, counts.
3. **An investigation SQL probe** (`./runsql.sh`, never a runtime path) — to ask
   whether the pod holds the column at all; never emitted as an answer.

Then **fix in one commit** — a filter is declared (KG), named (parser block) and
accepted+forwarded (wrapper) together — and re-run the same file cold.

**Learnings from the Window 04 follow-up (F-100, F-106, F-107, F-108, F-109).**
- **A model-behaviour miss gets a deterministic repair, not a re-worded rule.**
  `transfer 19021` parsed as `transfer_number` on one run and as
  `from_account` on another even with the rule present (F-106). The repair
  (`parser.py::_apply_transfer_number`) is a pure function that rewrites only
  the unambiguous shape — write a small unit test for each shape (four
  cases were used: `transfer 19021` with a wrong filter, `transfers from
  <account>` unchanged, already-correct intent, empty filters) and run it
  before the cold run.
- **A note that says "the condition" names a defect.** Fix the note to name
  the predicates (F-107) and fix it in the shared helper, not in one tool.
- **A placeholder printed N times is a missing table entry** (F-108): label
  the entities or drop them from the list; never print `those records`.
- **After the fix: restart the stack, re-run the whole tier cold into a NEW
  log, confirm `N PROMPT / 0 ERROR`, and score that log.** The follow-up
  rerun was 45 / 20 / 24 prompts with 0 ERROR; the previous logs were kept
  as the before-fix record.

**Checkpoint —** the fix is in ONE commit (KG filter + parser rule + wrapper arg together), its guard test passes, the stack was restarted, and the whole tier was re-run cold into a NEW log with `N PROMPT / 0 ERROR` before it is scored.

### Step 33 — Record findings (FIX_PLAN entry or disclosed gap)

- A **code defect** found en route → `docs/fusion_applications/fixes/FIX_PLAN.md` (F-NNN) unless fixed
  in-window; an in-window fix is recorded in the investigation doc's fixes section.
- A **pod gap** (no resource / no column / data-security invisibility) → recorded as
  a disclosed gap in the investigation doc, not as a defect.
- **Stale facts** (a count, a person, a fixture id) → correct where they live and say
  you did.
- **A defect that changed a step is written INTO that step** as well as the
  FIX_PLAN entry — same F-NNN cited at the step, plus one line in
  **Appendix F** (the defect-learning index). The ledger says what was wrong;
  the step says how not to repeat it.
- **A narrowed decision records what it excludes.** When a fix is deliberately
  scoped to what is in hand (e.g. labels for this application only), write the
  excluded set as a named pending item — count + list — in the same record.
  The F-108 label decision took Assets + Cash Management (18) and left **116
  root entities** listed as pending in the FIX_PLAN entry.
- **An answer that is right by luck is a defect, not a pass.** When the rows
  are right but the `Intent:` filter or the note is wrong (F-106, F-109), record
  it with the falsifier on the `Intent:`/note line and fix it in-window.

---

## I — Close

**Checkpoint —** the F-NNN entry (or the disclosed gap) is in `FIX_PLAN.md` / the investigation, the one-line learning is in Appendix F, and any narrowed decision carries its excluded set (count + names) as a pending item.

### Step 34 — Assemble evidence and write the investigation document

Evidence file naming:

| Artefact | Path |
|---|---|
| Module dossier | `docs/fusion_applications/dossiers/financials/<module>_DOSSIER.md` |
| Probe output | `evidence/wNN_probe*.txt` |
| Probe verdict | `evidence/wNN_probe_VERDICT.md` |
| Metrics JSON | `evidence/wNN_metrics.json` |
| Cold run log | `evidence/wNN_eNN_<Entity>.log` (or `evidence/wNN_<module>.log`) |
| Investigations | `docs/fusion_applications/investigations/WINDOW<N>_..._INVESTIGATION.md` |
| Module statistics | `docs/fusion_applications/investigations/WINDOW<N>_MODULE_STATISTICS.md` (wall clock, tokens, defects, surface — Windows 07 and 08 both produced one; not yet a `check_step_outputs` row) |
| Handoff | `docs/fusion_applications/handoffs/<NN>_<Name>.md` (D-5 format) |

Investigation document sections (house shape):

`S1` the probe/dossier (before any tool); `S2` What was built; `S3` Fixes this
window; `S4` Cold-run results (the D-6 scorecard); `S5` Not checked / recorded
gaps; `S6` close follow-up.

**Checkpoint —** `evidence/wNN_probe*.txt`, `wNN_probe_VERDICT.md`, `wNN_metrics.json`, the cold-run log(s), the dossier and the investigation document (S1–S6) all exist before the PR is raised.

### Step 35 — Update the handoff and close (commit, PR, merge) — per window

Close is **per window**: the module may continue in the next window until its
scope is done (Step 3).

- Branch off the integration line; commit per coherent unit; **verify each file
  after editing** (grep/diff) and show it.
- **Never `git add -A`** — it swept the user-owned workbook into a commit once.
- If new tracked files are added, register them in `context_bundles.yaml`.
- PR → merge into the integration line. The window that raises the PR **merges** it.
- A handoff says what was **finished**, not what is pending in GitHub.
- Report the pending `docs/fusion_applications/fixes/FIX_PLAN.md` queue after every fix/closure.

**Checkpoint —** `git log --oneline` shows the window's commits, `git status --short` is clean, the handoff is written, the pending `FIX_PLAN.md` queue is reported, and the window that raised the PR merged it.

### Step 36 — Walk the definition-of-done checklist (module, then application)

Walk **Appendix E** item by item — the module checklist for the module you just
built, then the application checklist when the last module of the last group
closes. A module is not "supported" until every module box is ticked; the
application is not "supported" until every application box is ticked.

Before closing, re-read **Appendix F** (defect learnings) and confirm every
guard-rail listed there was applied in this window — or state why it did not
apply.

---

**Checkpoint —** Appendix E walked item by item — a tick or a stated reason per box — and every Appendix F guard-rail listed as applied or explicitly not applicable to this window.

**Cross-module hook — run Step 42 here.** The handoff and the investigation
carry this window's cross-module matrix rows, the pair verdicts and the
disclosed gaps — the module is not "supported" while its joins are untested.

---

## J — Cross-module integration (Steps 37–42)

**Why this section exists.** Windows 01–11 built modules one at a time and
validated each in isolation; the cross-module question set was first run at the
end of the application, and closing its defects took **six windows (12–17)**:
a planner refusal that crashed in `execute` (F-190), a two-clause question
answered from one clause (F-191), no cross-module join at all (F-192–F-194), a
fan-out that re-read the same pod slice per key (F-195), missing sibling filters
(F-196), a separator-blind account matcher (F-197), two undeclared KG edges
(F-198, F-199) and a missing aggregation (F-200). Every one of those was
**cheaper to prevent at module-build time than to find at the end**. The rule
these six steps encode:

> A join is a **first-class output of the module window that created it** —
> measured in discovery, declared in the KG, swept against every module already
> built, guarded before the cold run, and written into the prompt set then.

**None of these steps is "do it at the end".** Steps 37–42 run inside Steps 9,
19, 26, 27 and 34–36 respectively — at the point named in each title.

### Step 37 — Capture the module's join surface (runs inside Step 9)

**Produces:** a **Join surface** section in the module dossier
(`docs/fusion_applications/dossiers/<application>/<module>_DOSSIER.md`) and its
probe evidence (`evidence/wNN_joins_<Entity>.txt`).

For every entity of the module, list each column that a *record of another
module* could be matched on, with three facts per column:

| Field | Meaning |
|---|---|
| `Join column` | the entity field — `SupplierNumber`, `InvoiceNumber`, `LedgerId`, `CashAccountCombination`, `BusinessUnitName`, `InvoiceId`, `PaymentProcessRequestName`, `PersonId`, … |
| `Queryable on the pod` | **measured**: which collection filter arg or keyed path accepts the value (`q=SupplierNumber='1252'`, `/invoices/{InvoiceId}`, `code_combination=…`, an LOV key) and what it returns. `no` is a **recorded gap** carrying the command that proved it |
| `Key shape` | the normalisation the two sides need — dotted vs dashed account combinations, zero padding, case, a **name** vs an **id** (F-125, F-197) |

**Rules (each is an F-entry that cost a window).**

- **A join key is measured, never inferred from Oracle's docs.** F-197 —
  `DistributionCombination` is stored dot-separated; a dashed filter silently
  answered 0 rows. Probe **both** spellings.
- **A link on the pod is not the same as a key on the row.** F-199 — the bank
  account links to its payments through `DisbursementBankAccountName` on the
  payment row, not on the bank-account row. Record **which side** of the pair
  carries the key and whether the pod can query on it.
- **A key the pod cannot query is a measured gap, not a reason to skip the
  step.** Write the class (`no-link`, `no-key`, `dictionary-only`) and the
  command that measured it; Step 39's matrix cites it.
- **Record one anchor record per entity** — a real id/name **probed to exist**
  (one row returned, command in the evidence file) — and use that anchor in
  every cross-module prompt (Step 41). A fixture that merely looks like a real
  id is a defect: prompt #55's `59300` matched **0 of 139** cash bank accounts
  because it was a Receivables customer account (Window 17).
- **The sibling filter is part of the surface.** For every status-like filter the
  module declares, record its twin (`paid_only` beside `unpaid`, F-196) — a
  question is as likely to name the sibling as the declared filter.

**Checkpoint —** the dossier's Join surface section exists; every row carries a measured queryable/not verdict with its command; each entity has one probed anchor; every gap carries its class; nothing is assumed.

### Step 38 — Declare the join graph in the KG as the module is built (runs inside Step 19)

Every join key captured in Step 37 leaves this section in **exactly one** of
three states — there is no fourth ("noted that a link exists"):

| State | Mechanism | When |
|---|---|---|
| **Edge** | `kg_edge` + `kg_edge_tool` binding (an include chain, 1 or 2 hops) | the child is reached through a keyed/filtered leg on the parent's key |
| **Compose recipe** | `kg_module_compose` + `kg_module_compose_leg` (+ wrapper, entity, fields, filters) | the join is a fan-out (list → N keyed calls) across two or more modules |
| **Measured gap** | a row in the cross-module matrix (Step 39) with its class and evidence | the pod has no queryable key, or the link is not on the resource |

**Rules.**

- **An edge names the tool ARGUMENT, not the column.** `iter_fields_json` on the
  edge carries the argument the shared tool is called with — F-198's three edges
  name `payment_process_request` and `invoice_number`, because the payment tools'
  primary args (payee, invoice) are not the key that chain iterates.
- **An edge that references a generated entity's row is seeded after the
  generated file** — `scripts/sql/post_generated/<window>_<name>.sql`.
  `kg_edge` has an FK to `kg_entity`; an edge appended to `kg_schema.sql` for an
  entity the *generated* seed loads fails `FK_KG_EDGE_FROM` (Window 17:
  `window17_bank_account_edges.sql`). Hand-seeded entity rows may stay in
  `kg_schema.sql`, appended at the **end** — the seed's order is the load order.
- **The include gate must be no stricter than the planner.** The planner's Block
  3 accepts a 2-hop path (`find_edge_path`) — the same allowance Block 2 already
  had for filter targets; `validate_intent` / `KGMenu.has_edge_path` must accept
  the same shape, or a plannable include is refused before it is planned (F-198).
  Guard **both** halves of every new edge: the planner plans it **and** the gate
  accepts it.
- **Two fan-out legs from ONE list merge on the source row's index**
  (`fanout_rows`), one leg per fan-out branch; a `count_as` leg reports the
  tool's own `total_available`, never `len(items)` (the fan-out runs the default
  limit — 25 payments read as a supplier's 178, F-194).
- **A key-shape transform belongs in the recipe's `arg_map`**
  (`Field|dash|upper|lower|strip`), never in a per-pair Python function (F-194).
- **Measure the fan-out cost.** A fan-out leg re-reads the same slice once per
  unresolved key; record the seconds in Step 39 (F-195: 189.9 s → 30.7 s with
  the pod-data cache on).

**Checkpoint —** every Step 37 key is an edge, a recipe or a matrix gap; each edge has its planner+gate guard test; no new edge lives in a seed block that loads before the `kg_entity` row it references; every new compose recipe is in `kg_module_compose` with its legs, wrapper and entity.

### Step 39 — Run the cross-module join sweep against every already-added module (runs inside Step 26)

**Produces:** `docs/fusion_applications/dossiers/<application>/<application>_CROSS_MODULE_MATRIX.md`
— the application-level matrix, **appended** by each module window (never
written from scratch at the end; the Window 12 baseline `P1–P7 / M1–M5` table is
the shape).

For the new module **× every module already in the application**, take the
candidate join from Step 37, probe it once end-to-end, and record the row:

| Column | Meaning |
|---|---|
| `Pair` | `P<n>` (2 modules) or `M<n>` (3 modules) |
| `Modules` | both / all modules named |
| `Join key` | the measured key and its direction |
| `Mechanism` | `edge` / `compose:<Target>` / `disclosure only` / `gap` |
| `Verdict` | `compose-pass`, `edge-pass`, `answered+disclosed`, `gap-no-link`, `gap-no-key`, `gap-dictionary-only`, `gap-unparseable` |
| `Seconds` | the measured wall time of the probe (a fan-out that re-reads a slice is a finding, F-195) |
| `Evidence` | the probe file |

**Acceptance rule (unchanged since Window 12):** a prompt counts as a
**cross-module pass** only when the trace shows tools from **≥ 2 modules**. An
answer that covers one module and discloses the other is `answered+disclosed`,
not a pass.

**Rules.**

- A `gap-*` verdict **requires the command that measured it**. "I could not find
  a link" is not a verdict — two edges went undeclared for exactly that reason
  (F-199).
- The sweep is **per module window**, not per application: when the last module
  of a group lands, every pair in the group already has a row.
- Do **not** widen the new module's caution over a concept a neighbour owns; an
  honest refusal with a disclosed note is a pass (Window 08).
- A pair answered in 190 s is a matrix row **and** a follow-up, not a pass nobody
  noticed.

**Checkpoint —** the matrix carries a row per (new module × already-added module) with a verdict, an evidence file and the measured seconds; every `gap-*` row cites a command.

### Step 40 — Verify the cross-module guard set (runs inside Step 26)

The generic guards every module build must satisfy when it introduces a link, an
aggregation, a new row identity or a new module-level answer. Each is a test in
the module's guard file (or the generic file named) — the cold run is far too
late (F-190, F-198, F-200).

| # | Guard | Defect it prevents |
|---|---|---|
| G1 | Every canonical identity column the renderer uses for a new row type is in the harvest (`response_validation._collect_valid_ids`) — a correct answer must not be rejected as hallucinated (`hcm_ids=[22]`) | F-198 (Window 17) |
| G2 | Every new `shape=` / aggregation is registered in **both** `AGGREGATION_SCHEMAS` (`synthesizer.py`) and `_LOCAL_AGGREGATION_BUILDERS` (`aggregation.py`), plus the row/response models, the validator and the ranking config | F-114, F-200 |
| G3 | Every new `op=` in `registries.py` has its tool, its `kg_entity_tool` row, and **all three** parser instruction places — the module `.sysprompt` block, the assembled `_SYSTEM_PROMPT_PREAMBLE` literal in `context_assembly.py`, and the `DraftAggregate` description in `draft.py` | F-200 |
| G4 | A planner `RefusalError` terminates at `plan` — no `error`, `execute` never entered | F-190 |
| G5 | A routed module that no executed tool covered renders the not-answered disclosure | F-191 |
| G6 | A two-area question selects **every** named module, in mention order | F-193 |
| G7 | A requested `fields=` projection never blanks out an included child's bucket — a child bucket carrying none of the requested columns keeps its own columns | Window 17 |
| G8 | The include gate accepts every path the planner can plan, and nothing it cannot (parity, both directions) | F-198 |
| G9 | Wrapper args are typed for every parser shape (`dict \| str \| bool \| None`, `str \| bool \| None`, `list \| str \| int \| bool \| None`) and coerced inside the tool | F-098, F-100, F-110 |
| G10 | An unfiltered shelf call returns its true total | F-112, F-121 |
| G11 | `missing_records` is exposed on the tool, declared in the KG, and in the guard list | F-099, F-123, F-124 |
| G12 | A new filter type name **copies** an existing module's name (`created_date`, not `created_from`/`created_to`), and its D-12 alias exists at the **parser**, entity-scoped | F-115, F-116, F-119, F-119b, F-120 |

**Checkpoint —** every G-row this module's build can trigger has a test; a G-row it cannot trigger is named as not applicable in the investigation.

### Step 41 — Write the module's cross-module prompt block (runs inside Step 27)

The cross-module prompts for a module are written **in that module's window**,
as a block of the application's cross-module file(s) beside the module's own
tier prompts:

```
# Module: <module>
# Pair: <ModuleA> + <ModuleB>
# Report: <report name>
# Source: <url or xls sheet>
# Tier: <smoke|verify|exhaust|cross-module>
# Ground truth: <the Step 39 verdict, or the measured value>
<the prompt, one line>
```

**Rules.**

- **1–2 prompts per pair per direction** for each already-added module; the
  prompt names both areas plainly so the router sees both (F-193).
- **The fixture is the Step 37 anchor** (probed to exist). A fixture that does
  not exist on the pod scores as a false refusal and burns a window (prompt
  #55's `59300`).
- **The ground truth is the measured Step 39 verdict** — an answerable prompt
  whose matrix row is `gap-*` is a fixture bug: fix the fixture, or move the
  prompt to the refusal file.
- **Honest refusals live in their own file** — `…_cross_module_refusals.txt` —
  each carrying a verbatim `# Refusal:` line and its category (`no-link`,
  `no-column`, `dictionary-only`, `missing-identifier`, `unparseable`). The
  answering set and the refusal set are **separate files**, so a measured gap
  never scores as a failed prompt and a newly answerable refusal never hides in
  a large file (Window 17 split: 60 → 32 answering + 28 refusals).
- **The split is the point:** an **SME-answerable refusal is a defect** (house
  rule); a measured pod gap is a disclosed coverage limit.

**Checkpoint —** the cross-module block(s) exist with `# Pair:` lines, every fixture probed to exist, every ground truth matched to a matrix row, and the refusal file carries its verbatim `# Refusal:` lines and categories.

### Step 42 — Close with the cross-module matrix and the disclosed-gap list (runs inside Steps 34–36)

- The investigation document's `S4` carries this window's matrix rows, the pair
  verdicts, and the cross-module slice result (before/after).
- The `S5` not-checked section lists the open pair gaps, each with its class and
  the command that measured it — so the next window does not re-measure them.
- The handoff names the pairs moved (refused → answered, or answered → compose)
  and the pending `FIX_PLAN` queue entries the sweep produced.
- A pair the module cannot join is **not** a defect: it is a disclosed gap until
  a recipe or a key exists.

**Checkpoint —** the matrix file, the investigation `S4`/`S5` and the handoff carry the same pair set and the same verdicts.

---

## Appendix A — Pod quirk catalogue

| Quirk | Detail | Where it bites |
|---|---|---|
| `LIKE` case | FSCM **case-sensitive** (`%Dell%` 1255 / `%dell%` 0); HCM **case-insensitive** | server clauses |
| Composite `q=` | does NOT AND-combine on some FSCM collections | tool: send ONE clause, filter the rest in Python |
| `orderBy` casing | PascalCase on most FSCM; **camelCase** on `/payablesPaymentTerms`; **lowercase** on HCM `/timeRecords` | ordering, pagination |
| `fields=` | one invalid name 400s the whole request; strips expanded child attrs | projections |
| `totalResults` | `-1` on some HCM (candidates); limit-dependent on `/personNames`; unstable with offset paging without `orderBy` | counts |
| Page size | pod caps at 500 regardless of `limit` | paged walks |
| Keyed collections | bare GET 400; enumerate with minimal `q=` | `/items`, `/inventoryCompletedTransactions` |
| Data security | REST 0 rows while SQL holds N | "0" is not absence |
| Status not an enum | `q=Status='Active'` 0 vs 180 Active; some rows have no status column | status filters |
| Date order | `PostedDate:desc` is nulls-first; order on `CreationDate` | "newest" |
| Child key | opaque self-link tail, not the numeric id | child fetches |
| `/receivablesAdjustments` | one row per request (400 on multi-row) | paging |
| `onlyData=true` | strips `links`, which is sometimes the only identity | keyed walks |
| Boolean columns | `str(x or "")` turns `False` into `""` | inactive/active predicates |
| SQL runner | BI Publisher may reject everything incl. `SELECT 1 FROM DUAL` | probes via `runsql.sh` unavailable; record the gap — there is no SQL feature to withhold |

---

## Appendix B — Worked example: `Item` (Window 42, dev37)

**1. Probe.** `/items/describe` → 200, **489 attributes**. Bare GET → 400
(EGP-2776154: needs three chars in ItemNumber/ItemDescription/Keyword, or an id
clause). `q=ItemId>0` → **9,888 rows**, 20 pages of 500, 146 s. Composite `q=`
works: `ItemId>0;OrganizationCode='000'` → 3,730; `ItemId>0;ItemStatusValue='Active'`
→ 8,903; `ItemId>0;ApprovalStatusValue='Approved'` → 8,876; `ItemId>0;
LifecyclePhaseValue='Production'` → 6,062; `ItemId>0;ItemDescription LIKE 'Sentinel%'`
→ 260. Leading wildcard rejected (EGP-2775668).

Values: ApprovalStatusValue Approved 8,876 / Draft 995 / … ; ItemStatusValue Active
8,903 / blank 945 / Development 33 / Inactive 7 ; LifecyclePhaseValue Production
6,062 / Active 1,558 / … ; UserItemTypeValue Finished Good 5,739 / Purchased Item
2,231 ; CreationDate 2013-10-29..2026-11-28 ; PrimaryUOMCode zzu 8,176 / blank 973.

**2. SQL side.** No SQL carriers are emitted — SPIRE has no SQL feature (design
rule 1). The physical columns of the Window-42 shelves were not verified through
the SQL runner on this pod either, so the REST view is the source and the subset
is disclosed. The answer reports the REST view (9,888 rows across organizations
000 3,731, 002 821, 001 582, 003 566 …).

**3. Tool.** `search_items` in `inventory_w42_shelves.py` — a `Shelf` with
`path="/fscm/.../items"`, `id_field="ItemId"`, `name_field="ItemNumber"`,
`status_field="ItemStatusValue"`, `scope_field="OrganizationCode"`,
`date_field="CreationDate"`, `default_clause="ItemId>0"`.

**4. KG generator** (`gen_w42_kg.py`): an `ENTITIES` tuple + `FIELDS` + `FILTERS`
(including `by_id`, `by_item_number`, `by_name`, `by_item_class`, `by_organization`,
`by_item_status`, `created_date`, `missing_records`, `status`, `active_only`,
`inactive_only`, `active`, `inactive`, `scope`, plus the auto-appended
`group_by`) + `GROUPS` + `SYNONYMS` (`item`, `items`, `inventory item`, …).

**5. Parser block.** `nl_parser/context/inventory/b_inventory.sysprompt` leads with
the rule to emit the draft and the standard-arguments paragraph.

**6. Run.** `SPIRE_INTENT_CACHE_DURATION=-1 … --prompt-file
prompts/archive/sme/entity_123_Item_10.txt` → `10 PROMPT / 0 ERROR`, scored in D-6 shape.

---

## Appendix C — Quick reference card

**One entity, existing module:**

1. Probe (`/describe`, counts, `q=`, `orderBy` asc/desc, `expand=`, LIMIT lines) → `evidence/wNN_*`; if new to the docs, build the dossier from the Oracle books.
2. Investigation probe (`runsql.sh`, never at runtime: objects → columns → joins/population) to confirm what the pod holds; record the route map (REST/SOAP endpoint per table/column, or the measured gap).
3. Read the 10 prompts (or note them for Step 27); list the required intent shapes.
4. Write the tool + **every** arg on the `server.py` wrapper.
5. `gen_wNN_kg.py` (assert 5 checks) → append to `kg_schema.sql` → `./scripts/rebuild_kg.sh`.
6. Register: `SYNTHESIS_SCHEMAS`, `_SYSTEM_PROMPT_BY_ENTITY`, `_ENTITY_LABEL`, `_VALIDATORS`+id set, `_format_synthesized` branch, (`_HCM_LAYOUT`/`_HCM_TITLES` if HCM), aggregation trio if grouped.
7. No SQL-overlay step (emitter deferred) — record the verified physical carrier
   in the dossier instead.
8. Parser block + `order.manifest` + `_EXPECTED_BLOCK_COUNT`.
9. `build_classifier_context.py`; rebuild; validators; guard tests; restart dev.
10. Cold run the prompt file; score D-6; verify the REST/SOAP answer against a direct curl; update the workbook.
11. Write the investigation doc + handoff; commit on the branch; PR; merge.
12. Cross-module (Section J, in the same window): record the entity's join
    surface (Step 37), declare the edge/recipe or the gap (Step 38), append its
    matrix row (Step 39), check the guard set (Step 40) and write its
    cross-module prompt block (Step 41).

**One new module adds first:** the six hardcoded module places (Step 5), the
module dossier from Oracle docs (Step 6), then the entity loop above — plus
Steps 37–42 in the same window.

**One new application adds first:** the module inventory from the workbook and
its approved groups (Step 3) — the first application opens with one module as a
single group — then one new-module pass per module, group by group, until the
application definition of done is met.

**Commands you will type:**

```bash
./runsql.sh "SELECT 1 FROM DUAL"        # investigation helper only
.venv/bin/python scripts/sql/gen_wNN_kg.py
./scripts/rebuild_kg.sh
.venv/bin/python scripts/gate_demand_coverage.py --application <App> --module <Mod>
.venv/bin/python scripts/build_classifier_context.py
.venv/bin/python scripts/validate_kg_schema.py
.venv/bin/python -m pytest tests/test_kg_metadata.py \
       tests/test_nl_parser.py tests/test_router.py \
       tests/test_prompts.py tests/test_parser_context_assembly.py -q
PATH="$PWD/.venv/bin:$PATH" ./spire-host.sh --restart dev
SPIRE_INTENT_CACHE_DURATION=-1 .venv/bin/python scripts/promptkit.py \
  --run --prompt-file prompts/archive/sme/entity_NN_<Entity>_10.txt
```

---

## Appendix D — What this procedure deliberately defers

| Item | Status | Where it belongs |
|---|---|---|
| **SQL emitter (`prompt → equivalent SQL query`)** | **Deferred secondary feature** — kept in the tree, marked deprecated; not on the prompt → data path: the emitted statement is an output artifact for another application, never sent to Fusion, never executed by SPIRE. The investigation records the physical carriers now (design rule 2a) | a later phase |
| **SOAP web services** | **Allowed interface** — mined for Assets 2026-12-18 (`scripts/scrape_oeswf_soap.py` → `../dossiers/financials/soap_operations.json`): 1 service `AddAssetService` with 1 write operation `addAsset`; no read operation. Still to mine for every other module | Step 6 discovery, per module |
| **Prompt sets for new modules** | Derived from the application's Oracle report inventory (application-level smoke/verify/exhaust) | Step 27 |
| **Live pod facts** | Can be supplied by the user; otherwise probed | Steps 7–9 |
| **Application-wide "Financials supported" claim** | Only sayable module-by-module, each with a score | Definition of done |

---

## Appendix E — Definition-of-done checklist (application + module)

**Application (the deliverable):**

- [ ] Application's module inventory declared from Oracle's books and recorded
      in `Modules` (Step 3); shared-source rows (`Shares_With` ≠ `Own`)
      marked `N/A`
- [ ] Modules grouped; grouping rule recorded; grouping approved by the user
- [ ] Every module in every group cleared the module checklist below
- [ ] `Status` sheet: 0 `NO` for the application; `Pillar_Summary` roll-up updated
- [ ] Application prompt set (`prompts/<application>/`) written, cold-run and
      scored
- [ ] Cross-module answering set and measured-gap refusal set exist; the
      application cross-module matrix has a row per module pair with verdict,
      seconds and evidence (Steps 39, 41)

**Module (the unit of execution):**

- [ ] Module name in all six places (Step 5) or existing module confirmed
- [ ] Dossier written with provenance (`26D`, doc IDs, URLs, fetch date)
- [ ] Probe verdict written for every candidate resource actually used
- [ ] Every query target in `kg_entity` **and** `kg_entity_tool` (`none` row)
- [ ] Every filter in `kg_entity_filter`; aliases declared
- [ ] Every tool arg exposed on the `server.py` wrapper
- [ ] Synthesis: schema/generic route, system prompt, count noun, validator,
      renderer branch (+ aggregation trio if grouped)
- [ ] No SQL-overlay entry needed (emitter deferred); verified physical carriers
      recorded in the dossier
- [ ] Tables / views / report extracts stored in machine-readable form
      (deduplicated, `Named_By`, raw counts kept); the module dictionary seeded
      (`kg_module_object` / `kg_module_column` / `kg_module_fk` /
      `kg_module_index` via `scripts/sql/gen_module_dict_kg.py` →
      `scripts/sql/modules/<app>/<module>.sql`; the FK + Index sections scraped
      by `scripts/scrape_oedmf_constraints.py`);
      the route map recorded (every table/column → endpoint or measured gap)
- [ ] Parser block + `order.manifest` + block count bumped
- [ ] Classifier menu regenerated; routing works
- [ ] Demand-coverage gate run and recorded in the dossier
      (`scripts/gate_demand_coverage.py --application <App> --module <Mod>`,
      exit 0: every object has a route verdict and every report family a
      COVERED route or a recorded GAP reason)
- [ ] `rebuild_kg.sh`, `validate_kg_schema.py` pass
- [ ] Guard tests pass (not the full suite)
- [ ] Dev stack restarted
- [ ] Prompt file(s) written, cold-run, `N PROMPT / 0 ERROR`, scored D-6,
      non-passes fixed or disclosed
- [ ] Join surface written into the dossier — every join column, whether the pod
      can query on it (measured), its key shape, and one probed anchor per
      entity (Step 37)
- [ ] Every join key is an edge, a compose recipe, or a matrix gap — no key left
      "noted" (Step 38)
- [ ] Cross-module matrix rows appended for the new module × every module
      already added, with verdict, seconds and evidence (Step 39)
- [ ] The cross-module guard set walked — each G-row triggered has a test, each
      not triggered is named not applicable (Step 40)
- [ ] Cross-module prompt block written with `# Pair:` lines, probed fixtures
      and matrix-matched ground truth; honest refusals in the refusal file with
      verbatim `# Refusal:` lines (Step 41)
- [ ] Workbook row + investigation doc + handoff + PR merged (Step 42)

---

## Appendix F — Defect learnings (root cause → guard-rail)

Every defect that changed how a step above is executed is recorded **at that
step** (with its F-NNN) and indexed here. The full entry — reproduction, fix,
falsifier — lives in `docs/fusion_applications/fixes/FIX_PLAN.md`. The columns
below are the three questions a modeller asks: *what broke, why it broke, what
the next module must do so it does not break in a new form.*

This appendix is the **history** (per window, per defect). The **families and
the one check that prevents each** are in **Appendix I** — walk that before a
cold run; come here for the full story.

### F.1 Window 04 — Financials Cash Management (2026-12-18/19), all FIXED

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-099 | 14, 17, 26 | a hand-built tool was missing the standard `missing_records` arg → `show the bank accounts with missing details` refused `unsupported_filter` | diff each tool's `inspect.signature` against the standard argument set BEFORE the cold run; add a guard test |
| F-100 | 16, 18 | wrapper typed `created_date` as a dict; the parser emitted a bare ISO string → FastMCP boundary ERROR before the tool ran | type every wrapper arg as the union of parser shapes (`dict \| str \| bool \| None`), coerce inside, and test each shape |
| F-101 | 14 | a new tool compared `CountryName` exactly (`_same`) while the parser emits ISO `'US'` and the pod stores `'United States'` → 0 of 99 banks | one shared country matcher (`_country_matches`); never a per-tool equality on a display name |
| F-102 | 13, 19, 25 | the route map named `/cashPools` (2 rows) but no `kg_entity`/tool existed → `unknown_entity` | reconcile the route map against `kg_entity` before Step 26; build entity + tool + wrapper + synthesis + parser + classifier together |
| F-103 | 24 | the parser shortened "account BofA-2869" to `BofA`; a substring matched two accounts → 500 rows instead of 322 | the rule says copy the name VERBATIM; never substring-match a short fragment silently |
| F-104 | 15 | `bank_contains='Bank of America'` counted 31 accounts over 3 bank names when 27 carry the exact name; no note said so | a phrase-match count discloses the split (the branch tool already did; the account tool did not) |
| F-105 | 15 | the use-flag partition printed the UNION of two flags (133) and hid the per-flag 67 / 128 | a disjunction reports each flag's count, not only the OR total |
| F-106 | 24, 31, 32 | `transfer 19021` parsed as `from_account: 'BO_BOA_USA'` on some runs; the answer was right BY LUCK | forbid the wrong filter in the rule AND add a deterministic post-parse repair (unit-tested per shape); never accept "right by luck" |
| F-107 | 15, 31 | the shared shelf note said "17 of them do not satisfy the condition" without naming the filter — reads as if the server `q=` failed | a local-filter note names the predicate(s) and says the server clause matched all; fix in the shared helper |
| F-108 | 22, 26, 33 | the label table covered 22 of 143 entities; the unknown-entity refusal printed `those records` 135 times | label the module's entities (`_ENTITY_LABELS` + `KNOWN_KG_ENTITIES`); the list dedupes and drops placeholders; record the excluded set as pending |
| F-109 | 24, 32 | the template `created_date` was applied to `TransactionDate` because the parser still emitted it for a transaction-date question | a date question emits the row's own date filter (`date_from`/`date_to`); the tool discloses the bound and the surviving count |
| F-110 | 16, 18, 26 | `summarise the bank account uses` parsed as `group_by: true` and FastMCP rejected it BEFORE the tool ran (`Input should be a valid string [input_value=True]`) — a `str`-typed wrapper arg | type every text bound `str \| bool \| None`; `shelf.unbound_flag_blockers` + `blocked_result` REFUSE an unbound flag (never match the string `'True'`); a guard test asserts every wrapper text arg is a union with `bool`; the guard picks this up, so the depth corpus runs after Step 26 |
| F-098 | 16, 18 | `search_gl_balances` rejected a scalar `periods` (`'6'` for "the last 6 months") — a list-typed wrapper arg — and a supplied period window was ignored by the no-period fallback | a LIST-typed arg the parser can emit as a scalar is typed `list \| str \| int \| bool \| None` and coerced in the tool (a digit is a COUNT, not a period name); set the period from the supplied list BEFORE the no-period fallback |
| F-087 | 26 | the default `pytest` run executed 23 live-service test files (the `addopts` marker filter missed unmarked files, and deselected a file the developer NAMED) | the `integration` marker is applied to every live-service test file and enforced in `tests/conftest.py` (deselect unless the file is named, `SPIRE_LIVE_TESTS=1`, or `-m`); a guard test fails when a file that calls a live client has no marker |
| F-096 | 14, 31 | a 404 from a keyed item path was reported as "does not exist" while the account-child route lists the record | a 404 from an item path is answered by the child route before anything is called absent; the miss wording says "on this connection" and names the route limitation |
| F-097 | 22 | a count headline took its noun from the prompt, so 5,152 enrollment ROWS printed as "5,152 employees" | the count noun is the ROW GRAIN: a person word is replaced by the entity's own noun when the entity is not a person, and the tool's distinct-count note is carried on `CountResponse.truncation_notes` |

### F.2 Carried-open defects from earlier windows (do not re-diagnose)

| Defect | What it is | Where it bites | Guard-rail |
|---|---|---|---|
| F-087 | the default `pytest` suite runs live-pod tests and hangs | Step 26 | run only the named guard files; never the full suite |
| F-093 | field-synonym vocabulary is loaded and never applied | Step 24 | do not rely on a field synonym to resolve; check the vocabulary path before adding one |
| F-096 | a credit memo the account child lists is refused by the by-id route | Step 31 (Receivables) | not touched by a Financials module add |
| F-097 | the count noun is taken from the prompt, so a row count is printed under a person word | Step 22 | the count noun is the counted COLLECTION's (`_ENTITY_LABEL` / `_HCM_LAYOUT`), never the prompt's noun |
| F-098 | `search_gl_balances` rejects a scalar `periods` | Step 16, 18 | same class as F-100: accept the parser shapes at the boundary (shared coercion layer) |

### F.3 Procedure / script gaps found by Window 04 (all now written into the steps)

| Id | Gap | Where the correction now lives |
|---|---|---|
| P-W04-1 | the oedmf chapter scraper was not committed and two Cash Management pages publish concatenated column cells | Step 6 ("The scraper") |
| P-W04-2 | `gen_module_dict_kg.py` had no module filter (a second module in the same dossier matched both) and a 4,000-char SQL limit (ORA-01704 on a view query) | KG section ("Module dictionary seed"), Step 19 |
| P-W04-3 | `gen_module_route_kg.py` was Assets-hardcoded — no module dispatch | KG section ("Route map seed"), Step 13 |
| P-W04-4 | the classifier menu is not regenerated by `rebuild_kg.sh` | Step 25 |
| P-W04-5 | the Cash Management business-object extract was not taken | Step 6 ("Business objects") |
| P-W04-6 | the tier files are shared per application while the guard tests hardcoded the first module's 46 prompts | Step 26, Step 27 |
| P-W04-7 | Step 27's "Phase 4 corpus" paragraph was written as an **Assets worked example** (hardcoded file names, generator, test), so Cash Management was built with no matrix/depth corpus at all — found only at the close-out recheck, along with three other step outputs (stale `print_kg.py` expected rows, two Step 26 guard files never run, missing `wNN_probe_VERDICT.md` / `wNN_metrics.json`) | Step 27 (the corpus is per MODULE: `scripts/gen_module_corpus.py --module <m>`, `prompts/<app>/<module>/`), and every step now ends with a **Checkpoint** line verified by `scripts/check_step_outputs.py` (Appendix G) |

### F.4 Window 05 — Financials Expenses (2026-12-19)

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-112 | 14, 16, 17 | `_unbound_flag_blockers` returns a **dict** and the F-110 call sites tuple-unpack it, so every text bound became its own parameter NAME (`status='status'`) — Cash Management shelves refused every unfiltered call; Expenses was written dict-by-key and verified live | unpack the dict by key (`bounds["<name>"]`); add a guard that an unfiltered shelf call returns its true total; the helper's shape needs a test |
| F-113 | 28, 32 | the router is nondeterministic for a bare `transfer <number>` (4/6 cashmanagement, 2/6 inventory → `TransferOrder cannot be filtered by 'by_number'`); a deterministic `_correct_modules_for_transfer_number` now pins it | a routing miss that recurs is a deterministic correction in `router.py` with a unit test, not a re-worded caution |
| F-114 | 22, 26 | the nine Expenses grouped shapes (`expense_*_grouped`) were in neither `_LOCAL_AGGREGATION_BUILDERS` nor `AGGREGATION_SCHEMAS`, so grouped answers rendered as one row `id : 0`; the CashPool `cash_pools_grouped` shape had the same gap from Window 04 | register every new `shape=` tag in BOTH maps (builders + schemas) BEFORE the cold run; add a guard test |
| F-115 | 19, 27 | the Expenses KG declared `created_from` + `created_to` as two filter types, while every other module declares ONE `created_date` filter (`tool_arg_name=created_from`, `tool_arg_name_hi=created_to`) — the parser emits `created_date`, so 5 matrix cases failed | copy the `created_date` filter row from another module; never invent new filter-type names for a date range |
| F-116 | 24, 27 | the parser block's own example taught `'expense types for airfare' -> by_name`, so the smoke prompt returned 9 name matches instead of the 26 AIRFARE category types | a CATEGORY word goes to `by_category` / `by_category_code`; an example in the block that teaches the wrong filter is a defect — check the examples against the measured buckets |
| P-W05-1 | 19 | `gen_w05_kg.py` re-run collided with its own appended block in `kg_schema.sql` (the synonym-collision assertion scans the seed) | strip the previous window section from the seed before reading prior terms (generator fix in `gen_w05_kg.py`) |
| P-W05-2 | 28 | editing source files while a cold run is in flight restarts the dev server and kills the run (`Connection closed` → `All connection attempts failed`) | never edit source during a cold run; if a run dies mid-file, keep the log, fix, restart, and re-run the WHOLE tier into a new log |

### F.5 Window 06 — Financials Payables (2026-12-19)

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-117 | 28 | the legacy `search_invoice_holds` default `limit` was 500; 223 active holds came back and the synthesizer hit the 8192-token completion cap (`ERROR: synthesize: Could not parse response content as the length limit was reached`) — the prompt produced NO answer | a legacy tool whose shelf can exceed ~100 rows needs the same 25-row default the new shelves use; a `limit` default is a synthesis budget, not a nicety |
| F-118 | 28 | the Invoice root guard refused a bare filter-less list (`list the payables invoices`) with `missing_identifier` — while `search_invoices()` answers it in 4.3 s with a bounded 25-of-49,170 page (`truncated=True`) | the guard refuses a FILTERED intent with no scope (`if not has_root_ref and intent.filters:`), not an unfiltered list; check the tool's own bound before refusing |
| F-119 | 24, 31 | the parser emitted the TOOL-ARG spelling `scope_contains` as a FILTER TYPE on the nine setup entities (which declare `scope`), so two verify prompts refused `unsupported_filter` over a 1–2-row answer | the D-12 alias table is where a tool-arg/filter-type confusion is settled; add `scope_contains → scope` for every Payables setup entity and check the parser's spelling against `kg_entity_filter.filter_type`, not the tool signature |
| F-120 | 31, 32 | `show the payables invoices created in 2026` parsed `created_date` (the setup-collection filter name) onto Invoice (which declares `invoice_date`) and the ROOT GUARD refused before `_validate_intent_filters` could alias it | an alias must be honoured by the entity root guard too — `planner.py` now resolves `_resolve_filter_alias` per filter and writes the declared type back; a date-range question about an Invoice is `invoice_date` |
| F-121 | 19, 28 | the approval-history shelf shipped `max_pages=1`; a grouped answer counts what was fetched, so `how many invoice approval steps per action` said `500 records across 1 actions` for a 4,555-row, 11-action table | a shelf whose grouped/count answer must cover the collection sizes `max_pages` to the measured row count (4,555 / 500 = 10); a `max_pages=1` shelf can only ever answer a page |
| F-124 | 17, 28 | `missing_records` is the shelf's ONLY blank-column test and it tests `missing_fields`; the calendar-type shelf listed `calendarName`/`calendarType` (never blank) so `list the payables calendar types with no end date` answered `No payables calendar types found` over 12 blank-`toDate` rows | `missing_fields` is the column a reader asks about for this collection, not the identity columns; measure which column is actually blank before setting it |
| F-122 | 22, 24, 29 | `what is the total invoice amount for supplier 1252` listed 25 of 1,351 invoices and gave no total; the `total_only` shape sums `InvoiceAmount` ACROSS currencies (9 of them on this supplier) | an amount total over a multi-currency population is stated ONE TOTAL PER CURRENCY — never one blended figure; and a "total invoice amount" question needs its own measure (`total_measure='invoiced'`), not the D-A2 owed reading |
| F-123 | 19, 24, 29 | `which payables invoices have no supplier number` refused `missing_identifier`; the legacy `search_invoices` had no `missing_records` arg and Invoice declared no such filter. The earlier "0 rows" note was a spelling error — `q='SupplierNumber is null'` returns **11,266 of 49,170** | a legacy tool needs the standard arg + KG filter + guard-list entry together (F-099). And on FSCM an is-null clause is spelled `is null`, not `=null` — a `None` totalResults is not proof of zero rows |
| F-125 | 27, 29 | `list the invoice lines for invoice 489504` answered `No invoices found`: 489504 is an InvoiceId (invoice ABC-10172016001, 6 lines), not an InvoiceNumber, and `_extract_invoice_number` deliberately treats a bare numeric token as ambiguous | when an all-digit reference matches no InvoiceNumber, ask the keyed path before calling the record absent (F-096's principle) and name the id space in a note |
| F-126 | 24, 28, 32 | the same prompt drifted between cold runs: `list the payables calendar types with no end date` answered 12 (missing_records) then 13 (active_only) | a model-behaviour drift on a blank-column ask gets a deterministic post-parse repair (`_apply_blank_field_filter`), not a re-worded rule; a fix that depends on the model choosing the same filter twice is not a fix |
| F-127 | 25 | regenerating the classifier menu (Step 25) re-routed the Assets prompt `show me the tax books` to `payables` → `unknown_entity`; it answered in Window 05 from `generalledger` | adding entities to the menu can steal a neighbour module's prompt — re-run the OTHER modules' verify prompts after Step 25, or add the deterministic router correction (`_correct_modules_for_tax_books`) |
| F-119b | 19, 27, 31 | the F-119 planner alias fixed the refusal but the PARSER still emitted the tool-arg name `scope_contains`, so 9 matrix cases stayed red | a filter-type alias must exist at the PARSER too — and be entity-scoped, because six Expenses entities really declare `scope_contains`; read `kg_entity_filter` (`filter_type` vs `tool_arg_name`), never the tool signature |
| F-128 | 24, 27 | six matrix cases `"<entity> with status Active"` parsed as `active_only`; the block teaches "a bare status word → a `status` filter" | an EXPLICIT `status <VALUE>` phrase is a `status` filter; the bare adjective (`list the active payment terms`) is `active_only`. Two different prompts, two different filters — do not collapse them |
| F-129 | 19, 24, 27 | all nine setup entities were seeded with the standard `scope` filter but only three shelves have a business-unit column; the other six answer `scope_contains` with a blocked result, and the PARSER could drop the filter and answer the unfiltered list (silent widening) | the dangerous half is the silent widening, not the declaration: restore a dropped business-unit ask as a `scope` filter (`_apply_scope_from_business_unit`) so the shelf refuses and NAMES the missing column. A KG row whose tool refuses with a reason is the honest shape — never remove it just to silence a matrix case |
| F-130 | 27, 29 | 9 of the 40 remaining matrix failures expect ONE filter where the parser chose a declared equivalent (`group_by` vs `group_by_*`, `name` vs `by_*_name`, `active_only` vs `enabled_only`) | the corpus expectation must encode every correct answer — emit `filter_any:<a>|<b>|…` for every equivalence pair, or the matrix reports a pass as a fail |

### F.6 Window 08 — Financials Advanced Collections (2026-12-20)

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-156 | 28, 31 | the count sentence pluralised a consonant + `y` noun with a bare `s` — `There are 222 collection strategys.` The rule only knew "sibilant → `es`, else `s`", and the docstring asserted no entity noun ends in consonant + `y`; `collection strategY` / `collection delinquencY` do | when a module introduces a new row-grain noun, run the count prompt for it and read the sentence, not just the number. A plural rule that enumerates endings needs a guard test per ending it claims |

Also learned in this window (no `F-` id — process, not product):

- the classifier may pick a NEIGHBOURING module for a report-layout prompt
  whose report belongs to the new module (`show the aging by common currency
  report` → `receivables`). The refusal was still correct, so the row is a pass
  with a disclosed note — do not "fix" routing by widening the new module's
  caution over a concept the neighbour owns.
- **the module's corpus phrases must be unambiguous** — rephrase to a concrete
  value (`… named TXN-100`) or a full synonym, and use `filter_any` (F-130)
  when the parser has a valid alternative. Fixed in the generator, not the
  parser.
- **recording the new module's golden invalidates the earlier modules' goldens**
  (the key embeds the KG menu). Re-record them in the same window or record the
  staleness in the close — do not leave the integration test red unexplained.

### F.8 Windows 12–17 — the cross-module wave (F-190…F-200) — all FIXED

This is the cluster Section J (Steps 37–42) exists to prevent. Every row here
was found by running a **60-prompt cross-module set at the end of the
application**, after six modules had been built and validated in isolation.

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-190 | 26, 40 (G4) | a planner `RefusalError` returned `refusal` with no `error` and no `plan`, so `_continue_or_end` routed the run into `execute` → `execute: 'plan'` (a clean refusal recorded as an ERROR, promptkit exit 1) | end on `refusal` as well as `error`; guard: a planner refusal never reaches `execute` |
| F-191 | 40 (G5) | a two-clause question was answered from one clause; the other clause was dropped silently on 14 of 24 answers | a routed module (≥2) that no executed tool covered renders the not-answered disclosure — a composed tool covering all its legs is exempt |
| F-192 | 38 | no cross-module join existed at all: one Intent, one target entity, and the compose layer was 3 Assets-only recipes — 31 of 36 refusals were "no relationship expressible" | generalise compose to cross-module legs with declared join keys and fan-out; probe which tool filter accepts the key on the pod BEFORE writing the recipe |
| F-193 | 40 (G6) | the classifier named only one module for a two-module question on 45 of 60 prompts | the classifier instruction and schema require EVERY named module, in mention order; regression set of two-module prompts |
| F-194 | 38 | four more pairs had no recipe; and the engine lacked three things — a key-shape transform, a fan-out count that is not `len(items)`, and two fan-out legs from one list | key normalisation in the recipe's `arg_map`; `count_as` = the leg tool's own `total_available`; multi-fanout merges by source-row index; a per-module compose profile |
| F-195 | 38, 39 | a fan-out re-read the SAME pod slice once per unresolved key — 189.9 s on one prompt | an in-process pod-data GET cache (`SPIRE_POD_CACHE_TTL_SEC`, off by default) or a bounded scan; record the seconds in the matrix row |
| F-196 | 37 | Invoice declared `unpaid` and never its sibling `paid_only` → "the invoices paid to X" refused `unsupported_filter` | declare the sibling filter with the declared one, and record it in the join surface |
| F-197 | 37 | the account matcher compared a dashed combination against the pod's dotted storage as a raw substring → a silent 0 rows ("none found"); an unscoped combination ask rendered a false empty | separator/padding-insensitive matching, shared by every tool that matches an account (also F-157); a bounded, disclosed scan; an `empty_summary` that names the window instead of the generic "No … found" |
| F-198 | 38, 40 (G1, G8) | the payment-process-request chain had no KG edges; the include path allowed 1 hop while filter targets allowed 2; the include gate refused what the planner could plan; and a CORRECT answer was rejected as hallucinated (`hcm_ids=[22]`) because the renderer's identity columns were not harvested | edges name the tool ARGUMENT in `iter_fields_json`; the 2-hop include allowance in the planner AND the gate; harvest every new row-identity column in `response_validation._collect_valid_ids` |
| F-199 | 37, 38, 41 | the cash account had no link to the invoices paid from it — the key (`DisbursementBankAccountName`) lives on the PAYMENT row, not the bank-account row; and the prompt fixture `59300` matched 0 of 139 bank accounts because it was a Receivables customer account | record which side of the pair carries the key; digits-only account matching; an edge referencing a generated entity's row is seeded in `scripts/sql/post_generated/`; probe every fixture against the pod before writing the prompt |
| F-200 | 40 (G2, G3) | no tool carried both "paid" and "unpaid" per supplier (the two measures live in different modules); and a new aggregation shape missing from either registry renders as ONE row `id: 0` | a new `shape=` in BOTH `AGGREGATION_SCHEMAS` and `_LOCAL_AGGREGATION_BUILDERS`, plus the row/response models, validator and ranking config; a new `op=` named in all three parser instruction places; gate the scans so a two-book aggregation stays bounded |
| (no id, Window 17) | 40 (G7) | a requested `fields=` list trimmed an included child's bucket down to the repeated parent column, because none of the requested columns were the child's | an included-child bucket carrying none of the requested columns keeps its own columns |

**What the wave says in one paragraph.** Three structural limits caused most of
it: (1) a single-target Intent with no join, (2) registries that must be edited
in pairs (builders + schemas; planner + gate; the three parser instruction
places), and (3) a discovery pass that treated a link as obvious rather than as
a measured fact. The refusal categories the wave finally settled on —
`no-link`, `no-column`, `dictionary-only`, `missing-identifier`, `unparseable` —
are the vocabulary a module's measured gaps must be recorded in.

### F.9 Windows 18–19 — the Financials close-out and the repeat-fix POC (F-201…F-208, and F-165 closed)

The window that turned the defect register into a **learning**: it asked, for
each bug, *where was it CREATED* rather than where it showed. Three things
were proved — (1) most of these defects live in the KEY, not in the limit;
(2) a rule written twice cannot be proved fixed; (3) a fix without a control
run is a guess. The proofs are in `REPEAT_FIX_POC.md`; the family table is
**Appendix I**.

| Defect | Step | What happened (root cause) | Guard-rail for the next module |
|---|---|---|---|
| F-165 | 15, 26 | the pod reports 1,637 accounting rules and 1,356 payment requests but its own offset paging stops after ~500 rows, so a grouped answer counted 501 rows as the total (COMPLETED 475 against the pod's 1,242) | detect the ceiling in the SHARED shelf layer from the walk itself (`not hit_cap` and the pod still reports more); a capped grouped answer counts each bucket from the pod's own `totalResults` over the shelf's declared vocabulary; no per-shelf opt-in. Guard: `tests/test_f133_paging_ceiling_shared.py` |
| F-201 | 27, 28 | a single-day invoice-date window answered 0 rows: the parser's `to` is inclusive, the tool's `invoice_date_before` is strict — and the window paged 9,186 rows to find them | an inclusive day window sends `before = to + 1 day`, and a window that fits in one date-ordered page is fetched in one page; test the boundary date |
| F-202 | 24, 31 | "Nov 21" and "sep 27" parsed as a MONTH on one run and a DAY on the next — parser drift (family F) | decide a two-meaning word ONCE, deterministically, at the parse seam: space = day, hyphen = period, no year = current year; a pure post-parse repair with a unit test per shape; 3 identical cold runs |
| F-203 | 15, 32 | the GL balance probe read 8 of a 12-candidate account — a bound, not a fix | bound the probe to the candidate sample AND run the probes concurrently (12 candidates: 64 s, was 83 s); record the seconds |
| F-204 | 22, 34 | `SupplierPaidAndOutstandingResponse` had no formatter branch, so a correct answer printed a raw pydantic repr | every new response shape needs a formatter branch — check it the moment the schema is registered (see F-114 family E) |
| F-205 | 32 | a rejected balance probe (HTTP 400) disclosed the request URL and threw away the pod's own sentence ("You must enter a valid value … GL-782256") | on an HTTP error read the fault body (`exc.response.text`), keep the pod's sentence and its code line; one helper (`_pod_fault_text`), never the URL |
| F-206 | 14, 32 | the GL balance KEY was built four ways wrong on one read: the combination had 5 segments from `/codeCombinationsLOV` (the 6th invented as `0000`), the segment order had Product and Intercompany swapped, the period was sent as `01-25` (the finder takes `Jan-25`, else GL-782237), and the ledger was the fixed default `US Primary Ledger` instead of the ledger the LOV row names. Answer: "no GL balances found" over 6,000.00 USD on the pod | build the key from the source that carries all its parts — the id (`CodeCombinationId`) resolves to the six real segments through `/accountCombinationsLOV?q=_CODE_COMBINATION_ID=<id>`; `SEGMENTS` in the pod's own order; the ledger names the LOV row carries are probed; the period is translated at the one place the request is built. **When a lookup answers "not found", check the KEY before raising a bound** — and read the pod's fault sentence (F-205) |
| F-207 | 19, 22, 24 | "reporting units with the name of their legal entity" refused — **0 of 28 `kg_edge` rows touched a Legal entity** — although the key (`LegalEntityId`) was on the row and filterable on both LOVs; then the answer was rejected as "hallucinated" (`hcm_ids=[…]`) because `LegalReportingUnitId` was not harvested; then the fetched entity names were dropped because the include table rendered only on the no-fields path | the link is a KG edge (`many_to_one`, `join_only`, `kg_edge_tool` → the entity's own fetcher) seeded in `post_generated/`; harvest every new row-identity column; render include rows from the executor output on EVERY path. Guard: `tests/test_f207_reporting_unit_legal_entity_join.py` |
| F-208 | 14, 31 | `legal_entity_id` was passed to the tool, unpacked from `bounds` — and never forwarded to `query_shelf` (the sibling jurisdiction tool wires its twin), so the answer was the whole 463-row collection | every bound the parser emits must reach the query; a filter read and never used is a defect. A static scan of every tool for a `bounds[…]` read with no later use is now a guard: `tests/test_f208_reporting_unit_entity_filter.py` |

**What the POC says in one paragraph.** The three POC rows (F-165, F-202,
F-206) were each an instance of a family with five or more closures behind it,
so each was fixed **once at the seam** — the shared shelf layer for a ceiling,
the parse step for a reading, the key-builder for a key — and proved by a
**control run** (revert the fix → the guard must fail → restore → pass) and by
**SQL truth**. The fourth row (the F-157 → F-197 account matcher) proved the
other half: a rule that exists in two files cannot be proved fixed, so the
duplicate was deleted and ONE definition (`tools/account_match.py`) is imported
by both callers. Every rule above is carried forward in **Appendix I**, which
is the part a new module walks before its cold run.

### F.7 Reading order for the next module

1. Read this appendix and the "Learnings" block inside each step the module
   touches (Steps 6, 13–19, 22, 24–28, 31–33) — **and F.8 (cross-module), even
   if this module adds no link of its own**: the join graph is assembled
   module by module. **F.9 (the repeat-fix POC)** is the one to read for how a
   fix is proved: seam, control run, SQL truth, one definition.
2. Walk **Appendix I** (the recurring defect families) and the "nine questions"
   checklist at the top of section H before the cold run — that is the list
   that carries fewer bugs into the next module.
3. Build the tools; diff signatures against the standard argument set; reuse
   the shared matchers.
4. Reconcile route map ↔ `kg_entity` before Step 26.
5. Label the module's entities in `_ENTITY_LABELS` + `KNOWN_KG_ENTITIES` and
   remove them from the pending list in `FIX_PLAN.md` F-108.
6. After any fix: restart the stack, re-run the tier into a NEW log, and
   score THAT log (non-determinism: the same prompt can pass on run 1 and
   fail on run 2).
7. "Right by luck" is a defect — record the falsifier and fix it in-window.
8. Capture the join surface during discovery and declare it in the KG in the
   same window (Steps 37–38) — do not leave the joins for a cross-module run at
   the end of the application.
9. Append the module's matrix rows, walk the guard set and write its
   cross-module prompt block before the cold run (Steps 39–41).
10. Record every gap in the settled vocabulary (`no-link`, `no-column`,
   `dictionary-only`, `missing-identifier`, `unparseable`) with the command that
   measured it — and keep honest refusals in their own prompt file.

---

## Appendix G — Step output table (what each step must leave behind)

Every step ends with a **Checkpoint** line naming its outputs. This table is the
complete list, and `scripts/check_step_outputs.py` checks the machine-checkable
rows for a given `--application <App> --module <Module>` (it never edits
anything; exit 1 names the missing artefact).

| Step | Required output | Path / command | Checked |
|---|---|---|---|
| 1 | brief restated, user replied "confirmed" | handoff / investigation | manual |
| 2 | environment facts (python, `runsql.sh`, stack state, `personas.yaml` mtime) | window notes | manual |
| 3 | approved `Group` in `Modules`; window share written | `docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` | manual |
| 4 | branch `<Area>-<Descriptive>` | `git branch --show-current` | manual |
| 5 | the six hardcoded places name the module (new modules only); per entity a spec exists and generates its plumbing | `grep -n <module>` on the six files; `specs/entities/<Entity>.yaml`; `scripts/gen_entity_plumbing.py --check` | `--step 5` (module lists; specs guarded by `tests/test_generated_in_sync.py`) |
| 6 | dossier + `tables.json` / `views.json` / `soap_operations.json` | `docs/fusion_applications/dossiers/<app>/` | `--step 6` |
| 7 | `/describe` json per candidate | `evidence/wNN_describe_<resource>.json` | `--step 7` |
| 8 | counts per resource | `evidence/wNN_metrics.json` | `--step 8` |
| 9 | `q=` / `orderBy` / `fields=` / `expand=` / key findings | dossier | manual |
| 10-11 | SQL probes + REST↔SQL gap table | `evidence/wNN_probe*.txt` | manual |
| 12 | probe verdict + verdict class | `evidence/wNN_probe_VERDICT.md` | `--step 12` |
| 13 | demand-coverage gate exit 0, family table in dossier | `scripts/gate_demand_coverage.py` | `--step 13` |
| 14-18 | tool, wrapper, standard args, guard tests | `src/spire/mcp_server/tools/<module>_*.py`, `server.py` | `--step 18` |
| 19-21 | entity KG rows generated from the spec (`scripts/sql/generated/<module>_entities.sql`, loaded by `rebuild_kg.py`; a converted entity's hand rows removed from `kg_schema.sql`) + any hand-written generator block + rebuilt KG + bumped `print_kg.py` rows | `specs/entities/`, `scripts/gen_entity_plumbing.py`, `scripts/sql/generated/`, `scripts/print_kg.py` | `--step 21` (entity rows guarded by `tests/test_generated_in_sync.py`) |
| 22 | synthesis registrations + capability labels | `synthesizer/`, `nl_parser/capability.py` | manual |
| 23 | physical carriers in the dossier; no `sql_overlay` row | dossier | manual |
| 24 | parser block + manifest entry + block count; module draft schema generated from the specs (B2) | `src/spire/nl_parser/context/<module>/b_*.sysprompt`, `order.manifest`, `src/spire/nl_parser/schemas/<module>.py` | `--step 24` (schema guarded by `tests/test_b2_schema_parse.py`) |
| 25 | regenerated classifier menu | `src/spire/nl_parser/context/routing/classifier_menu.sysprompt` | `--step 25` |
| 26 | validators + guard files + module guard test + stack restart | `scripts/validate_kg_schema.py`, `tests/test_<module>_module.py` | `--step 26` |
| 27 | tier slices (`# Module: <module>`) + manifests + Phase 4 matrix/depth corpus + generator + completeness test; the module golden recorded from the live matrix (B3) | `prompts/<app>/<app>_{smoke,verify,exhaust}.txt`, `prompts/<app>/<module>/`, `scripts/gen_module_corpus.py`, `tests/golden/intents/<module>.json` | `--step 27` |
| 28-29 | cold-run log (`N PROMPT / 0 ERROR`) + D-6 scorecard in the investigation; replay (`--replay tests/golden/intents/<module>.json`) matches the record | `evidence/wNN_<module>*.log`, investigation doc | manual |
| 30 | workbook `Modules` row updated | `tracking/Spire_Application_Tracking_v.01.xlsx` | `--step 30` |
| 31-33 | layer named, one-commit fix, FIX_PLAN/Appendix F entry | `docs/fusion_applications/fixes/FIX_PLAN.md` | manual |
| 34 | evidence set + investigation (S1-S6) | investigation doc | `--step 34` |
| 35 | commits, clean tree, handoff | `docs/fusion_applications/handoffs/<NN>_<Name>.md` | manual |
| 36 | Appendix E walked; Appendix F guard-rails applied | investigation doc | manual |
| 37 | Join surface section: join columns, measured queryability, key shape, one probed anchor per entity, gaps with classes | module dossier + `evidence/wNN_joins_<Entity>.txt` | manual |
| 38 | Every join key is an `kg_edge` (+ `kg_edge_tool`, arg name in `iter_fields_json`), a `kg_module_compose` recipe (+ legs), or a matrix gap; edges for generated entities in `scripts/sql/post_generated/`; planner + gate guard per edge | `scripts/sql/kg_schema.sql`, `scripts/sql/post_generated/`, `scripts/sql/modules/<app>/*_compose.sql`, guard tests | `--step 21` covers the KG; the rest manual |
| 39 | Cross-module matrix rows for new module × every already-added module (verdict, seconds, evidence) | `docs/fusion_applications/dossiers/<app>/<app>_CROSS_MODULE_MATRIX.md` | manual |
| 40 | The triggered G-rows each have a test; the untriggered ones are named not applicable | module guard test + investigation doc | manual |
| 41 | Cross-module prompt block with `# Module:` / `# Pair:` / `# Ground truth:`; refusal file with verbatim `# Refusal:` lines + categories | `prompts/<app>/<app>_cross_module*.txt` | manual |
| 42 | Matrix rows, pair verdicts and disclosed gaps in the investigation `S4`/`S5` and the handoff | investigation doc, handoff | manual |

The lesson behind the table (P-W04-7): Step 27's Phase 4 corpus was written as
an Assets **example**, so Cash Management shipped without it; three other step
outputs were also missed and only surfaced at the close-out recheck. An
"example" inside a step reads as optional — write the rule in module-neutral
terms and name the example as an example.

---

## Appendix H — Entity spec → generated plumbing (B1), schema (B2), golden (B3)

One YAML spec per entity (`specs/entities/<Entity>.yaml`) is the single input;
`scripts/gen_entity_plumbing.py` is the deterministic generator. Full design
record: `docs/design/ARCHITECTURE.md` part 4, B1–B3; plan:
`docs/design/B1_B2_B3_IMPLEMENTATION_PLAN.md`.

**A spec carries**
- `entity`, `module`, `primary_key`, `display_name`, `resource`, `description`
- `label` — the plain-English capability label (`capability._ENTITY_LABELS`)
- `tool` — `name`, optional `primary_arg`, and `args` (name / annotation / default)
- `fields` — name, role, type, description (`kg_entity_field`)
- `synonyms` — term + notes (`kg_vocabulary` entity_synonym)
- `filters` — type, `tool_arg`, optional `tool_arg_hi`, query_style, field, op, notes (`kg_entity_filter`)
- `tool_bindings` — filter_type + notes (`kg_entity_tool`, one tool per entity)

**Generated (committed, never hand-edited)**
- `scripts/sql/generated/<module>_entities.sql` — the KG rows for the module's entities (loaded by `rebuild_kg.py` after `kg_schema.sql` and the module seeds; a converted entity's hand rows are removed from `kg_schema.sql`)
- `src/spire/nl_parser/generated_labels.py` — `ENTITY_LABELS`
- `src/spire/planner/generated_tool_args.py` — `TOOL_PRIMARY_ARG`
- `src/spire/mcp_server/generated/<module>_wrappers.py` — `WRAPPER_ARGS`
- `src/spire/nl_parser/schemas/<module>.py` + `schemas/__init__.py` — the B2 module-scoped draft schema (`<Module>DraftIntent`) and its registry `module_schema_for(modules)`

**Commands**
```bash
.venv/bin/python scripts/gen_entity_plumbing.py
.venv/bin/python scripts/gen_entity_plumbing.py --check
.venv/bin/python -m pytest tests/test_generated_in_sync.py -q
```

**The digest guard.** `--check` re-renders everything and exits 1 when a
committed generated file differs from the spec; `tests/test_generated_in_sync.py`
also asserts every spec entity is generated into the five KG tables, the seed
(`kg_schema.sql`) registers no spec entity, `rebuild_kg.py` loads the generated
SQL, the label equals
`capability._ENTITY_LABELS` (which merges the generated labels), the primary
arg equals `planner.registries._TOOL_PRIMARY_ARG` (which merges the generated
map), and the wrapper args equal the server signature.

**What is NOT generated (stays hand-written):** the tool body, the SQL
predicate/carrier expressions, the parser context block.

The first module converted: `cashmanagement` — 8 entities
(`CashBankAccount`, `CEBank`, `BankBranch`, `BankTransaction`,
`BankAccountTransfer`, `BankAccountUse`, `BankAccountUserRule`, `CashPool`).

### H.1 — B2 schema — the shape is generated, not prose

The same specs emit `src/spire/nl_parser/schemas/<module>.py`:
`target_entity` is a `Literal` over the module's entities (plus `""` for an
aggregate / compare / unanswerable draft), the filter type is a `Literal` over
the module's declared filter types, and a model validator rejects a filter
declared for a different entity. `router.route_and_parse` passes that schema to
`parse()` when the classified scope is ONE module that has one. An invalid draft
is re-asked once and then refused — not silently repaired. A module without a
generated schema keeps the loose `DraftIntent`.

Consequence for a module window: the parser block (Step 24) keeps only what a
schema cannot carry (disclosures, "never refuse this", what a row cannot say) —
do not restate the filter catalogue as prose.

**Measured caveat (Window 08, 2026-12-20).** The schema did **not** reduce
tokens: 68.5 k tokens per prompt answer in Window 08 against 68.8 k in Window 07
— flat. The reason is the open follow-up: the KG menu (entity descriptions,
columns, country aliases) still rides with the module blocks, so the parse
context is unchanged. B2 is a correctness win (the parser-defect class: 9
Window-07 parser defects → 0 in Window 08), not yet a token win. Do not cite B2
as a token saving until the KG-menu fold-in lands and is measured.

### H.2 — B3 golden — the flags, and what is opt-in

- **No flag** = today's live behaviour (live LLM; live pod for promptkit).
- **`--record PATH`** — run live and write the golden (`tests/golden/intents/<module>.json`).
- **`--replay PATH`** — serve the recorded drafts; no provider call. A missing
  recording raises an error — never a silent live fallback.
- A replay run prints the record stamp (date / provider / model) and warns when
  it is stale (provider or model moved, or the prompt block / KG changed —
  the system prompt is part of the key).
- Golden files are snapshots: re-record after a prompt-block, model, provider or
  KG change; the live cold run remains the gate at module close.

### H.3 — Not in `scripts/check_step_outputs.py`

The new artefacts (`specs/entities/`, `scripts/sql/generated/`,
`nl_parser/schemas/`, `tests/golden/intents/`) are guarded by tests
(`tests/test_generated_in_sync.py`, `tests/test_b2_schema_parse.py`,
`tests/test_golden_replay.py`) rather than by a `check_step_outputs` row. If a
row is added later, add it to Appendix G in the same change.

---

## Appendix I — Recurring defect families: check these BEFORE the cold run

The 135 Financials defects fall into 11 behaviour groups and 10 repetition
families (`FINANCIALS_BUG_LEDGER.md` Part 5). **A family is not closed by its
closures — it is closed by an invariant that refuses the next instance.** This
appendix is that invariant list. Appendix F holds the per-window history;
this is the checklist to walk before a module's cold run and again before
closing a bug fix.

### I.1 The families

| Family | How it shows up | The invariant (one line) | Where the fix belongs | The check to run |
|---|---|---|---|---|
| **A. Filter silently dropped** | the answer ignores part of the question — rows = the whole collection, no disclosure (F-139, F-149, F-184, F-208) | every bound the parser emits reaches the query; a filter read and never used is a defect | the tool (forward it) + a class guard | `tests/test_f208_reporting_unit_entity_filter.py::test_no_tool_reads_a_bounds_filter_and_never_uses_it` (static scan of every tool for a `bounds[...]` read that is never used) |
| **B. Undeclared filter / edge / spec** | a refusal: `unsupported_filter`, `unsupported_operation`, "is not a valid include", `unknown_entity`, `missing_identifier` (25 closures) | if the pod can answer it, the row exists in `kg_entity_filter` / `kg_edge` / the spec, the parser names it, the wrapper accepts it, the tool forwards it — the four together | KG + parser block + wrapper + tool, in ONE commit | the `kg_entity_filter`/`kg_entity_tool` ↔ spec ↔ wrapper-signature diff; `test_d03_line_filters.py` / `test_bug2_include_gate.py` pattern |
| **C. Entity number bound to the internal id** | filter by supplier/account/invoice NUMBER matches nothing or the wrong rows (F-065, F-066, F-068, F-079, F-125) | the number the reader says and the id the join uses are different columns — resolve the number to the id first, and say which you used | the tool's key resolution | a prompt per entity number (`by_number` vs `by_id`) |
| **D. A sample stated as the collection total** | "Showing 25 of 1,637" reads as 25; a grouped count over 501 rows says COMPLETED 475 (F-086 → F-091 → F-121 → F-133 → F-163 → F-165) | a number is either COUNTED from the rows we hold, or TAKEN from the pod and said to be partial — never a page as the total | the shared shelf layer (ceiling is DETECTED from the walk, not opted in per shelf) | `tests/test_f133_paging_ceiling_shared.py` |
| **E. Registered in one half only** | a grouped shape prints `id : 0` / a raw dict; a column is fetched but "isn't available" (F-114, F-132, F-161, F-162, F-148) | a new shape/field is registered in BOTH halves — schema AND local builder, `kg_entity_field` AND the tool's payload | schema + `_LOCAL_AGGREGATION_BUILDERS` + KG field row | the module's synthesis/KG assertions (`test_legalentityconfigurator_module.py` pattern) |
| **F. Parser drift (nondeterminism)** | the same prompt parses two ways, run to run (F-126, F-128, F-134, F-137, F-140, F-155, F-202) | a word that means two things is decided ONCE, deterministically, at parse — and the answer says which reading won | `parser.py` post-parse repair (pure function + unit test) | the repair's unit tests + 3 identical cold runs of the prompt |
| **G. The same bug, another module** | the fix landed in one module; the twin module still has the defect (F-157 → F-197, F-092 → F-201, F-086 → F-165) | when a rule is written, grep for the second copy: one definition, imported (a duplicate rule cannot be proved fixed) | one shared helper file (`tools/account_match.py`) | `grep -rn "def <the helper>" src/` returns ONE definition; a control run that reverts the shared function fails BOTH guards |
| **H. Boundary validation crash** | pydantic / FastMCP ERROR before the tool runs: `Input should be a valid …` (F-110, F-112, F-138, F-147, F-158, F-172) | a wrapper arg is typed as the union of parser shapes (`str \| bool \| None`, `list \| str \| int \| bool \| None`) and coerced inside the tool | the MCP wrapper + the tool (Step 16) | one test per emitted shape |
| **I. The count sentence is wrong** | "There are 1 account combination", "There is 0 …" over real rows (F-086, F-094, F-097, F-142, F-144, F-156, F-170) | the count noun matches the row grain, and the count is the rows the answer shows or the pod's own count | the renderer / count path | the count prompts of the tier |
| **J. Misroute** | sent to the wrong module, to one of two modules, or substituted onto the wrong entity (F-113, F-127, F-145, F-188, F-189, F-193) | a routing correction is a classifier/instruction line, not a widening of the classifier | `router.py` instruction or the classifier menu | a prompt with both module names in it |
| **K. A wrong key, not a small limit** | "no rows" after probing 12 candidates — the data was on the pod all along (F-206, F-203) | a lookup that answers "not found" may be a WRONG KEY: check every part of the key (each segment, its order, the ledger, the period spelling) before raising a bound or adding a retry | the key-builder, at the source | the exact prompt with SQL truth beside it |
| **L. The pod's own fault is thrown away** | the answer says `400 Bad Request for url …` instead of the pod's sentence (F-205, F-206) | on an HTTP error read the fault body (`exc.response.text`) and print the pod's own sentence — the code line included; never the URL | the one request helper, `_pod_fault_text` style | a rejected probe must show `GL-…` / the pod's message |
| **M. Include rows fetched but dropped** | the data arrives in `Outputs:` and the `Answer:` shows the parent table only (F-207, R1b) | include rows are rendered from the executor output on EVERY path (fields and no-fields), and every id the renderer emits is in the valid-id harvest | the shared renderer + `_collect_valid_ids` | `tests/test_f207_reporting_unit_legal_entity_join.py` |
| **N. A value fixed as a constant** | one ledger, one company, one cost centre baked in (F-206 `DEFAULT_LEDGER`) | the value comes from the row's own vocabulary (the LOV row, the company, the group), the constant is a last resort only | the resolver that reads the vocabulary | a prompt for an entity with a different vocabulary value |

### I.2 Walking it

Before a module's cold run, and before closing a bug fix:

1. **Diff every tool's signature** against the standard argument set (F-099)
   and the `bounds[...]` static scan (family A).
2. **Every declared filter is forwarded** — read the tool body and tick off each
   parameter against the `query_shelf(...)` call.
3. **Every count has a source** — the rows we hold, or the pod's count with the
   partial statement (family D).
4. **Every new shape is in both halves** (family E).
5. **Every fix has a control run** and its guard test fails when reverted
   (section H, question 5).
6. **Every rule that exists twice is deduped** (family G).
7. **The pod's own sentence is printed** on any HTTP failure (family L).
8. **Every filter the parser emits is exercised by a prompt** that would fail
   without it — not only by the guard test.

### I.3 Adding a family

A new defect that does not fit a row above: add the row here **and** the
Appendix F entry. Name the invariant that would have caught it — if there is
none yet, that is the guard test to write. A family recorded only in
`FIX_PLAN.md` is history; the row here is what a future module reads.
