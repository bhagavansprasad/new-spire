# Financials for EMEA — dossier (Window 11, module 2)

**Application:** Financials · **Chapter 10** (`10 Financials for EMEA`) ·
**Workbook row 10**, S.No 9 · **Module key** `financialsforemea` (NEW, Step 5)
· **Group** E (Localizations & shared extensions).

**Release:** 26D · **Books:** `oedmf` G59650-01 · `farfa` G57900-01 · `oeswf`
G59658-01 · **Fetched:** 2026-12-21 (dev37).

**Verdict class: DICTIONARY-ONLY — NO LISTABLE REST COLLECTION.** 41 objects,
0 EMEA roots in the 26D farfa index, no entity built. Every question about the
module is answered by a refusal naming the measured reason; the module's
prompt set is the Step 27 tier slice (12 / 21 / 10) plus the refusal corpus.

## 1. Dictionary (oedmf chapter 10 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `10 Financials for EMEA` | **36 tables + 5 views = 41 objects** (TOC `oedmf/toc.htm`, fetched 2026-12-21) |
| pod `ALL_OBJECTS` (chapter-10 objects) | 41 objects, **all expose as VIEW** in the `FUSION` schema — `evidence/w12_emea_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-10 objects) | **1,503 columns** — `evidence/w12_emea_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 41 objects / **1,503 columns** (0 documented columns absent from the pod) |
| foreign keys | **25** (14 with a parent outside the dictionary; 14 with no derived parent column match) |
| indexes | **64** |

The object families (self-descriptions from the oedmf pages):

- **Germany — `JE_DE_*` (1):** `JE_DE_Z5A_REPORT_GT` (temporary Z5a report
  table, Oracle internal use).
- **Spain — `JE_ES_*` (1):** `JE_ES_MODELO_190_ALL` (Spanish withholding
  tax / Modelo 190 processing).
- **France — `JE_FR_DAS2_*` (5):** `JE_FR_DAS2_DETAILS_T`,
  `JE_FR_DAS2_ETB_HEADERS_T` (establishment headers),
  `JE_FR_DAS2_LE_ETB_SUMM_T`, `JE_FR_DAS2_LE_HEADERS_T` (legal entity
  headers), `JE_FR_DAS2_VEN_SUMMARY_T` (vendor summary).
- **Greece — `JE_GR_*` (5):** `JE_GR_CUTOFF_RULES`, `JE_GR_TRNOVR_RULES`
  (turnover exemption rule sets), `JE_GR_TRNOVR_RULE_LINES`,
  `JE_GR_JE_HEADER_SEQUENCE` (Greek accounting sequence per journal entry),
  `JE_GR_AR_AP_TRNOVR_ITF` (no longer used by any current solution).
- **Hungary — `JE_HU_*` (1):** `JE_HU_BALANCES_REPORT` (asset movement
  information).
- **Italy — `JE_IT_*` (5, 2 tables + 3 views):** `JE_IT_INVOICES_E_LISTING`,
  `JE_IT_TP_DECLARATION` (third-party declaration), with views
  `JE_IT_ELIST_NATURE_OF_VAT_V`, `JE_IT_TP_DECL_TYPE_V`,
  `JE_IT_TP_REP_GROUPS_V`.
- **Portugal — `JE_PT_*` (2):** `JE_PT_SAFT_ACCOUNTS`, `JE_PT_SAFT_GL_DATA`.
- **Russia — `JE_RU_*` (2 views):** `JE_RU_FA_ASSET_LE_V`,
  `JE_RU_FA_EMPLOYEE_V`.
- **Netting — `JE_NET_*` (10):** `JE_NET_AGREEMENTS`,
  `JE_NET_AGREEMENTS_INT`, `JE_NET_AP_INVS`, `JE_NET_AP_INV_TYPES`,
  `JE_NET_AR_TRX_TYPES`, `JE_NET_AR_TXNS`, `JE_NET_BATCHES`,
  `JE_NET_CUSTOMERS`, `JE_NET_INV_PAY_GROUPS`, `JE_NET_SUPPLIERS`.
