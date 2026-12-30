# Fusion data index — where the application / module / table / view / column / endpoint data lives

Generated 2026-12-31. One row per dataset: where it is, what it holds, and which
URL or pod query it came from. Sizes and counts measured on disk.

---

## 1. Machine-readable extracts

Directory: `docs/fusion_applications/dossiers/financials/`

| File | Size / lines | Records | Holds | Source | Fetched |
|---|---:|---:|---|---|---|
| `tables.json` | 41 MB / 1,268,435 | 3,204 objects | Fusion table definitions + columns | `https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm` (G59650-01) | 2026-12-17 |
| `views.json` | 5.5 MB / 129,978 | 909 objects | Fusion view definitions + columns + Query section | same `oedmf` book, Views section | 2026-12-17 |
| `rest_resources.json` | 1.5 MB / 40,025 | 548 resources (728 in index) | REST root resources + attributes | `https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html` (G57900-01) | 2026-12-21 |
| `business_objects.json` | 1.3 MB / 34,387 | 167 objects | Business-object definitions | `https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm` (G61322-01) | 2026-12-20 |
| `reports.json` | 325 KB / 6,234 | 342 objects (591 in inventory) | Prebuilt report / analysis inventory | `https://www.oracle.com/docs/tech/financials-reports.xls` + `.../26d/analyze-and-report.html` | 2026-12-17 |
| `soap_operations.json` | 412 B / 15 | **0** (empty) | SOAP services + data objects | `https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/toc.htm` (G59658-01) | 2026-12-21 |
| `pod_objects.csv` | 114 KB / 4,156 | 4,155 | Pod tables/views (name + type) | Pod DB dev37: `ALL_TABLES ∪ ALL_VIEWS`, owner `FUSION` | 2026-12-17/18 |
| `pod_columns.csv` | 10 MB / 168,706 | 168,705 | Pod column metadata | Pod DB dev37: `ALL_TAB_COLUMNS`, owner `FUSION` | 2026-12-18 |
| `pod_probe_columns.sql` | 6 KB | — | The column-probe query itself | `ALL_TAB_COLUMNS` over the documented object list | — |
| `pod_probe_constraints.sql` | 6.5 KB | — | The constraint-probe query itself | `ALL_CONSTRAINTS` / `ALL_CONS_COLUMNS` | — |
| `pod_handles.json` | 5.7 KB / 200 | — | ERP-integration handle field names | `erpintegrations processTransaction-<handle>` probes on dev37 | 2026-12-18 |

Caveats:

- The `meta.module` field in `tables.json` / `views.json` / `business_objects.json`
  / `reports.json` reads "Assets" because that was the last chapter scraped. The
  arrays are **cumulative across all modules** — `meta.modules` lists the 21.
- Every table/view/rest/resource row carries its own Oracle page URL, so a single
  row can be traced back to its doc page.
- `soap_operations.json` is empty (`module_pages: 0`) — the `oeswf` book yielded
  nothing for the module probed. Treat it as no data, not as "no SOAP services".

### Generators

| Script | Emits |
|---|---|
| `scripts/scrape_oedmf_chapter.py` | `tables.json`, `views.json` |
| `scripts/scrape_farfa_resources.py` | `rest_resources.json` |
| `scripts/scrape_fabof_objects.py` | `business_objects.json` |
| `scripts/sql/gen_module_dict_kg.py` | module dictionary → `scripts/sql/modules/financials/<module>.sql` |
| `scripts/sql/gen_module_route_kg.py` | route map → `scripts/sql/modules/financials/<module>_routes.sql` |

---

## 2. Per-module dossiers

Directory: `docs/fusion_applications/dossiers/financials/` — 22 files
`*_DOSSIER.md`. Each one reconciles the Oracle books against the pod probe and
seeds the module dictionary.

