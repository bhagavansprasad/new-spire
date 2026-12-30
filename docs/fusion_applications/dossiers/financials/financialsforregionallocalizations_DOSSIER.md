# Financials for Regional Localizations — dossier (Window 11, module 3)

**Application:** Financials · **Chapter 11** (`11 Financials for Regional
Localizations`) · **Workbook row 11**, S.No 10 · **Module key**
`financialsforregionallocalizations` (NEW, Step 5) · **Group** E
(Localizations & shared extensions).

**Release:** 26D · **Books:** `oedmf` G59650-01 · `farfa` G57900-01 · `oeswf`
G59658-01 · **Fetched:** 2026-12-21 (dev37).

**Verdict class: DICTIONARY-ONLY — ONE PUBLISHED ROOT, VISIBLE-0 (0 rows).**
52 objects, one farfa root (`localizationDocumentSequenceDerivations`) that
answers HTTP 200 with `totalResults` 0, no populated filter found, so no
entity is built (the brief's rule: build an entity only when a populated
collection is found).

## 1. Dictionary (oedmf chapter 11 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `11 Financials for Regional Localizations` | **50 tables + 2 views = 52 objects** (TOC `oedmf/toc.htm`, fetched 2026-12-21) |
| pod `ALL_OBJECTS` (chapter-11 objects) | 52 objects, **all expose as VIEW** in the `FUSION` schema — `evidence/w12_regloc_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-11 objects) | **3,284 columns** — `evidence/w12_regloc_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 52 objects / **3,284 columns** (0 documented columns absent from the pod) |
| foreign keys | **1** (0 with a parent outside the dictionary) |
| indexes | **123** |

One oedmf page defect was found and fixed during the scrape:
`JG_FSCL_DOC_SERIES_VL` publishes its `ATTRIBUTE_*` columns as one
concatenated row, so the naive parse produced a repeated `ATTRIBUTE_` column
name. Re-scraped with `--pod-columns-csv` — 0 duplicate column names.

The object families (self-descriptions from the oedmf pages):

- **Fiscal document — `JG_FSCL_*` (36):** types and groups
  (`JG_FSCL_DOC_TYPES`, `_`, `JG_FSCL_DOC_GROUPS`); series and sequences
  (`JG_FSCL_DOC_SERIES_B`, `_`, `JG_FSCL_DOC_SERIES_TL`,
  `JG_FSCL_DOC_SERIES_VL`, `JG_FSCL_DOC_SEQUENCES_F`); headers, lines and
  line details (`JG_FSCL_DOC_HDRS_ALL`, `JG_FSCL_DOC_LINES_ALL`,
  `JG_FSCL_DOC_LINE_DTLS_ALL`, `JG_FSCL_DOC_RELATIONS_ALL`,
  `JG_CST_FSCL_DOC_RELATIONS_V`); time and generation controls
  (`JG_FSCL_DOC_TIME_CONTROLS_F`, `JG_FSCL_DOC_GEN_CNTRLS_ALL_F`,
  `JG_FSCL_DOC_GEN_ERRORS_ALL`, `JG_FSCL_DOC_LEGAL_MSGS`,
  `JG_FSCL_ATTRB_DEF_TMPL_F`); the attribute extension and interface pairs
  (`JG_FSCL_HDRS_ATRB_EXT_ALL` / `_INT`, `JG_FSCL_HDR_DTLS_ATRB_EXT_ALL` /
  `_INT`, `JG_FSCL_LINES_ATRB_EXT_ALL` / `_INT`,
  `JG_FSCL_LN_DTLS_ATRB_EXT_ALL` / `_INT`, `JG_FSCL_ATRB_INT_ERRORS`,
  `_ALL_GT`); the tax families (`JG_FSCL_TAX_LINES_ALL`, `_INT`,
  `JG_FSCL_TAX_LINE_DTLS_GT`, `JG_FSCL_TAX_AUTH_RET_INT`,
  `JG_FSCL_TAX_AUTH_MSG_INT`, `JG_FSCL_TAX_AUTH_TAXES_INT`,
  `JG_FSCL_IMPORT_ERRORS`); the fixed-asset transfer tables
  (`JG_FSCL_DOC_ASSET_CNTRLS_ALL_F`, `JG_FSCL_DOC_ASSET_XFER_ALL_INT`);
  `JG_DOC_SEQ_DERIVATIONS_ALL_F` (document sequence derivations) and
  `JG_DOCUMENT_ACTIONS_INT` (document action events).
- **Regional — (16):** `JG_ES_MODELO_DECL_LINES` (Spanish Modelo
  declarations), `JG_EXG_RATE_DIF` / `JG_EXG_RATE_DIF_LINE` (exchange-rate
  differences), `JG_REPORTING_CONTEXT_T` / `JG_REPORTING_TRANSACTION_T`,
  `JG_SYSTEM_OPTIONS_ALL` / `_`, `JG_TAX_INVOICE_REFERENCES`,
  `JG_TPD_ADJUSTMENTS_INT`, `JG_ZZ_AR_AP_TRNOVR_DECL_HDRS` / `_LINES`
  (turnover declarations), `JG_ZZ_WHT_RECONCILIATION` /
  `JG_ZZ_WHT_RECON_RECEIPTS`.

