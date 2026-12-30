# Tax — dossier (Window 10, module 2)

**Application:** Financials · **Chapter 23** (`23 Tax`) · **Workbook row 23**,
S.No 22 · **Module key** `tax` (NEW, Step 5) · **Group** — Financials sub-area
family (chapter 23).

## 1. Dictionary (oedmf chapter 23 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `23 Tax` | **193 tables, 23 views** = 216 objects — the workbook row 23 figures |
| pod `ALL_OBJECTS` (chapter-23 objects) | 216 objects, **all expose as VIEW** in the `FUSION` schema — probe `evidence/w10_tax_pod_objects.csv` |
| pod `ALL_TAB_COLUMNS` (chapter-23 objects) | **12,531 columns** over the 216 objects — probe `evidence/w10_tax_pod_columns.csv` |
| dictionary (`kg_module_object` / `kg_module_column`) | 216 objects / **12,531 columns** (0 documented but absent on the pod) |
| foreign keys | **244** (60 with a parent outside the dictionary; 60 with no derived parent column match) |
| indexes | **377** |

The objects are the Tax (ZX) tables: the regime / rate / registration /
jurisdiction / status / rule / condition setup (`ZX_REGIMES_B` / `_TL`,
`ZX_RATES_B` / `_TL`, `ZX_REGISTRATIONS`, `ZX_JURISDICTIONS_B`, `ZX_TAXES_B`,
`ZX_STATUS_B`, `ZX_RULES_B`, `ZX_CONDITIONS`, `ZX_PARAMETERS_B`,
`ZX_RECOVERY_TYPES_B`), the party tax profile and exemption tables
(`ZX_PARTY_TAX_PROFILE`, `ZX_EXEMPTIONS`, `ZX_PARTY_TAXPAYER_IDNTFS`), the
classification tables (`ZX_FC_TYPES_B`, `ZX_FC_CODES_B` / `_TL` / `_DENORM_B`,
`ZX_FC_CODES_CATEG_ASSOC`, `ZX_FC_TYPES_REG_ASSOC`), the tax line and
distribution tables (`ZX_LINES`, `ZX_LINES_SUMMARY`, `ZX_TRANSACTION_LINES`,
`ZX_TAX_DIST_ID_GT`, `ZX_TRX_TAX_DISTRIBUTIONS`), the interface / staging
families (`ZX_*_GT`, `ZX_*_INT`, `ZX_DATA_UPLOAD_*`) and the withholding
tables (`ZX_WITHHOLDING_LINES`, `ZX_WHT_*`), plus the UK / Japanese VAT report
tables (`JE_IT_*`, `JE_UK_*`, `JG_ZZ_VAT_*`).

Two oedmf page defects were found and fixed during the scrape:

- `ZX_P2P_CALC_TXN_INPUT_V` publishes 366 column names; 70 of them
  (`HEADER_CHAR1..35`, `LINE_CHAR1..35`) look like concatenated rows and were
  split at the type token to the duplicate name `HEADER_` / `LINE_`. Re-parsed
  with the pod column CSV (`--pod-columns-csv`) — 0 duplicate column names.
- The `ZX_*_GT` import-table pages publish the Indexes table WITHOUT the
  Tablespace column — cell 3 is the index column list and cell 4 the status
  (`Active`), so the naive parse put a 78-character column list into
  `tablespace` (over the 64-char KG limit). `scripts/scrape_oedmf_constraints.py`
  now detects the shifted row on the status word and leaves `tablespace`
  empty.

## 2. REST surface (farfa 26D + live probe)

The farfa 26D index names **27 tax-named roots**. **19 are Tax-owned**; **8 are
Payables-owned and excluded** from this module (the income-tax setup roots
`payablesIncomeTaxRegions` / `_LOV`, `payablesIncomeTaxTypes` / `_LOV`, the
reporting-entity roots `payablesTaxReportingEntities` / `_LOV`, and the
withholding roots `withholdingTaxLines`, `withholdingTaxGroupsLOV`).

