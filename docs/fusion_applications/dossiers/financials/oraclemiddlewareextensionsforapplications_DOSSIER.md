# Oracle Middleware Extensions for Applications — dossier (Window 11, module 5)

**Application:** Financials · **Chapter 17** (`17 Oracle Middleware Extensions
for Applications`) · **Workbook row 17**, S.No 16 · **Module key**
`oraclemiddlewareextensionsforapplications` (NEW, Step 5) · **Group** E
(Localizations & shared extensions).

**Release:** 26D · **Books:** `oedmf` G59650-01 · `farfa` G57900-01 · `oeswf`
G59658-01 · **Fetched:** 2026-12-21 (dev37).

**Verdict class: DICTIONARY-ONLY, 0 TABLES / 98 SHARED VIEWS — NO LISTABLE
REST COLLECTION.** The 98 views are shared FND / ZX / JE views over tables
other modules already own; no second entity is added (the F-171
no-duplication rule), and no entity is built from 0 tables.

**Workbook row warning (brief §5):** the workbook carries a second,
same-named module row for **SCM / Supply Chain Planning** (row 56, 0 tables /
3 views). Only **row 17** is edited.

## 1. Dictionary (oedmf chapter 17 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `17 Oracle Middleware Extensions for Applications` | **0 tables + 98 views = 98 objects** (TOC `oedmf/toc.htm`, fetched 2026-12-21) |
| pod `ALL_OBJECTS` (chapter-17 objects) | 98 objects, **all expose as VIEW** in the `FUSION` schema — `evidence/w12_mwet_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-17 objects) | **5,790 columns** — `evidence/w12_mwet_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 98 objects / **5,790 columns** (0 documented columns absent from the pod) |
| foreign keys | **0** |
| indexes | **0** |

Six oedmf pages publish concatenated column cells (the same page defect the
Window 04 Cash Management and Window 10 U.S. Federal modules hit):
`ZX_MCO_EO_EXEMPTIONS_V`, `ZX_O2C_CALC_TXN_INPUT_V`, `ZX_RATES_VL`,
`ZX_REP_EXTRACT_V`, `ZX_SCO_RATES_B_V`, `ZX_SCO_RATES_V`. Re-scraped with
`--pod-columns-csv docs/fusion_applications/dossiers/financials/pod_columns.csv`
— 0 duplicate column names in the 98 objects.

The view families (all shared views, `ZX_*` 97 + one `JE_*`):

- **Tax calculation and lines — `ZX_LINES_V` (316 columns), `ZX_LINES_SUMMARY_V`
  (124), `ZX_DETAIL_TAX_LINES_GT_V` (325), `ZX_DETAIL_TAX_LINES_QUOTE_V` (304),
  `ZX_O2C_CALC_TXN_INPUT_V` (366), `ZX_REC_NREC_DIST_V` (178),
  `ZX_REC_NREC_DIST_QUOTE_V` (169), `ZX_REP_EXTRACT_V` (419).**
- **Rates / regimes / jurisdictions — `ZX_ACCOUNT_RATES_V` (39),
  `ZX_ACCOUNT_RATES_MIG_V` (32), `ZX_RATES_VL` (77), `ZX_REGIMES_B_V` (83),
  `ZX_REGIMES_V` (83), `ZX_REGIMES_VL` (88), `ZX_JURISDICTIONS_VL` (51),
  `ZX_SCO_RATES_V` (79), `ZX_SCO_RATES_B_V` (80), `ZX_SCO_INPUT_RATES_V` (18).**
- **Classifications / exemptions / conditions — `ZX_TAX_CLASSIFICATIONS_V` (8),
  `ZX_EXEMPTIONS_V` (16), `ZX_CONDITION_GROUPS_VL` (134),
  `ZX_DETERMINING_FACTORS_VL` (29), `ZX_DET_FACTOR_TEMPL_VL` (22),
  `ZX_EVENT_CLASSES_VL` (9), `ZX_FORMULA_VL` (56),
  `ZX_TAX_CONDITION_ACTIONS_V` (53), `ZX_TAX_CONDITION_LINES_V` (58),
  `ZX_RULES_VL` (40), `ZX_RULES_EVALUATION_V` (26),
  `ZX_SIM_RULE_RESULTS_V` (21), `ZX_STATUS_VL` (44).**
- **MCO / SCO — `ZX_MCO_EO_*` (6 views), `ZX_MCO_LV_*` (5),
  `ZX_MCO_CHECK_ACCESS_V`, `ZX_SCO_RULES_B_V`, `ZX_SCO_STATUS_B_V`,
  `ZX_SCO_STATUS_V`, `ZX_SCO_TAXES_B_V`, `ZX_SCO_TAXES_V`.**