The two views are `JG_CST_FSCL_DOC_RELATIONS_V` (48 columns) and
`JG_FSCL_DOC_SERIES_VL` (39).

## 2. REST surface (farfa 26D + live probe)

**The 26D farfa index publishes ONE Regional Localizations root** —
`localizationDocumentSequenceDerivations` (group title "Document Sequence
Derivations"; `scripts/scrape_farfa_resources.py --module "Financials for
Regional Localizations"` -> 1 endpoint group, 1 root). All other roots are 0
(0 of the 728 index resources carry a Regional Localizations root).

Live probe (`evidence/w12_regloc_probe.json`, 2026-12-21):

| root | `/describe` | collection GET | verdict |
|---|---|---|---|
| `localizationDocumentSequenceDerivations` | **HTTP 200** (28 attributes, usage `BusinessObject`, PK `DocumentSequenceDerivationId`) | **HTTP 200, `totalResults` 0, 0 items**; `q=DocumentSequenceDerivationId>0` -> 0; `q=BusinessUnitId>0` -> 0 | **VISIBLE-0** |
| `localizationSequences` | HTTP 404 | — | ABSENT |

**The described attributes (28):** `DocumentSequenceDerivationId`,
`BusinessUnitName`, `BusinessUnitId`, `DocumentSequenceContext1..10`,
`DocumentSequenceName`, `PrefixSuffixValue1..5`, `EffectiveStartDate`,
`EffectiveEndDate`, `CreatedBy`, `CreationDate`, `LastUpdatedBy`,
`LastUpdateDate`, `LastUpdateLogin`, `ObjectVersionNumber`,
`ContextDerivationCode`.

**Why no entity is built (measured):** the brief's rule is "build an entity
only if Steps 6-12 find a populated filter". The collection is real and
describes 28 attributes but returns 0 rows for the integration user, and both
queryable-key filters probed (`DocumentSequenceDerivationId>0`,
`BusinessUnitId>0`) also return 0 — a VISIBLE-0 collection with no populated
filter. `/describe` exposes no other listable root. The object for this table
(`JG_DOC_SEQ_DERIVATIONS_ALL_F`) carries the VISIBLE-0 note in its route
reason.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Financials for Regional
Localizations"` -> **0 pages, 0 services, 0 SDOs**
(`evidence/w12_regloc_soap.json`). SOAP is not a route.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families) publishes **no Regional
Localizations report layout** (0 rows match). One demand-family row records
that measured absence (`Financials for Regional Localizations (no published
report layout)`, GAP). The demand baseline is the chapter-11 object list (52
objects).

## 5. Route map and gate

`scripts/sql/modules/financials/financialsforregionallocalizations_routes.sql`
— **52 route rows** (52 object-level, all `NONE`, 0 column-level) plus 1
demand family (GAP). The one VISIBLE-0 root is recorded in every NONE reason
and the sequence-derivation object carries its own extra note.

`gate_demand_coverage.py --application Financials --module "Financials for
Regional Localizations"`: **GATE PASSED** — 52 objects, 52 route rows (all
NONE), 3,284 columns with 0 reachable, 1 demand family (GAP, recorded
reason).

## 6. What was built

| Layer | File |
|---|---|
| Step 5 | `context_assembly.py`, `router.py` (both lists + caution, count word **thirty-three**), `kg_schema.sql` CHECK, `add_entity_module.py`, `build_classifier_context.py`, `tests/test_router.py` |
| Dictionary | `scripts/sql/modules/financials/financialsforregionallocalizations.sql` (52 objects / 3,284 columns / 1 FK / 123 indexes) |
| Routes | `scripts/sql/modules/financials/financialsforregionallocalizations_routes.sql` (52 rows, 1 demand family) |
| Parser | `nl_parser/context/financialsforregionallocalizations/b_financialsforregionallocalizations.sysprompt`, `order.manifest`, block count 137 -> **138** |
| Corpus | `scripts/gen_financialsforregionallocalizations_corpus.py` (45 refusal EXPECT lines, 11 depth prompts) |
| Prompts | `prompts/financials/financials_{smoke,verify,exhaust}.txt` slices 12 / 21 / 10 -> totals **240 / 423 / 200** |
| Golden | `tests/golden/intents/financialsforregionallocalizations.json` |
| Tests | `tests/test_financialsforregionallocalizations_module.py`, `tests/test_parser_financialsforregionallocalizations_vocabulary.py` |
| Workbook | row 11 — Group `E`, Prompts_Path `financials`, In_SPIRE `Yes`, 43 / 43 / 0 / 0, Supported `YES` |

## 7. Open questions / to confirm on pod

- Whether a persona holding the localization data-security role can read
  `localizationDocumentSequenceDerivations` rows is unmeasured; for
  `default_dev` the collection is VISIBLE-0. If a populated filter is ever
  found, an entity can be built on the 28 described attributes then.
- The pod exposes no FK metadata beyond the one oedmf foreign key.