- **Other — (2):** `JE_PCD_HISTORY` (commercial document print history),
  `JE_ZZ_VAT_REP_TRX_T` (VAT reporting transaction temp table).
- **Journal allocation — `JG_ZZ_TA_*` / `JG_ZZ_*` (7):**
  `JG_ZZ_TA_RULE_SETS`, `JG_ZZ_TA_RULE_LINES`, `JG_ZZ_TA_ACCOUNT_RANGES`,
  `JG_ZZ_TA_CC_RANGES`, `JG_ZZ_TA_ALLOCATED_LINES`, `JG_ZZ_FA_REG_ITF`,
  `JG_ZZ_GL_ACCT_HIER_GT`.

## 2. REST surface (farfa 26D + live probe)

**The 26D farfa index publishes 0 EMEA roots** — 0 of the 728 index resources
carry an EMEA root (`scripts/scrape_farfa_resources.py --module "Financials
for EMEA"`, `MODULE_ROOT_SETS` authored empty, `counts_by_module["Financials
for EMEA"] = 0`). No index group title names EMEA.

Live probe (`evidence/w12_emea_probe.json`, 2026-12-21):

| candidate | `/describe` |
|---|---|
| `jeDeZ5aReport` | HTTP 404 |
| `jeNetAgreements` | HTTP 404 |
| `localizationEmea` | HTTP 404 |

**Measured gap disclosed (not dropped):** the chapter-10 tables and views have
no readable REST collection on this pod; no entity is built on them.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Financials for EMEA"` -> **0 pages, 0
services, 0 SDOs** (`evidence/w12_emea_soap.json`). SOAP is not a route.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families) publishes **no EMEA report
layout** (0 rows match). One demand-family row records that measured absence
(`Financials for EMEA (no published report layout)`, GAP). The demand baseline
is the chapter-10 object list (41 objects).

## 5. Route map and gate

`scripts/sql/modules/financials/financialsforemea_routes.sql` — **41 route
rows** (41 object-level, all `NONE`, 0 column-level) plus 1 demand family
(GAP).

`gate_demand_coverage.py --application Financials --module "Financials for
EMEA"`: **GATE PASSED** — 41 objects, 41 route rows (all NONE), 1,503 columns
with 0 reachable, 1 demand family (GAP, recorded reason).

## 6. What was built

| Layer | File |
|---|---|
| Step 5 | `context_assembly.py`, `router.py` (both lists + caution, count word **thirty-two**), `kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py` (KNOWN_MODULES + `MODULE_MENU_NOTES`), `tests/test_router.py` |
| Dictionary | `scripts/sql/modules/financials/financialsforemea.sql` (41 objects / 1,503 columns / 25 FK / 64 indexes) |
| Routes | `scripts/sql/modules/financials/financialsforemea_routes.sql` (41 rows, 1 demand family) |
| Parser | `nl_parser/context/financialsforemea/b_financialsforemea.sysprompt`, `order.manifest`, block count 136 -> **137** |
| Corpus | `scripts/gen_financialsforemea_corpus.py` (45 refusal EXPECT lines, 11 depth prompts) |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` slices 12 / 21 / 10 -> totals **228 / 402 / 190** |
| Golden | `tests/golden/intents/financialsforemea.json` |
| Tests | `tests/test_financialsforemea_module.py`, `tests/test_parser_financialsforemea_vocabulary.py` |
| Workbook | row 10 — Group `E`, Prompts_Path `financials`, In_SPIRE `Yes`, 43 / 43 / 0 / 0, Supported `YES` |

## 7. Open questions / to confirm on pod

- Whether any role exposes a localization REST root for these objects is
  unmeasured: the published 26D farfa index names none.
- The 25 foreign keys come from the oedmf Foreign Keys sections; 14 have a
  parent outside the chapter dictionary and are recorded `parent_in_dict='N'`.
