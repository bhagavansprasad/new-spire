# Financials for the Americas — dossier (Window 11, module 4)

**Application:** Financials · **Chapter 12** (`12 Financials for the
Americas`) · **Workbook row 12**, S.No 11 · **Module key**
`financialsfortheamericas` (NEW, Step 5) · **Group** E (Localizations & shared
extensions).

**Release:** 26D · **Books:** `oedmf` G59650-01 · `farfa` G57900-01 · `oeswf`
G59658-01 · **Fetched:** 2026-12-21 (dev37).

**Verdict class: DICTIONARY-ONLY — NO LISTABLE REST COLLECTION.** 90 objects,
0 Americas roots in the 26D farfa index, no entity built.

## 1. Dictionary (oedmf chapter 12 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `12 Financials for the Americas` | **65 tables + 25 views = 90 objects** (TOC `oedmf/toc.htm`, fetched 2026-12-21) |
| pod `ALL_OBJECTS` (chapter-12 objects) | 90 objects, **all expose as VIEW** in the `FUSION` schema — `evidence/w12_amer_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-12 objects) | **4,070 columns** — `evidence/w12_amer_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 90 objects / **4,070 columns** (0 documented columns absent from the pod) |
| foreign keys | **96** (77 with a parent outside the dictionary; 77 with no derived parent column match) |
| indexes | **109** |

The object families (self-descriptions from the oedmf pages):

- **Brazil AP — `JL_BR_AP_*` (13, 10 tables + 3 views):** bank collection
  documents and details (`JL_BR_AP_COLLECTION_DOCS_ALL`,
  `JL_BR_AP_COLL_DOCS_DET_ALL`, view `JL_BR_AP_COLLECTION_DOCS_V`),
  collection interface rows and errors (`JL_BR_AP_INT_COLLECT_ALL`,
  `JL_BR_AP_INT_COLLECT_EXT_ALL`, `JL_BR_AP_COLLECT_EXT_ERRORS`,
  `JL_BR_AP_INT_COLLECTION_TMP`, view `JL_BR_AP_INT_COLLECT_EXT_V`), bank
  returns (`JL_BR_AP_BANK_RETURNS_ALL`, `JL_BR_AP_INT_BANK_RETURNS`),
  consolidated invoices (`JL_BR_AP_CONSOLID_INVOICES_ALL`, view `_V`),
  `JL_BR_AP_OPERATIONS` (operations fiscal codes),
  `JL_BR_AP_PAYMENT_SCHEDULES_GT`, `JL_BR_AP_INVOICES_SHIP_V`,
  `JL_BR_AP_SICI_INVOICES_V` / `_TN_V`.
- **Brazil AR — `JL_BR_AR_*` (39 tables + 17 views):** collection documents
  and batches (`JL_BR_AR_COLLECTION_DOCS_ALL`, `JL_BR_AR_COLL_BATCHES_ALL`,
  `JL_BR_AR_COLL_DOCS_DET_ALL`, `JL_BR_AR_COLL_DOCS_DET_WHT_ALL` +
  `JL_BR_AR_BORDEROS_ALL`, `JL_BR_AR_MC_OCC_DOCS`,
  `JL_BR_AR_OCCURRENCE_DOCS_ALL`, `JL_BR_AR_COLL_OCC_DOCS_H_V` and the
  `*_V` views), bank instructions and occurrences
  (`JL_BR_AR_BANK_INSTRUCTIONS`, `_`, `JL_BR_AR_BANK_OCCURRENCES`),
  bank returns and return interfaces (`JL_BR_AR_BANK_RETURNS_ALL`,
  `JL_BR_AR_RET_INTERFACE_ALL`, `JL_BR_AR_RET_INTERFACE_EXT_ALL`,
  `JL_BR_AR_RET_INTERFACE_TMP`, views `_V`), receipt method accounts and
  selection controls (`JL_BR_AR_REC_MET_ACCTS_DTL_ALL`,
  `JL_BR_AR_REC_MET_ACCTS_EXT_ALL` + views, `JL_BR_AR_SELECT_ACCOUNTS_ALL`
  + view, `JL_BR_AR_SELECT_CONTROLS_ALL`, `_` + view),
  `JL_BR_AR_COMP_INV_ALL` (complementary invoices),
  `JL_BR_AR_CUST_INT_ERR`, `JL_BR_AR_DISTRIBUTNS_ALL`,
  `JL_BR_AR_PAY_SCHED_AUX`, `JL_BR_AR_POSTING_TMP`,
  `JL_BR_AR_REMIT_BORDEROS_ALL`, `JL_BR_AR_REMIT_COLL_BAT_ALL`.