- **Accounts / parties / reporting — `ZX_INPUT_ACCOUNTS_V` (34),
  `ZX_OUTPUT_ACCOUNTS_V` (21), `ZX_INPUT_CLASSIFICATIONS_V` (9),
  `ZX_OUTPUT_CLASSIFICATIONS_V` (9), `ZX_FIRST_PARTY_ORGANIZATIONS_V` (10),
  `ZX_FIRST_PARTY_ORGS_ALL_V` (18), `ZX_FIRST_PARTY_ORGS_MOAC_V` (13),
  `ZX_REPORTING_CODES_VL` (23), `ZX_REPORTING_TYPES_VL` (31),
  `ZX_WHT_FIRST_PTY_ORG_V` (10), `ZX_WHT_TAX_CLASSIFICATION_V` (10),
  `ZX_TAXES_VL` (139), `ZX_TRANSACTIONS_V` (96),
  `ZX_TRANSACTION_LINES_V` (208), `ZX_PARAMETERS_VL` (14),
  `ZX_PRODUCT_TYPES_V` (2) / `_DEF_V` (4), `ZX_RECOVERY_TYPES_VL` (35),
  `ZX_TRADE_RECEIPTS_LINES_V` (37), `ZX_SHIPMENT_TAX_LINES_V` (17) /
  `ZX_SHIPMENT_NONRPT_TXLNS_V` (17), `ZX_PAYABLES_*` input views.
- **Shared JE view — `JE_IT_EXEMPT_LETTERS_UI_V` (12).**

## 2. REST surface (farfa 26D + live probe)

**The 26D farfa index publishes 0 Middleware Extensions roots** — 0 of the 728
index resources (`scripts/scrape_farfa_resources.py --module "Oracle
Middleware Extensions for Applications"`, `MODULE_ROOT_SETS` authored empty).

Live probe (`evidence/w12_mwet_probe.json`, 2026-12-21):

| candidate | `/describe` |
|---|---|
| `zxAccountRates` | HTTP 404 |
| `zxApDefTaxExtract` | HTTP 404 |
| `oracleMiddlewareExtensions` | HTTP 404 |

**No second entity (F-171 shape):** chapter 17's 98 views are shared FND / ZX
/ JE views over tables other modules already own (the Tax, Payables and
Receivables entities read those tables), so even a measured root would not
justify a duplicate entity — the brief's explicit warning.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Oracle Middleware Extensions for
Applications"` -> **0 pages, 0 services, 0 SDOs**
(`evidence/w12_mwet_soap.json`).

## 4. Demand baseline

`reports.json` (342 rows, 9 product families) publishes **no Middleware
Extensions report layout** (0 rows match). One demand-family row records that
measured absence (`Oracle Middleware Extensions for Applications (no published
report layout)`, GAP). The demand baseline is the chapter-17 object list (98
views).

## 5. Route map and gate

`scripts/sql/modules/financials/oraclemiddlewareextensionsforapplications_routes.sql`
— **98 route rows** (98 object-level, all `NONE`, 0 column-level) plus 1
demand family (GAP). Every NONE reason names the 0-rest-roots / 0-SOAP facts
and the 0-table / 98-shared-views shape.

`gate_demand_coverage.py --application Financials --module "Oracle Middleware
Extensions for Applications"`: **GATE PASSED** — 98 objects, 98 route rows
(all NONE), 5,790 columns with 0 reachable, 1 demand family (GAP, recorded
reason).

## 6. What was built

| Layer | File |
|---|---|
| Step 5 | `context_assembly.py`, `router.py` (both lists + caution, count word **thirty-five**), `kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py`, `tests/test_router.py` |
| Dictionary | `scripts/sql/modules/financials/oraclemiddlewareextensionsforapplications.sql` (98 objects, all VIEW / 5,790 columns / 0 FK / 0 indexes) |
| Routes | `scripts/sql/modules/financials/oraclemiddlewareextensionsforapplications_routes.sql` (98 rows, 1 demand family) |
| Parser | `nl_parser/context/oraclemiddlewareextensionsforapplications/b_oraclemiddlewareextensionsforapplications.sysprompt`, `order.manifest`, block count 139 -> **140** |
| Corpus | `scripts/gen_oraclemiddlewareextensionsforapplications_corpus.py` (44 refusal EXPECT lines, 11 depth prompts) |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` slices 12 / 21 / 10 -> totals **264 / 465 / 220** |
| Golden | `tests/golden/intents/oraclemiddlewareextensionsforapplications.json` |
| Tests | `tests/test_oraclemiddlewareextensionsforapplications_module.py`, `tests/test_parser_oraclemiddlewareextensionsforapplications_vocabulary.py` |
| Workbook | **row 17** (not row 56) — Group `E`, Prompts_Path `financials`, In_SPIRE `Yes`, 43 / 43 / 0 / 0, Supported `YES` |

## 7. Open questions / to confirm on pod

- Chapter 17 publishes **0 tables**: the 98 documented objects are all views.
  A question about any of them has no listable REST collection on the pod and
  no owning entity of its own; the shared tables are already owned by the Tax
  / Payables / Receivables modules.
- Whether any role exposes a middleware-extension REST root is unmeasured: the
  published 26D farfa index names none.