| Dossier | Module |
|---|---|
| `advanced_collections_DOSSIER.md` | Advanced Collections |
| `assets_DOSSIER.md` | Assets |
| `bill_management_DOSSIER.md` | Bill Management |
| `budgetarycontrol_DOSSIER.md` | Budgetary Control |
| `cashmanagement_DOSSIER.md` | Cash Management |
| `expenses_DOSSIER.md` | Expenses |
| `financialscommonmodule_DOSSIER.md` | Financials Common Module |
| `financialsforasiapacific_DOSSIER.md` | Financials for Asia/Pacific |
| `financialsforemea_DOSSIER.md` | Financials for EMEA |
| `financialsforregionallocalizations_DOSSIER.md` | Financials for Regional Localizations |
| `financialsfortheamericas_DOSSIER.md` | Financials for the Americas |
| `generalledger_DOSSIER.md` | General Ledger |
| `jointventuremanagement_DOSSIER.md` | Joint Venture Management |
| `legalentityconfigurator_DOSSIER.md` | Legal Entity Configurator |
| `oraclefusionusfederalfinancials_DOSSIER.md` | Oracle Fusion U.S. Federal Financials |
| `oraclemiddlewareextensionsforapplications_DOSSIER.md` | Oracle Middleware Extensions for Applications |
| `payables_DOSSIER.md` | Payables |
| `payments_DOSSIER.md` | Payments |
| `receivables_DOSSIER.md` | Receivables |
| `revenue_management_DOSSIER.md` | Revenue Management |
| `subledgeraccounting_DOSSIER.md` | Subledger Accounting |
| `tax_DOSSIER.md` | Tax |

Every dossier carries a `## Provenance` table naming the same three doc books,
the release (26D) and the fetch date.

---

## 3. Reference documents

| File | Source / origin |
|---|---|
| `docs/fusion_applications/reference/SCHEMA_DISCOVERY_METHOD.md` | Procedure distilled from Phase 2; provenance `docs/plan/HANDOVER_KG_SCHEMA_PHASE2.md` |
| `docs/fusion_applications/reference/financials_application.md` | Financials application overview |
| `docs/fusion_applications/reference/KG_FIELD_TRANSLATION.md` | KG field-name translation tables |
| `docs/fusion_applications/reference/KG_ROLE_MAPS.md` | KG role maps (per-object column roles) |
| `docs/fusion_applications/reference/PENDING_KG_SCHEMA_CORPUS.md` | Pending KG schema corpus |
| `docs/fusion_applications/procedure/ADDING_A_FUSION_APPLICATION.md` | The step procedure for adding an application |
| `docs/reference/spire_fusion_endpoints_reference.md` | 139 KB; hand-curated `curl` results + pod quirks |
| `docs/reference/sql/*.docx` | SQL query prisms (Cash Management, PA, PO, PO Unique) |
| `docs/reference/data/oracle_fusion_schema_updated_tables.xlsx` | Legacy Fusion schema workbook |
| `docs/reference/data/spire_tools_modules.xlsx` | Tools × modules matrix |
| `docs/spire-prism/fusion-data-explorer-2026-10-28.md` | Earlier data-explorer notes |
| `docs/spire-prism/Unified-Data-Strategy.md` | Strategy notes |

---

## 4. Tracking workbooks

| File | Holds |
|---|---|
| `docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` | Application / module tracking (table of record) |
| `docs/fusion_applications/tracking/Spire_Application_Inventory_v.01.xlsx` | Application inventory |
| `docs/fusion_applications/tracking/Bak1-Spire_Application_Tracking_v.01.xlsx` | Backup of the tracking workbook |
| `docs/Fusion_Entity_Generatiion/Spire_Entity_Tracking_v.01.xlsx` | Entity tracking, worksheet `Entity_Track.v1` (user-owned SME data) |

---

## 5. Where the data flows

```
Oracle docs (26D)
   oedmf  tables/views  ─┐
   farfa  REST          ─┼─▶ scrape_*.py ─▶ tables.json / views.json /
   fabof  business obj  ─┤                  rest_resources.json / business_objects.json
   reports xls          ─┘                  reports.json / soap_operations.json
                                          │
Pod probes (dev37, owner FUSION)          │  per-row Oracle page URLs kept
   ALL_TABLES ∪ ALL_VIEWS ─▶ pod_objects.csv
   ALL_TAB_COLUMNS        ─▶ pod_columns.csv
   describe / totalResults ─▶ dossier probe tables
                                          │
                                          ▼
                        gen_module_dict_kg.py  ─▶ scripts/sql/modules/financials/<module>.sql
                        gen_module_route_kg.py ─▶ scripts/sql/modules/financials/<module>_routes.sql
                                          │
                                          ▼
                                    kg_* tables ─▶ MCP shelves/tools
```

---

## 6. Obsolete / moved / deleted paths — historical only

