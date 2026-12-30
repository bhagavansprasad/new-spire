# Financials for Asia/Pacific — dossier (Window 11, module 1)

**Application:** Financials · **Chapter 9** (`9 Financials for Asia/Pacific`) ·
**Workbook row 9**, S.No 8 · **Module key** `financialsforasiapacific` (NEW,
Step 5) · **Group** E (Localizations & shared extensions).

**Release:** 26D · **Books:** `oedmf` G59650-01 (Tables and Views for
Financials) · `farfa` G57900-01 (REST API for Financials) · `oeswf` G59658-01
(SOAP Web Services for Financials) · **Fetched:** 2026-12-21 (dev37).

**Verdict class: DICTIONARY-ONLY — NO LISTABLE REST COLLECTION.** The chapter
has 60 objects and the 26D farfa index publishes 0 Asia/Pacific roots; no
entity is built (the brief forbids inventing one). Every question about the
module is answered by a refusal that names the measured reason; the module's
prompt set is the Step 27 tier slice (12 / 21 / 10) plus the refusal corpus.

## 1. Dictionary (oedmf chapter 9 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `9 Financials for Asia/Pacific` | **55 tables + 5 views = 60 objects** (TOC `oedmf/toc.htm`, fetched 2026-12-21) |
| pod `ALL_OBJECTS` (chapter-9 objects) | 60 objects, **all expose as VIEW** in the `FUSION` schema — `evidence/w12_apac_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-9 objects) | **1,951 columns** — `evidence/w12_apac_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 60 objects / **1,951 columns** (0 documented columns absent from the pod) |
| foreign keys | **13** (1 parent outside the dictionary; 1 with no derived parent column match) |
| indexes | **69** |

The object families (self-descriptions from the oedmf pages):

- **Australia — `JA_AU_*` (4):** `JA_AU_EARNING_TRANSACTIONS` (FIC earning
  transactions), `JA_AU_IC_INVOICES`, `JA_AU_IC_JOURNALS`,
  `JA_AU_PAY_TRANSACTIONS` (FIC invoices / journals / payments).
- **China — `JA_CN_*` (53):** account balances and structures
  (`JA_CN_ACCOUNT_BALANCES`, `_GT`, `_V`, `JA_CN_ACCOUNT_STRUCTURES`,
  `JA_CN_CODE_COMBINATION_V`, `JA_CN_COA_V`, `JA_CN_ACC_BAL_POST_GT`,
  `JA_CN_ACCOUNT_CHILD_GT`); golden-tax transactions and discrepancy
  (`JA_CN_TRX_HEADERS_ALL`, `JA_CN_TRX_LINES_ALL`, `JA_CN_DIFF_HEADERS_GT`,
  `JA_CN_DIFF_LINES_GT`, `JA_CN_DIFF_SUMMARY_GT`, `JA_CN_CHILD_CONSOL_GT`,
  `JA_CN_PARENT_CONSOL_GT`, `JA_CN_GL_JOURNAL_GT`); journals and vouchers
  (`JA_CN_JOURNAL_LINES`, `_GT`, `_REQ`, `JA_CN_JOURNALS_OF_PERIOD`,
  `JA_CN_VOUCHER_NUMBERS`, `JA_CN_VOUCHER_NUM_LEVELS`); VAT invoice families
  (`JA_CN_VAT_HEADERS_ALL`, `JA_CN_VAT_LINES_ALL`, `JA_CN_VAT_INV_HEADERS_V`,
  `JA_CN_VAT_PARAM`, `JA_CN_VAT_TAX_TYPES`, `JA_CN_VAT_LIMITS`,
  `JA_CN_VAT_DFF_ASSIGNMENTS`, `JA_CN_VAT_MAPPING_GT`); transfer rules and
  mappings (`JA_CN_RULE_HEADERS`, `JA_CN_RULE_TRX_TYPES`, `JA_CN_RULE_DFFS`,
  `JA_CN_TRANS_MAPPING`, `_GT`, `JA_CN_TRANSFER_RPT`, `JA_CN_TRXIMP_RPT`);
  export and SLA (`JA_CN_EXPORT_OUTPUTS`, `JA_CN_EXPORT_XML_TAGS`,
  `JA_CN_FA_CATEGORY_GT`, `JA_CN_SLA_COMMON_GT`, `JA_CN_SLA_DETAILS_GT`,
  `JA_CN_SUBSIDIARIES_GT`, `JA_CN_LEDGER_LE_BSV_GT`, `JA_CN_SUB_ACC_SOURCES`,
  `JA_CN_SUB_ACC_MAPPINGS`, `JA_CN_SYSTEM_PARAMETERS`,
  `JA_CN_MISC_PARAM_ALL`, `JA_CN_METHOD_ASSIGNMENTS`, `JA_CN_CFS_ASSIGN_SUPS`,
  `JA_CN_IMPORT_RPT`, `JA_CN_FD_DFF_ASSIGNMENTS`, `JA_CN_ACC_SUBS_V`).
