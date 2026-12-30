# Legal Entity Configurator — dossier (Window 09, module 5)

**Application:** Financials · **Chapter 15** (`15 Legal Entity Configurator`) ·
**Workbook row 15**, S.No 14 · **Module key** `legalentityconfigurator` (NEW,
Step 5) · **Group B — last module.**

## 1. Dictionary (oedmf chapter 15 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `15 Legal Entity Configurator` | **22 tables, 17 views** = 39 objects — the workbook row 15 figures |
| pod `ALL_OBJECTS` (chapter-15 objects) | 39 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w09_lec_probe_objects.txt` |
| pod `ALL_TAB_COLUMNS` (chapter-15 objects) | **1,187 columns** over the 39 objects — probe `evidence/w09_lec_probe_columns.txt` |
| dictionary (`kg_module_object` / `kg_module_column`) | 39 objects / **1,187 columns** (0 documented but absent on the pod) |
| foreign keys | **16** (8 with a parent outside the dictionary) |
| indexes | **51** |

The objects are the `XLE_*` legal-entity tables and views: the entity profiles
(`XLE_ENTITY_PROFILES` and its `_` mirror), establishments
(`XLE_ETB_PROFILES` / `XLE_ESTABLISHMENT_V`), jurisdictions
(`XLE_JURISDICTIONS_B` / `_TL` / `_VL` and the `_` mirror), registrations
(`XLE_REGISTRATIONS`, `XLE_REG_FUNCTIONS`, `XLE_JUR_FUNCTIONS`), associations
(`XLE_ASSOCIATIONS`, `XLE_ASSOCIATION_TYPES`, `XLE_ASSOC_OBJECT_TYPES`,
`XLE_BSV_ASSOCIATIONS`, `XLE_ASSOC_BUSINESS_ENTITIES_V`), history
(`XLE_HISTORIES`, `XLE_HISTORY_COLUMNS_B` / `_TL` / `_VL`), locations
(`XLE_LOCATIONS_V`), lookups (`XLE_LOOKUPS`) and the reporting views
(`XLE_FIRSTPARTY_INFORMATION_V`, `XLE_FP_LEDGER_V`, `XLE_LE_OU_LEDGER_V`,
`XLE_LE_FROM_REGISTRATIONS` / `_V`, `XLE_LEGALAUTH_V`, `XLE_LEGAL_CONTACTS_V`,
`XLE_TAX_ASSOCIATIONS`).

### Pod populations (SQL probe, 2026-12-21, `evidence/w09_lec_probe_counts.txt`)

| Object | Rows |
|---|---:|
| `XLE_FP_LEDGER_V` | 38,649 |
| `XLE_JURISDICTIONS_TL` | 16,698 |
| `XLE_ASSOC_BUSINESS_ENTITIES_V` | 1,621 |
| `XLE_REGISTRATIONS` / `XLE_REGISTRATIONS_V` | 948 |
| `XLE_LE_FROM_REGISTRATIONS` | 674 |
| `XLE_LE_OU_LEDGER_V` | 621 |
| `XLE_LE_FROM_REGISTRATIONS_V` | 473 |
| `XLE_ESTABLISHMENT_V` / `XLE_ETB_PROFILES` | 463 |
| `XLE_JURISDICTIONS_B` / `XLE_JURISDICTIONS_VL` | 460 |
| `XLE_ENTITY_PROFILES` | **439** |
| `XLE_FIRSTPARTY_INFORMATION_V` | 439 |
| `XLE_LOCATIONS_V` | 308 |
| `XLE_ENTITY_PROFILES_` | 275 |
| `XLE_LOOKUPS` | 203 |
| `XLE_LEGALAUTH_V` | 41 |
| `XLE_ASSOCIATIONS` / `XLE_ASSOCIATIONS_V` | 30 |
| `XLE_TAX_ASSOCIATIONS` | 26 |
| `XLE_ASSOC_OBJECT_TYPES` | 11 |
| `XLE_ASSOCIATION_TYPES` | 7 |
| `XLE_BSV_ASSOCIATIONS` | 4 |
| `XLE_CONTACT_LEGAL_ROLES` / `XLE_JUR_FUNCTIONS` / `XLE_LEGAL_CONTACTS_V` | 1 |
| `XLE_ASSOCIATIONS_`, `XLE_CONTACT_LEGAL_ROLES_`, `XLE_ETB_PROFILES_`, `XLE_JUR_FUNCTIONS_`, `XLE_JURISDICTIONS_B_`, `XLE_REGISTRATIONS_`, `XLE_REG_FUNCTIONS` / `_`, `XLE_HISTORIES`, `XLE_HISTORY_COLUMNS_B` / `_TL` / `_VL` | 0 |

## 2. REST surface (farfa 26D + live probe)

The farfa book publishes **no group titled "Legal Entity Configurator"** (0 of
315 roots; no group title contains "Configurator"). The three LEC roots are the
legal-entity LOVs, all reading chapter-15 objects. Measured with
`evidence/podcurl.py` and `evidence/w09_lec_metrics.py`
(`evidence/w09_lec_metrics.json`, `evidence/w09_lec_describe_*.json`):

| root | rows | attributes | backing object |
|---|---:|---:|---|
| `legalEntitiesLOV` | **439** | 7 | `XLE_ENTITY_PROFILES` (439) |
| `legalJurisdictionsLOV` | **460** | 9 | `XLE_JURISDICTIONS_VL` (460) |
| `legalReportingUnitsLOV` | **463** | 6 | `XLE_ETB_PROFILES` (463) |

Measured populations (REST, 2026-12-21):

- `legalEntitiesLOV` — `LegalEntityId` 439 distinct, `Name` **383** distinct
  (14 names carry more than one legal entity), `LegalEntityIdentifier` 439
  distinct, `EffectiveTo` NULL on **434** rows, `PartyId` 439 distinct.
  `LeSystemDateTime` is a system date the LOV adds and maps no column.
- `legalJurisdictionsLOV` — `LegislativeCategoryCode` **23** distinct
  (INCOME_TAX 301, HRX_UNEMPLOYMENT 53, HRX_SI 17, FEDERAL_TAX 14,
  COMPANY_LAW 14 …), `IdentifyingFlag` true 76 / false 384, `GeographyId` 344
  distinct (never null), `StartDate` NULL on 282 (`0001-01-01` 125),
  `EndDate` NULL on 301 (`4712-12-31` 157), `LegalEntityRegistrationCode` 53
  distinct (RN 353, RFC 34, CORPBUS 8 …).
- `legalReportingUnitsLOV` — `MainLegalReportingUnitFlag` true **443** /
  false 20, `LegalEntityId` 439 distinct = **every legal entity has at least
  one reporting unit** (429 entities hold 1, 5 hold 2, 2 hold 7, 1 holds 4,
  2 hold 3), `EndDate` NULL on **all 463** rows, `StartDate` 13 distinct.

Measured attribute mappings (kept in
`scripts/sql/gen_module_route_kg.py` `LEGALENTITYCONFIGURATOR_REST_TARGETS`):

- `legalEntitiesLOV` — 6 of 7 attributes map: `LegalEntityId` →
  `LEGAL_ENTITY_ID`, `Name` → `NAME`, `LegalEntityIdentifier` →
  `LEGAL_ENTITY_IDENTIFIER`, `EffectiveFrom` → `EFFECTIVE_FROM`,
  `EffectiveTo` → `EFFECTIVE_TO`, `PartyId` → `PARTY_ID`.
- `legalJurisdictionsLOV` — all **9** attributes map: `JurisdictionId` →
  `JURISDICTION_ID`, `Name` → `NAME`, `LegislativeCategoryCode` →
  `LEGISLATIVE_CAT_CODE`, `GeographyId` → `GEOGRAPHY_ID`, `IdentifyingFlag` →
  `IDENTIFYING_FLAG`, `StartDate` → `EFFECTIVE_FROM`, `EndDate` →
  `EFFECTIVE_TO`, `LegalEntityRegistrationCode` → `REGISTRATION_CODE_LE`,
  `LegalReportingUnitRegistrationCode` → `REGISTRATION_CODE_ETB`
  (`NAME` and `JURISDICTION_CODE` come from `XLE_JURISDICTIONS_TL`, the codes
  and flags from `XLE_JURISDICTIONS_B`).
- `legalReportingUnitsLOV` — all **6** attributes map:
  `LegalReportingUnitId` → `ESTABLISHMENT_ID`, `LegalReportingUnitName` →
  `NAME`, `LegalEntityId` → `LEGAL_ENTITY_ID`, `StartDate` →
  `EFFECTIVE_FROM`, `EndDate` → `EFFECTIVE_TO`, `MainLegalReportingUnitFlag`
  → `MAIN_ESTABLISHMENT_FLAG`.

The other legal-entity roots in the farfa index belong to other modules and are
excluded: `nettingLegalEntitiesLOV` (Netting) and
`purchaseToPayLegalEntitiesLOV` (Procurement).

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Legal Entity Configurator"` → **0
pages (0 services, 0 SDOs)** (`evidence/w09_lec_soap_scrape.log`). SOAP is not
a route for this module.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Legal Entity
Configurator report layout** (0 rows match). One demand-family row records that
measured absence (`Legal Entity Configurator (no published report layout)`,
GAP) so the coverage gate is never vacuous. The demand baseline is therefore
the chapter-15 object list.

## 5. Route map and gate

`scripts/sql/modules/financials/legalentityconfigurator_routes.sql` — **60
route rows**: 39 object-level (3 REST/LIST + 36 NONE) and 21 column-level REST
rows, plus 1 demand family (GAP). The NONE reason names the measured surface:
3 LEC roots over 40 farfa endpoint groups while the dictionary is 39 objects —
the registration, association, history, location and jurisdiction-function
objects have no REST collection.

`gate_demand_coverage.py --application Financials --module "Legal Entity
Configurator"`: **GATE PASSED**.
