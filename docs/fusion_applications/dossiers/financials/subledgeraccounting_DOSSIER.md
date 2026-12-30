# Subledger Accounting dossier — Financials, Oracle chapter 22 (module group B)

Window 09 (2026-12-21). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row carries
`module: "Subledger Accounting"`.

`subledgeraccounting` is a **NEW** module key — added to the six hardcoded
places by Step 5 of this module (the key did not exist).

## 1. Dictionary (oedmf chapter 22 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `22 Subledger Accounting` | **206 tables, 48 views** = 254 objects — the workbook row 22 figures |
| pod `ALL_OBJECTS` (chapter-22 objects) | 254 objects, **all expose as VIEW** in the `FUSION` schema (0 tables) — probe `evidence/w09_sla_probe_objects.txt` |
| pod `ALL_TAB_COLUMNS` (chapter-22 objects) | **7,422 columns** over the 254 objects; 0 missing — probe `evidence/w09_sla_probe_columns.txt` |
| dictionary (`kg_module_object` / `kg_module_column`) | 254 objects / **7,422 columns** (0 not present on the pod) |
| foreign keys | **29** (3 with a parent outside the dictionary; 3 with no derived parent column match) |
| indexes | **396** |

The objects are the `XLA_*` accounting tables, views and `_GT` staging tables
(`XLA_EVENTS`, `XLA_AE_HEADERS`, `XLA_AE_LINES`, `XLA_TRANSACTION_HEADERS`,
`XLA_SEG_RULES_B/TL/VL`, `XLA_MAPPING_SETS_B/TL/VL`, `XLA_MAPPING_SET_FLAVORS`,
`XLA_MAPPING_SET_INPUTS`, `XLA_MAPPING_SET_VALUES`, `XLA_EVENT_CLASSES_*`,
`XLA_EVENT_TYPES_*`, `XLA_SUBLEDGERS_*`, `XLA_ACCT_ATTRIBUTES_*`,
`XLA_JE_RULE_SETS_*`, `XLA_ACCOUNTING_ERRORS`, `XLA_BALANCE_STATUSES`, …).

### Pod populations (SQL probe, 2026-12-21, `evidence/w09_sla_probe_counts.txt`)

| Object | Rows |
|---|---:|
| `XLA_EVENTS` | 935,014 |
| `XLA_AE_HEADERS` | 1,635,685 |
| `XLA_AE_LINES` | 11,585,052 |
| `XLA_MAPPING_SET_VALUES` | 16,227 |
| `XLA_SEG_RULE_DETAILS` | 2,311 |
| `XLA_SEG_RULES_VL` | 1,637 |
| `XLA_EVENT_TYPES_VL` | 944 |
| `XLA_TRANSACTION_HEADERS` | 901 |
| `XLA_MAPPING_SET_INPUTS` | 800 |
| `XLA_MAPPING_SET_FLAVORS` | 549 |
| `XLA_MAPPING_SETS_VL` | 384 |
| `XLA_EVENT_CLASSES_VL` | 265 |
| `XLA_ACCT_ATTRIBUTES_VL` | 116 |
| `XLA_SUBLEDGERS_VL` | 35 |

## 2. REST surface (`farfa`, 14 endpoint groups over 7 roots)

`MODULE_ROOT_SETS["Subledger Accounting"]` names the seven roots.
`scripts/scrape_farfa_resources.py --module "Subledger Accounting"` →
`endpoint_groups=14 root_resources=7` (`evidence/w09_sla_farfa_scrape.log`).
`/describe` 200 on all seven; collection metrics measured 2026-12-21
(`evidence/w09_sla_metrics.json`, `evidence/w09_sla_describe_*.json`):

| Root | `/describe` | collection | visible rows | SQL object | verdict |
|---|---:|---:|---:|---|---|
| `accountingSetupAccountRules` | 200 (12 attrs) | 200 | **1,637** | `XLA_SEG_RULES_VL` 1,637 | EXISTS |
| `accountingEventTypesLOV` | 200 (5 attrs) | 200 | **652** | `XLA_EVENT_TYPES_VL` 944 (LOV filters) | EXISTS |
| `accountingSetupMappingSets` | 200 (17 attrs) | 200 | **382** | `XLA_MAPPING_SETS_VL` 384 | EXISTS |
| `accountingEventClassesLOV` | 200 (5 attrs) | 200 | **207** | `XLA_EVENT_CLASSES_VL` 265 (LOV filters) | EXISTS |
| `subledgerApplicationsLOV` | 200 (4 attrs) | 200 | **35** | `XLA_SUBLEDGERS_VL` 35 | EXISTS |
| `attributeDerivationMappingSets` | 200 (17 attrs) | 200 | **2** | `FUN_ADM_MAPPING_SET*` (chapter 8, FCM) | OUT-OF-DICTIONARY |
| `attributeDerivationRules` | 200 (17 attrs) | 200 | **0** | `FUN_ADM_ATTRIBUTE_RULES` (chapter 8, FCM) | OUT-OF-DICTIONARY |