- **Brazil general — `JL_BR_*` (13 tables):** `JL_BR_CINFOS_BOOKS`,
  `JL_BR_EILOG` (audit trail), `JL_BR_GL_LEGAL_REP` (ledger book),
  `JL_BR_INTERFACE_LINES_EXTS`, `JL_BR_INV_API_TRX_LINES_T`,
  `JL_BR_LOCAL_HOLIDAY_DATES` (x2), `JL_BR_LOCAL_HOLIDAY_SETS` (x2) and the
  SPED family (`JL_BR_SPED_ACCT_CONFIGS_F`, `JL_BR_SPED_EXTR_DATA_H` / `_T`,
  `JL_BR_SPED_EXTR_MSGS`, `JL_BR_SPED_EXTR_PARAM` / `_PARAMS`,
  `JL_BR_SPED_LEGAL_STATUS_F`, `JL_BR_SPED_PARTIC_CODES`,
  `JL_BR_SPED_PARTIC_REL`, `JL_BR_SPED_PRCPNT_CODES`,
  `JL_BR_SPED_PRCPNT_REGTRNS`, `JL_BR_SPED_PRCPNT_RELATIONS_F`).
- **Argentina / Chile / Mexico / extensions — (10 tables):**
  `JL_AR_AP_WHT_CERTIFICATES_ALL`, `JL_CL_AP_WHT_CERTIFICATES_ALL`,
  `JL_MX_JE_LINES_T`, `JL_MX_JE_LINE_DETAILS_T`,
  `JL_HDR_FISCAL_ATTRBS_EXT`, `JL_LINES_FISCAL_ATTRBS_EXT`,
  `JL_ZZ_ACCOUNT_QUALIFIERS`.

The 25 views are all `JL_BR_AP_*_V` / `JL_BR_AR_*_V` reporting views over the
tables above.

## 2. REST surface (farfa 26D + live probe)

**The 26D farfa index publishes 0 Americas roots** — 0 of the 728 index
resources carry an Americas root (`scripts/scrape_farfa_resources.py --module
"Financials for the Americas"`, `MODULE_ROOT_SETS` authored empty,
`counts_by_module["Financials for the Americas"] = 0`).

Live probe (`evidence/w12_amer_probe.json`, 2026-12-21):

| candidate | `/describe` |
|---|---|
| `jlBrApBankReturns` | HTTP 404 |
| `jlArApWhtCertificates` | HTTP 404 |
| `localizationAmericas` | HTTP 404 |

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Financials for the Americas"` -> **0
pages, 0 services, 0 SDOs** (`evidence/w12_amer_soap.json`).

## 4. Demand baseline

`reports.json` (342 rows, 9 product families) publishes **no Americas report
layout** (0 rows match). One demand-family row records that measured absence
(`Financials for the Americas (no published report layout)`, GAP). The demand
baseline is the chapter-12 object list (90 objects).

## 5. Route map and gate

`scripts/sql/modules/financials/financialsfortheamericas_routes.sql` — **90
route rows** (90 object-level, all `NONE`, 0 column-level) plus 1 demand
family (GAP).

`gate_demand_coverage.py --application Financials --module "Financials for the
Americas"`: **GATE PASSED** — 90 objects, 90 route rows (all NONE), 4,070
columns with 0 reachable, 1 demand family (GAP, recorded reason).

## 6. What was built

| Layer | File |
|---|---|
| Step 5 | `context_assembly.py`, `router.py` (both lists + caution, count word **thirty-four**), `kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py`, `tests/test_router.py` |
| Dictionary | `scripts/sql/modules/financials/financialsfortheamericas.sql` (90 objects / 4,070 columns / 96 FK / 109 indexes) |
| Routes | `scripts/sql/modules/financials/financialsfortheamericas_routes.sql` (90 rows, 1 demand family) |
| Parser | `nl_parser/context/financialsfortheamericas/b_financialsfortheamericas.sysprompt`, `order.manifest`, block count 138 -> **139** |
| Corpus | `scripts/gen_financialsfortheamericas_corpus.py` (45 refusal EXPECT lines, 11 depth prompts) |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` slices 12 / 21 / 10 -> totals **252 / 444 / 210** |
| Golden | `tests/golden/intents/financialsfortheamericas.json` |
| Tests | `tests/test_financialsfortheamericas_module.py`, `tests/test_parser_financialsfortheamericas_vocabulary.py` |
| Workbook | row 12 — Group `E`, Prompts_Path `financials`, In_SPIRE `Yes`, 43 / 43 / 0 / 0, Supported `YES` |

## 7. Open questions / to confirm on pod

- Whether any role exposes a localization REST root for these objects is
  unmeasured: the published 26D farfa index names none.
- The 96 foreign keys come from the oedmf Foreign Keys sections; 77 have a
  parent outside the chapter dictionary and are recorded `parent_in_dict='N'`.