Do not use these; they are kept here so old docs citing them can be read.

All paths below are ABSOLUTE (repo root `/home/bhagavan/aura/spire`).

| Obsolete path (absolute) | Now (absolute) |
|---|---|
| `/home/bhagavan/aura/spire/docs/reference/financials_application.md` | `/home/bhagavan/aura/spire/docs/fusion_applications/reference/financials_application.md` (moved `42bbb3d`) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/Spire_Application_Tracking_v.01.xlsx` | `/home/bhagavan/aura/spire/docs/fusion_applications/tracking/Spire_Application_Tracking_v.01.xlsx` (`dc117ea`) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/procedure/ADDING_A_FUSION_MODULE.md` | deleted `dc117ea` → `/home/bhagavan/aura/spire/docs/fusion_applications/procedure/ADDING_A_FUSION_APPLICATION.md` |
| `/home/bhagavan/aura/spire/docs/fusion_applications/investigations/FINANCIALS_BUG_LEDGER.md` | `/home/bhagavan/aura/spire/docs/fusion_applications/procedure/FINANCIALS_BUG_LEDGER.md` (`90763bc`) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/investigations/REPEAT_FIX_POC.md` | `/home/bhagavan/aura/spire/docs/fusion_applications/procedure/REPEAT_FIX_POC.md` (`90763bc`) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/handoffs/09_…` … `44_…` | `/home/bhagavan/aura/spire/docs/fusion_applications/handoffs/temp/…` (`0b7f1a2`) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/handoffs/08_Financials-AdvancedCollections.md` | deleted `0b7f1a2` |
| `/home/bhagavan/aura/spire/docs/fusion_applications/handoffs/07_Financials-PaymentsModule.md` | deleted `52d17a1` |
| `/home/bhagavan/aura/spire/docs/plan/sme_prompts_status/ENTITY_STATUS.csv` and `/home/bhagavan/aura/spire/docs/plan/sme_prompts_status/ENTITY_STATUS.md` | retired 2026-12-11; `/home/bhagavan/aura/spire/docs/Fusion_Entity_Generatiion/Spire_Entity_Tracking_v.01.xlsx` is the table of record |
| `/home/bhagavan/aura/spire/docs/plan/module-support/` | unmerged, branch `ModuleSupport-Roadmap` only |
| `/home/bhagavan/aura/spire/docs/design/FEATURES.md` | referenced by many docs, never existed |
| `/home/bhagavan/aura/spire/scripts/fusion_entity_map/build_entity_tracker.py` | deleted PR #326 |
| `/home/bhagavan/aura/spire/scripts/fusion_entity_map/build_entity_sheet.py` | deleted PR #326 |
| `/home/bhagavan/aura/spire/scripts/fusion_entity_map/audit_entity_union.py` | deleted PR #326 |
| `/home/bhagavan/aura/spire/docs/Fusion_Entity_Generatiion/archive/merge_spire_tracking.py` | deleted PR #326 |
| `/home/bhagavan/aura/spire/temp/generate_entity_status.py` | deleted (dir is gitignored) |

Still present but superseded (absolute):
`/home/bhagavan/aura/spire/docs/plan/sme_prompts_status/ENTITY_STATUS_V2.csv`,
`/home/bhagavan/aura/spire/docs/plan/sme_prompts_status/ENTITY_UNIVERSE.csv`,
`/home/bhagavan/aura/spire/docs/plan/sme_prompts_status/ENTITY_MASTER.csv`,
`/home/bhagavan/aura/spire/context_bundles.yaml` (the bundle manifest guard
`/home/bhagavan/aura/spire/tests/test_bundle_manifest.py` is gone).

---

## 7. Caveats to carry with the data

- **Pod data is dev37** (tenant `fa-esll-dev37`), read 2026-12-17 … 2026-12-21.
  Row counts and attribute lists drift; re-probe before quoting a number.
- **The full-pod `/latest/describe` catalogue is truncated server-side** at
  14,452,249 bytes and is not proof of absence for any resource.
- **REST applies data security, SQL does not** — several collections are empty to
  the integration user while the backing table holds rows.
- **`soap_operations.json` is empty** (0 pages fetched).
- **Oracle doc release is 26D**; the URLs are pinned to `26d/`, so a newer release
  needs a re-scrape, not a patch.