### Child collections (keyed probes, `evidence/w09_sla_child_behaviours.json`)

| Parent | Child collection | Status | Rows (first parent) | SQL object |
|---|---|---:|---:|---|
| `accountingSetupAccountRules/{SegmentRuleId}` | `child/XlaAcctgAccountRuleDetail` | 200 | 3 (rule 300000000508996) | `XLA_SEG_RULE_DETAILS` |
| `accountingSetupMappingSets/{MappingSetId}` | `child/XlaAcctgMappingSetFlavor` | 200 | 1 (set 300000058804021) | `XLA_MAPPING_SET_FLAVORS` |
| `accountingSetupMappingSets/{MappingSetId}` | `child/XlaAcctgMappingSetInput` | 200 | 1 | `XLA_MAPPING_SET_INPUTS` |
| `…/XlaAcctgMappingSetFlavor/{MappingSetFlavorId}` | `child/XlaAcctgMappingSetValue` | 200 | 5 | `XLA_MAPPING_SET_VALUES` |
| `attributeDerivationMappingSets/{MappingSetId}` | `child/FunAdmMappingSetInput` | 200 | 1 (set 300000306489605) | FCM (out of dictionary) |
| `attributeDerivationMappingSets/{MappingSetId}` | `child/FunAdmMappingSetFlavor` | 200 | 1 | FCM (out of dictionary) |
| `…/FunAdmMappingSetFlavor/{MappingSetFlavorId}` | `child/FunAdmMappingSetValues` | 200 | — | FCM (out of dictionary) |

The child collections have **no flat root**: `/child/…` below a keyed parent is
the only path (a parent-less child describe answers 404).

### Attribute → column aliases

Authored per root in `scripts/sql/gen_module_route_kg.py`
(`SUBLEDGERACCOUNTING_REST_TARGETS[*].objects[*].columns`). Notable ones:
`SegmentRuleSequence` → `XLA_SEG_RULE_DETAILS.USER_SEQUENCE`;
`EventClassName` / `EventTypeName` → `XLA_EVENT_*_VL.NAME`;
`ValueSegmentRuleApplId` → `VALUE_SEGMENT_RULE_APPL_ID`;
`NumberInputs` → `XLA_MAPPING_SETS_VL.NUM_INPUTS`;
`Enabled` (mapping-set value) → `XLA_MAPPING_SET_VALUES.ENABLED_FLAG`.

### Behaviour findings (Step 9, `evidence/w09_sla_probe_behaviors.json`)

| Finding | Measured |
|---|---|
| `fields=` projection | accepted on every root (`fields=<first attr>` 200) |
| `q=` numeric on the first attribute | 200 on 6 of 7 roots |
| `q=` text equality (`q=<attr>='X'`) | 200 on 5 roots; `attributeDerivationMappingSets?q=MappingSetId='X'` **500** and `accountingEventClassesLOV?q=ApplicationId='X'` **500** |
| `q=` on a non-queryable LOV attribute | `accountingEventClassesLOV?q=EventClassName>0` **400** |
| `limit=5` | 5 rows on every non-empty root (0 on the empty `attributeDerivationRules`) |
| keyed GET | child collections require the parent key value (`SegmentRuleId`, `MappingSetId`) |
| `attributeDerivationRules` | collection exists but is **empty** (0 rows) on dev37 |
| LOV vs table counts | the two event LOVs publish fewer rows than the views (`accountingEventClassesLOV` 207 vs `XLA_EVENT_CLASSES_VL` 265; `accountingEventTypesLOV` 652 vs `XLA_EVENT_TYPES_VL` 944) |

### Verdict

**REST SETUP-CONFIGURATION SURFACE (ACCOUNTING RULES, MAPPING SETS, EVENT
LOVS), 249/254 OBJECTS HAVE NO ROUTE.** Business objects (`fabof`): 0
Subledger Accounting pages. SOAP (`oeswf`): **0 pages** (0 services, 0 SDOs —
`evidence/w09_sla_soap_scrape.log`). Reports: **0** Subledger Accounting report
layouts in `financials-reports.xls` (the 7 `Accounting Hub` rows belong to
Accounting Hub; `General Ledger and Subledger Accounting by Journal Lines
Report` is a General Ledger product row).