- **India — `JA_IN_*` (2):** `JA_IN_EXPORT_LUT_HEADER`,
  `JA_IN_EXPORT_LUT_DETAIL` (export letter of undertaking).
- **Thailand — `JA_TH_*` (1):** `JA_TH_AP_WHT_CERTIFICATES_ALL` (AP
  withholding certificates).

The five views are `JA_CN_ACCOUNT_BALANCES_V` (63 columns),
`JA_CN_ACC_SUBS_V` (5), `JA_CN_COA_V` (4), `JA_CN_CODE_COMBINATION_V` (34)
and `JA_CN_VAT_INV_HEADERS_V` (38).

## 2. REST surface (farfa 26D + live probe)

**The 26D farfa index publishes 0 Asia/Pacific roots** — 0 of the 728 resource
records in the index carry an Asia/Pacific root (measured by
`scripts/scrape_farfa_resources.py --module "Financials for Asia/Pacific"`,
`MODULE_ROOT_SETS` authored empty, `counts_by_module["Financials for
Asia/Pacific"] = 0`). No group title in the index names Asia/Pacific.

Live probe (`evidence/w12_apac_probe.json`, three candidate names derived from
the chapter objects, 2026-12-21):

| candidate | `/describe` |
|---|---|
| `jaCnJournalsOfPeriod` | HTTP 404 |
| `jaAuEarningTransactions` | HTTP 404 |
| `localizationAsiaPacific` | HTTP 404 |

**Measured gap disclosed (not dropped):** the chapter-9 tables and views have
no readable REST collection on this pod; no entity is built on them.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Financials for Asia/Pacific"` ->
**0 pages, 0 services, 0 SDOs** (`evidence/w12_apac_soap.json`). SOAP is not a
route for this module.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Asia/Pacific
report layout** (0 rows match). One demand-family row records that measured
absence (`Financials for Asia/Pacific (no published report layout)`, GAP) so
the coverage gate is never vacuous. The demand baseline is the chapter-9
object list (60 objects).

## 5. Route map and gate

`scripts/sql/modules/financials/financialsforasiapacific_routes.sql` — **60
route rows** (60 object-level, all `NONE`, 0 column-level) plus 1 demand
family (GAP). Every NONE reason names the measured facts (0 rest roots, 0 SOAP
pages, the 3 `/describe` 404 probes).

`gate_demand_coverage.py --application Financials --module "Financials for
Asia/Pacific"`: **GATE PASSED** — 60 objects, 60 route rows (all NONE), 1,951
columns with 0 reachable, 1 demand family (GAP, recorded reason).

## 6. What was built

| Layer | File |
|---|---|
| Step 5 | `context_assembly.py`, `router.py` (both lists + caution, count word **thirty-one**), `kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py` (KNOWN_MODULES + `MODULE_MENU_NOTES`), `tests/test_router.py` |
| Dictionary | `scripts/sql/modules/financials/financialsforasiapacific.sql` (60 objects / 1,951 columns / 13 FK / 69 indexes) |
| Routes | `scripts/sql/modules/financials/financialsforasiapacific_routes.sql` (60 rows, 1 demand family); `scripts/sql/gen_module_route_kg.py` `W11_LOCALIZATION_MODULES` block |
| Parser | `nl_parser/context/financialsforasiapacific/b_financialsforasiapacific.sysprompt`, `order.manifest`, block count 135 -> **136** |
| Corpus | `scripts/gen_financialsforasiapacific_corpus.py` (45 refusal EXPECT lines, 11 depth prompts); `prompts/financials/apac/` |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` slices 12 / 21 / 10 -> totals **216 / 381 / 180** |
| Golden | `tests/golden/intents/financialsforasiapacific.json` (recorded from the live matrix; replays with no LLM call) |
| Tests | `tests/test_financialsforasiapacific_module.py`, `tests/test_parser_financialsforasiapacific_vocabulary.py` |
| Workbook | row 9 — Group `E`, Prompts_Path `financials`, In_SPIRE `Yes`, 43 / 43 / 0 / 0, Supported `YES` |

**Empty implementation (user ruling 2026-12-21):** no entity, no shelf, no
MCP wrapper, no synthesis registration — the module's own prompt set is what
the window owes it.

## 7. Open questions / to confirm on pod

- Whether any role on a customer instance exposes a localization REST root for
  these objects is unmeasured: the published 26D farfa index names none, so no
  REST route exists to probe beyond the three candidate `/describe` 404s.
- The 13 foreign keys come from the oedmf Foreign Keys sections (the pod
  exposes no FK metadata for the JA_* objects); the one parent outside the
  dictionary is recorded as `parent_in_dict = 'N'`.