All 19 Tax-owned roots answer `/describe` **200**
(`evidence/w10_tax_probe.py` → `evidence/w10_tax_probe.json`,
`evidence/w10_tax_describe_*.json`):

| root | rows | attrs |
|---|---:|---:|
| `taxRegimesLOV` | 70 | 12 |
| `taxRatesLOV` | 5,000 | 15 |
| `taxRegistrations` | 240 | 45 |
| `taxClassifications` | 31 | 7 |
| `taxAuthorityProfiles` | 39 | 4 |
| `taxExemptions` | 22 | 58 |
| `taxIntendedUses` | 4 | 7 |
| `taxIntendedUsesLOV` | 4 | 8 |
| `taxPartnerRegistrations` | **HTTP 500** | 8 |
| `taxPayerIdentifiers` | **0** (VISIBLE-0) | 24 |
| `taxProductCategories` | 21 | 14 |
| `taxTransactionBusinessCategories` | 4,323 | 17 |
| `transactionTaxLines` | **1,894,693** (never listed unfiltered) | 49 |
| `inputTaxClassificationsLOV` | 160 | 8 |
| `outputTaxClassificationsLOV` | 159 | 8 |
| `partyTaxProfiles` | 2,034 (first 500 readable) | 26 |
| `thirdPartyTaxReportingCodeAssociations` | 0 | 10 |
| `thirdPartySiteTaxReportingCodeAssociations` | 0 | 12 |
| `validateTaxConfigurations` | 0 | 14 |

### Already-modelled roots — NOT duplicated (F-171 shape)

| root | existing entity | module |
|---|---|---|
| `/taxRegistrations` (240) | `TaxRegistration` | `supplier` |
| `/transactionTaxLines` (1,894,693) | `APTaxLine` | `payables` |

Receivables' `ReceivablesTaxLine` (`receivablesInvoiceLineTaxLines`) is also
untouched. The Tax module adds **no entity** on those roots; its route rows
still record the chapter-23 object mapping (`ZX_REGISTRATIONS`, `ZX_LINES`).

### The eight roots that map a dictionary object (REST LIST)

| root | rows | dictionary object | attribute → column (count) |
|---|---:|---|---:|
| `taxRegimesLOV` | 70 | `ZX_REGIMES_B` | 10 |
| `taxRegimesLOV` | 70 | `ZX_REGIMES_TL` | 1 |
| `taxRatesLOV` | 5,000 | `ZX_RATES_B` | 13 |
| `taxRatesLOV` | 5,000 | `ZX_RATES_TL` | 1 |
| `taxExemptions` | 22 | `ZX_EXEMPTIONS` | 30 |
| `partyTaxProfiles` | 501 | `ZX_PARTY_TAX_PROFILE` | 22 |
| `taxRegistrations` | 240 | `ZX_REGISTRATIONS` | 29 |
| `transactionTaxLines` | 1,894,693 | `ZX_LINES` | 43 |
| `taxProductCategories` | 21 | `ZX_FC_CODES_B` | 11 |
| `taxPayerIdentifiers` | 0 | `ZX_PARTY_TAXPAYER_IDNTFS` | 8 |

Total **168 column-level REST rows** over **10 objects** (the exact mapping
lives in `scripts/sql/gen_module_route_kg.py` `TAX_REST_TARGETS`).
`taxAuthorityProfiles` reads the same `ZX_PARTY_TAX_PROFILE` table filtered
`PARTY_TYPE_CODE = 'TAX_AUTHORITY'` and so maps no second object.

Measured populations (REST, 2026-12-21):