## 3. Route map and demand families

- **325 route rows** (254 object-level + 71 column-level): **9** REST LIST
  objects (`XLA_SEG_RULES_VL`, `XLA_SEG_RULE_DETAILS`, `XLA_MAPPING_SETS_VL`,
  `XLA_MAPPING_SET_FLAVORS`, `XLA_MAPPING_SET_INPUTS`,
  `XLA_MAPPING_SET_VALUES`, `XLA_EVENT_TYPES_VL`, `XLA_EVENT_CLASSES_VL`,
  `XLA_SUBLEDGERS_VL`), 245 NONE with the measured reason.
- **1 demand family** — the measured absence record `Subledger Accounting (no
  published report layout)`, verdict **GAP** with the measured reason; seeded
  so the gate is never vacuous.
- Two REST roots (`attributeDerivationMappingSets`, `attributeDerivationRules`)
  read chapter-8 Financials Common Module tables and map no chapter-22 object
  (`SUBLEDGERACCOUNTING_OUT_OF_DICTIONARY`).
- `scripts/gate_demand_coverage.py --application Financials --module
  "Subledger Accounting"` → **GATE PASSED** (254 objects, 325 route rows, 7,422
  columns, 71 reachable on 9 objects, 1 family).

## 4. Entities

Built from `specs/entities/*.yaml` via `scripts/gen_entity_plumbing.py`
(`scripts/sql/generated/subledgeraccounting_entities.sql`) — see §4.1 for the
entity list authored in Steps 14–20.

## 5. Evidence

`evidence/w09_sla_probe_VERDICT.md`, `evidence/w09_sla_metrics.json`,
`evidence/w09_sla_describe_*.json` (14 files),
`evidence/w09_sla_probe_behaviors.json`,
`evidence/w09_sla_child_behaviours.json`, `evidence/w09_sla_child_values.json`,
`evidence/w09_sla_probe.log`, `evidence/w09_sla_probe_objects.txt`,
`evidence/w09_sla_probe_columns.txt`, `evidence/w09_sla_probe_counts.txt`,
`evidence/w09_probe_subledgeraccounting.py`, `evidence/w09_sla_pod_csv.py`,
`evidence/w09_sla_merge_describe.py`, `evidence/w09_sla_farfa_scrape.log`,
`evidence/w09_sla_soap_scrape.log`, `evidence/w09_sla_dict_gen.log`,
`evidence/w09_sla_dict_kg.log`, `evidence/w09_sla_routes_gen.log`.

## 6. Findings opened in this module

- **F-164 (FIXED, Window 09):** `scripts/scrape_oedmf_chapter.py`
  `_parse_columns` treated every view column name as a concatenated
  `NAME<TYPE><LEN>` row whenever *any* name in the cell fell outside the
  identifier alphabet (a lowercase `row_id` is enough). `_split_malformed` then
  cut real names at their datatype token — `CREATION_DATE` → `CREATION_`,
  `OBJECT_VERSION_NUMBER` → `OBJECT_VERSION_`, `SOURCE_FLEX_VALUEVARCHAR2` →
  `SOURCE_FLEX_VALUEVAR` — producing duplicate `LAST_UP` entries in
  `XLA_ACCT_LINE_TYPES_VL` and a `gen_module_dict_kg.py` AssertionError
  (`duplicate column names in dossier`). Fixed with `_looks_concatenated()`
  (a plain identifier is never split; a concatenated row needs a non-identifier
  char after the type token or characters outside the identifier alphabet),
  pod-name confirmation preferred before splitting, and `UROWID`/`ROWID` added
  to `_MALFORMED_TYPE` (the `XLA_*` views publish `LINE_ROWID`/`BASE_ROWID`
  rows). Chapter 22 and chapter 13 were re-scraped with
  `--pod-columns-csv`; the Subledger Accounting dossier now has 0 non-pod
  column names and 0 duplicates, the General Ledger dossier 3 non-pod names
  (`CONFIG_FILE_ID`, `PERIOD_STATUS_DATA`, `BALANCES_DATA` — views whose pod
  column list genuinely lacks them) and 0 duplicates. Other modules' dossiers
  carry the same mangling (Payables, Receivables, Payments, Assets, Cash
  Management, Revenue Management) — recorded, not re-scraped here.