- `taxRegimesLOV` — 70 rows; `TaxRegimeCode` / `TaxRegimeName` 70 distinct;
  `CountryCode` 31 distinct (US 14 / CA 6 / IT 4 / AU 4 / GB 4);
  `EffectiveTo` null on 69 of 70; `ValidationLevel` ERROR 2 / WARNING 1;
  `ValidationType` ORA_SE_VAT 1 / ORA_IN_GST 1 / ORA_IN_TAN 1;
  `UniquenessValidationLevel` NONE on 3; `UseTaxReportConfigFlag` true on 11;
  `RegnNumberSameAsLeFlag` true 4 / false 66.
  `q=CountryCode=US` → 14, `q=TaxRegimeId=<id>` → 1,
  `q=TaxRegimeName LIKE '%GB VAT%'` → 1.
- `taxRatesLOV` — 5,000 rows reported, reading `ZX_RATES_B` **39,201** on the
  pod. Read **in TaxRateId order** (ids 100000000317635 … 100000000322792 —
  the shelf's `orderBy=TaxRateId:asc`) the unfiltered collection is the US
  SALES AND USE TAX set: `TaxRateCode` STD 1,925 / STD-RENTAL 1,818 / STD-USE
  1,257; `Tax` CITY 3,123 / COUNTY 1,835 / STATE 42; `TaxStatusCode` STANDARD
  and `RateTypeCode` PERCENTAGE on all 5,000; 4,107 distinct
  `TaxJurisdictionCode` (CI-022320145 7, CI-010010870 3); 132 distinct
  `PercentageRate`; `QuantityRate` and `Description` null on all 5,000;
  `EffectiveTo` null on 3,888. **The window is ordering-dependent**: the
  unordered first 5,000 shows STD 2,272 / STD-RENTAL 1,507 / STD-USE 1,221,
  1,866 jurisdictions, 84 percentage rates, `EffectiveTo` null on 4,085. A
  **server-side q filter** reaches the other regimes:
  `q=TaxRegimeCode=GB VAT TAX` → **19**, `FR VAT TAX` → **19**;
  `q=TaxRegimeCode LIKE '%GB%'` → 27.
- `taxExemptions` — 22 rows; `PartyTypeCode` THIRD_PARTY_SITE 19 /
  THIRD_PARTY 3; `PartyName` 6 distinct (Hilman and Associates 12, DJ
  Manufacturing 3, Guangzhou Development Co 3, ABC Hardware Manufacturing 2,
  Consolidated Services 1, Beijing Super 1); `TaxRegimeCode` GB VAT TAX 8 /
  FR VAT TAX 8 / US SALES AND USE TAX 5 / CN VAT TAX 1; `ExemptionTypeCode`
  SPECIAL_RATE 21 / DISCOUNT 1; `ExemptionStatusCode` PRIMARY on all 22;
  `ExemptReasonCode` Education 17 / Research 4 / Resale 1; `ContentOwner` UK
  Business Unit 8 / France Business Unit 8 / US1 Business Unit 4 / China
  Business Unit 1 / US1 Legal Entity 1; `Country` United Kingdom 8 / France 8
  / United States 5 / China 1; `RateModifier` 0 (21) / 100 (1); `EffectiveTo`
  null on 10; `ExemptCertificateNumber` and `LimitAmount` null on all 22.
- `taxAuthorityProfiles` — 39 rows; `PartyTypeCode` TAX_AUTHORITY and
  `AuthorityType` 'Collecting and reporting' on all 39; `PartyName` 9 distinct
  (Legal Authority 31 and 8 single-row authorities + 1 null).
- `partyTaxProfiles` — 2,034 rows reported, reading `ZX_PARTY_TAX_PROFILE`
  2,034. **Offset paging ceiling**: `limit=500&offset=0` returns 500 with
  `hasMore=true`, `offset=500&limit=500` returns 1, `offset=501` returns 0
  (the F-165 shape) — 500 rows readable. Read **in PartyTaxProfileId order**
  (the shelf's `orderBy=PartyTaxProfileId:asc`, id -99 first) those 500 show:
  `PartyTypeCode` THIRD_PARTY 371 / THIRD_PARTY_SITE 44 /
  LEGAL_ESTABLISHMENT 32 / FIRST_PARTY 26 / OU 23 / TAX_AUTHORITY 3 / GCO 1 /
  TAX_PARTNER 1; `SupplierFlag` true 35 / false 33 / null 433; `CustomerFlag`
  true 10 / false 59 / null 432; `SiteFlag` true 44 / false 37 / null 420;
  `CountryCode` null 467 / US 20 / FR 7 / CN 7; `RoundingLevelCode` HEADER 47 /
  null 454; `RoundingRuleCode` NEAREST 35 / UP 12 / null 454;
  `ProcessForApplicabilityFlag` true 64 / false 3 / null 434;
  `AllowOffsetTaxFlag` true 2 / false 65 / null 434; `InclusiveTaxFlag` false
  36 / null 465; `RegistrationTypeCode` VAT 2 / OTHERS 1 / null 498;
  `PartyName` and `PartyNumber` blank on 86 of the 500. **The window is
  ordering-dependent**: the unordered first 500 shows THIRD_PARTY_SITE 140 /
  THIRD_PARTY 93 / LEGAL_ESTABLISHMENT 84 / FIRST_PARTY 78 / OU 69 and
  `SupplierFlag` true 122. `q=CountryCode=US` → 92 of the 2,034.

### Measured gaps disclosed (not dropped)

- `taxPayerIdentifiers` answers **HTTP 200 with 0 rows** (`ZX_PARTY_TAXPAYER_IDNTFS`
  0 on the pod) — VISIBLE-0.
- `taxPartnerRegistrations` answers **HTTP 500** on the row page — a measured
  gap, not an absence.
- `transactionTaxLines` carries **1,894,693** rows (`ZX_LINES` 1,894,693) and
  is never listed unfiltered.

## 3. SOAP surface

`scripts/scrape_oeswf_soap.py --module "Tax"` → **7 pages (3 services, 4
SDOs)**:

- *Tax Calculation Service* — `TaxableTransactionService`: `findTransaction`,
  `calculateTransactionTax`, `findTransactionTaxLine`,
  `calculateTransactionTaxEstimate`.
- *Tax Content Management Service* — `PartnerTaxProfileService`:
  `registerTaxContentPartner`, `uploadTaxWorkbook`.
- *Tax Partner Service* — `TaxPartnerService`: `importTaxLines`,
  `registerTaxPartner`.

No SOAP operation is a collection read that a dictionary object row can route
to in this build; SOAP is recorded as a surface note in the NONE route reason.

## 4. Demand baseline

`reports.json` (342 rows, 9 product families — Assets 99, Receivables 80,
Payables 76, General Ledger 42, Advanced Collections 22, Cash Management 10,
Payments 9, Revenue Management 3, Expenses 1) publishes **no Tax report
layout** (0 rows match). One demand-family row records that measured absence
(`Tax (no published report layout)`, GAP) so the coverage gate is never
vacuous. The demand baseline is the chapter-23 object list.

## 5. Route map and gate

`scripts/sql/modules/financials/tax_routes.sql` — **384 route rows**: 216
object-level (10 REST/LIST + 206 NONE) and 168 column-level REST rows, plus 1
demand family (GAP).

`gate_demand_coverage.py --application Financials --module "Tax"`: **GATE
PASSED**.

## 6. Open questions / to confirm on pod

- `taxPartnerRegistrations` answers HTTP 500 — whether another persona reads
  it is unmeasured.
- The 5,000-row `taxRatesLOV` default set vs the 39,201-row `ZX_RATES_B`: the
  LOV restricts the unfiltered collection to the US SALES AND USE TAX set; the
  server q filter reaches the other regimes but the full 39,201 rows are not
  walkable through this root.
- `taxTransactionBusinessCategories` (4,323 rows) and the two classification
  LOVs (input 160 / output 159) map no dictionary object of their own.
