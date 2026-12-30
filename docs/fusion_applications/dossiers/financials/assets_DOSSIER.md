# Financials — `assets` module dossier (26D)

Built at window **03_Financials-ApplicationPilot** (branch `ModuleSupport-FinancialsApplicationPilot`)
following `ADDING_A_FUSION_APPLICATION.md` Step 6. This is the Assets (Fixed Assets) module —
Oracle chapter **3 Assets** of the Financials data-model book.

## Provenance

| Field | Value |
|---|---|
| Application | Financials (ERP) |
| Module | Assets (`assets`) |
| Release | 26D |
| Tables and Views book | *Tables and Views for Financials* (`oedmf`), doc ID **G59650-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm> |
| REST API book | *REST API for Oracle Fusion Cloud Financials* (`farfa`), doc ID **G57900-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html> |
| Business Objects book | *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), doc ID **G61322-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm> |
| SOAP book (not used by SPIRE) | *SOAP Web Services for Financials* (`oeswf`), doc ID **G59658-01** |
| Fetch date | 2026-12-17 |
| Machine-readable extracts | `tables.json` (212), `views.json` (19), `business_objects.json` (47), `rest_resources.json` (2) — this directory |

Counts read from the Oracle TOC / books on 2026-12-17 (not hardcoded from prior notes):
- `oedmf` chapter 3 Assets: **212 tables**, **19 views** (matches the workbook `Modules` row: Tables 212, Views 19).
- `fabof`: **47** Assets business objects (one business view each).
- `farfa` (`rest-endpoints.html`, 728 resource panels): **2** Assets resources — `fixedAssetBooksLOV` and `fixedAssetCategoriesLOV`.

## Ownership split

All 231 `oedmf` chapter 3 objects are **Financials-owned**: schema `FUSION`, object owner `FA`.
No Common Features objects are defined in this chapter. Views do reference common `FND_*` tables
(see *Shared objects* below) — those are owned by Common Features, recorded here for dependency, not duplicated.

## 1. Tables — oedmf chapter 3 Assets (212)

Full column detail (name, datatype, length, precision, not-null, comments, flexfield mapping, status),
primary key, description and page URL are in `tables.json`. Every row cites its Oracle object page.

212 tables; 195 publish a primary key.

| # | Table | PK | Columns | Description | Oracle page |
|---|---|---|---|---|---|
| 1 | `FA_ACE_BOOKS` | ASSET_ID | 19 | FA_ACE_BOOKS contains financial information for your Adjusted Current Earnings (ACE) depreciation book. It ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faacebooks-11689.html> |
| 2 | `FA_ADDITIONS_B` | ASSET_ID | 111 | FA_ADDITIONS_B contains descriptive information to help identify your assets. When adding an asset, Oracle ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadditionsb-11890.html> |
| 3 | `FA_ADDITIONS_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, ASSET_ID | 114 | FA_ADDITIONS_B contains descriptive information to help identify your assets. When adding an asset, Oracle ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadditionsb-11893.html> |
| 4 | `FA_ADDITIONS_TL` | ASSET_ID, LANGUAGE | 10 | FA_ADDITIONS_TL contains description translated in multiple language for the description columns in the FA_... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadditionstl-11894.html> |
| 5 | `FA_ADD_WARRANTIES` | WARRANTY_ID, ASSET_ID, DATE_EFFECTIVE | 10 | FA_ADD_WARRANTIES contains information about the warranty that is attached to an asset. Oracle Fusion Asset... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faaddwarranties-11888.html> |
| 6 | `FA_ADJUSTMENTS` | TRANSACTION_HEADER_ID, ADJUSTMENT_LINE_ID | 30 | FA_ADJUSTMENTS stores information that Oracle Assets needs to create journal entries for transactions. The ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadjustments-11782.html> |
| 7 | `FA_ADJUSTMENTS_T` | ADJUSTMENT_INTERFACE_ID | 332 | FA_ADJUSTMENTS_T is an interface table used for mass financial transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadjustmentst-11664.html> |
| 8 | `FA_ADJ_SRC_LINES_T` | ADJUSTMENT_INTERFACE_ID, LINE_ID | 131 | FA_ADJ_SRC_LINES_T contains mass source line adjustments. It is an interface table. Asset level information... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadjsrclinest-11663.html> |
| 9 | `FA_APPROVAL_DETAILS` | APPROVAL_DETAIL_ID | 17 | This table stores the approval history details of each asset transaction that passes through the Asset Tran... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faapprovaldetails-11783.html> |
| 10 | `FA_APPROVAL_DETAILS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, APPROVAL_DETAIL_ID | 20 | This table stores the approval history details of each asset transaction that passes through the Asset Tran... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faapprovaldetails-11784.html> |
| 11 | `FA_APPROVAL_SUMMARY` | APPROVAL_ID | 22 | This table stores the approval summary of each asset transaction that passes through the Asset Transactions... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faapprovalsummary-11785.html> |
| 12 | `FA_APPROVAL_SUMMARY_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, APPROVAL_ID | 25 | This table stores the approval summary of each asset transaction that passes through the Asset Transactions... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faapprovalsummary-11789.html> |
| 13 | `FA_ASSET_FAILURES_GT` | ASSET_ID | 1 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetfailuresgt-11790.html> |
| 14 | `FA_ASSET_HISTORY` | ASSET_ID, TRANSACTION_HEADER_ID_IN, BOOK_TYPE_CODE | 58 | FA_ASSET_HISTORY contains information about asset category change, capitalizations, unit adjustments, and p... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassethistory-11791.html> |
| 15 | `FA_ASSET_INVOICES` | SOURCE_LINE_ID | 127 | FA_ASSET_INVOICES contains the invoice information from Oracle Fusion Payables and Oracle Fusion Purchasing... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetinvoices-11792.html> |
| 16 | `FA_ASSET_KEYWORDS` | CODE_COMBINATION_ID | 23 | FA_ASSET_KEYWORDS contains valid asset key flexfield segment value combinations. Segment values are stored ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeywords-11670.html> |
| 17 | `FA_ASSET_KEYWORDS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CODE_COMBINATION_ID | 26 | FA_ASSET_KEYWORDS contains valid asset key flexfield segment value combinations. Segment values are stored ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeywords-11674.html> |
| 18 | `FA_ASSET_KEY_ALIASES_B` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 47 | FA_ASSET_KEY_ALIASES_B contains asset key aliases that represent frequently used category combinations or p... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeyaliasesb-11667.html> |
| 19 | `FA_ASSET_KEY_ALIASES_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 50 | FA_ASSET_KEY_ALIASES_B contains asset key aliases that represent frequently used category combinations or p... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeyaliasesb-11668.html> |
| 20 | `FA_ASSET_KEY_ALIASES_TL` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE, LANGUAGE | 12 | FA_ASSET_KEY_ALIASES_TL contains asset key alias names in installed languages. Each row includes the asset ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeyaliasestl-11669.html> |
| 21 | `FA_BALANCES_EXTRACT` | BALANCES_EXTRACT_ID | 49 | This table contains data for asset balances subject area. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabalancesextract-11794.html> |
| 22 | `FA_BALANCES_REP_GT` | — | 10 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabalancesrepgt-11690.html> |
| 23 | `FA_BONUS_RATES` | BONUS_RULE_ID, START_YEAR, START_PERIOD | 32 | FA_BONUS_RATES contains the bonus rates used by the depreciation program to calculate depreciation for your... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabonusrates-11721.html> |
| 24 | `FA_BONUS_RATES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, BONUS_RULE_ID, START_YEAR, START_PERIOD | 35 | FA_BONUS_RATES contains the bonus rates used by the depreciation program to calculate depreciation for your... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabonusrates-11722.html> |
| 25 | `FA_BONUS_RULES` | BONUS_RULE_ID | 37 | FA_BONUS_RULES contains information about your bonus depreciation rules. Oracle inserts a row into this tab... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabonusrules-11723.html> |
| 26 | `FA_BONUS_RULES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, BONUS_RULE_ID | 40 | FA_BONUS_RULES contains information about your bonus depreciation rules. Oracle inserts a row into this tab... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabonusrules-11727.html> |
| 27 | `FA_BOOKS` | TRANSACTION_HEADER_ID_IN | 177 | FA_BOOKS contains the information needed for calculating depreciation. When you initially add an asset, Ora... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooks-11797.html> |
| 28 | `FA_BOOKS_SUMMARY` | ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 131 | FA_BOOKS_SUMMARY contains group assets periodical financial information. All group financial information ch... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabookssummary-11800.html> |
| 29 | `FA_BOOKS_SUMMARY_T` | BOOK_TYPE_CODE, ASSET_ID, PERIOD_COUNTER, REQUEST_ID | 107 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabookssummaryt-11801.html> |
| 30 | `FA_BOOK_CONTROLS` | BOOK_TYPE_CODE | 201 | FA_BOOK_CONTROLS contains all information about the asset depreciation book. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabookcontrols-9828.html> |
| 31 | `FA_BOOK_CONTROLS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, BOOK_TYPE_CODE | 204 | FA_BOOK_CONTROLS contains all information about the asset depreciation book. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabookcontrols-11869.html> |
| 32 | `FA_BOOK_CONTROLS_HISTORY` | BOOK_TYPE_CODE, DATE_ACTIVE | 154 | FA_BOOK_CONTROLS_HISTORY contains information about modifications made to book setup information in the Boo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabookcontrolshistory-11870.html> |
| 33 | `FA_BOOK_TRANSACTION_RATES_INT` | BOOK_TRANSACTION_RATE_ID | 17 | FA_BOOK_TRANSACTION_RATES_INT contains conversion rate information that Oracle Assets uses during the proce... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransactionratesint-11925.html> |
| 34 | `FA_BOOK_TRANSFERS_INT` | BOOK_TRANSFER_INTERFACE_ID | 124 | This table contains information for performing transfer between book transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransfersint-11926.html> |
| 35 | `FA_BOOK_TRANSFERS_OPTIONS` | TRANSFER_OPTION_ID | 64 | This table stores transfer transaction detail data of the source and destination asset book and transfer po... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransfersoptions-11927.html> |
| 36 | `FA_BOOK_TRANSFERS_POLICY` | TRANSFER_POLICY_ID | 52 | This table stores transfer pricing rule data and other transfer rules required to transfer assets from the ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransferspolicy-11928.html> |
| 37 | `FA_BOOK_TRANSFER_DISTS` | BOOK_TRANSFER_DIST_ID | 20 | This table contains asset distribution source and destination data for transfer between book transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransferdists-11795.html> |
| 38 | `FA_BULK_COMBINATIONS_GT` | INTERFACE_ID, USAGE_CODE | 38 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabulkcombinationsgt-11802.html> |
| 39 | `FA_CALENDAR_PERIODS` | CALENDAR_PERIOD_ID | 12 | FA_CALENDAR_PERIODS contains detail information for FA_CALENDAR_TYPES. The depreciation program uses this i... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facalendarperiods-11876.html> |
| 40 | `FA_CALENDAR_PERIODS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CALENDAR_PERIOD_ID | 15 | FA_CALENDAR_PERIODS contains detail information for FA_CALENDAR_TYPES. The depreciation program uses this i... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facalendarperiods-11877.html> |
| 41 | `FA_CALENDAR_TYPES` | CALENDAR_TYPE_ID | 28 | FA_CALENDAR_TYPES contains general information about depreciation calendars. Oracle Fusion Assets inserts a... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facalendartypes-11878.html> |
| 42 | `FA_CALENDAR_TYPES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CALENDAR_TYPE_ID | 31 | FA_CALENDAR_TYPES contains general information about depreciation calendars. Oracle Fusion Assets inserts a... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facalendartypes-11879.html> |
| 43 | `FA_CASH_GEN_UNITS` | CASH_GENERATING_UNIT_ID | 11 | FA_CASH_GEN_UNITS contains the cash generating units defined for the asset books. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facashgenunits-11803.html> |
| 44 | `FA_CASH_GEN_UNITS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CASH_GENERATING_UNIT_ID | 14 | FA_CASH_GEN_UNITS contains the cash generating units defined for the asset books. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facashgenunits-11805.html> |
| 45 | `FA_CATEGORIES_B` | CATEGORY_ID | 75 | FA_CATEGORIES_B stores information about your asset categories. This table provides default information whe... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoriesb-11728.html> |
| 46 | `FA_CATEGORIES_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CATEGORY_ID | 78 | FA_CATEGORIES_B stores information about your asset categories. This table provides default information whe... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoriesb-11734.html> |
| 47 | `FA_CATEGORIES_TL` | CATEGORY_ID, LANGUAGE | 10 | FA_CATEGORIES_TL contains translated description for columns in FA_CATEGORIES_B base table in multiple lang... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoriestl-11735.html> |
| 48 | `FA_CATEGORY_ACCOUNTS_GT` | — | 9 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoryaccountsgt-11736.html> |
| 49 | `FA_CATEGORY_ALIASES_B` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 47 | FA_CATEGORY_ALIASES_B contains asset category aliases that represent frequently used category combinations ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoryaliasesb-11737.html> |
| 50 | `FA_CATEGORY_ALIASES_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 50 | FA_CATEGORY_ALIASES_B contains asset category aliases that represent frequently used category combinations ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoryaliasesb-11738.html> |
| 51 | `FA_CATEGORY_ALIASES_TL` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE, LANGUAGE | 12 | FA_CATEGORY_ALIASES_TL contains asset category alias names in installed languages. Each row includes the as... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoryaliasestl-11739.html> |
| 52 | `FA_CATEGORY_BOOKS` | CATEGORY_BOOK_ID | 97 | FA_CATEGORY_BOOKS contains cost and reserve accounts for a book and category combination. A row inserted in... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategorybooks-11743.html> |
| 53 | `FA_CATEGORY_BOOKS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CATEGORY_BOOK_ID | 100 | FA_CATEGORY_BOOKS contains cost and reserve accounts for a book and category combination. A row inserted in... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategorybooks-11744.html> |
| 54 | `FA_CATEGORY_BOOK_DEFAULTS` | CATEGORY_BOOK_DEFAULT_ID | 101 | FA_CATEGORY_BOOK_DEFAULTS contains the default depreciation rules that used for asset addition. A row is in... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategorybookdefaults-11740.html> |
| 55 | `FA_CATEGORY_BOOK_DEFAULTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CATEGORY_BOOK_DEFAULT_ID | 104 | FA_CATEGORY_BOOK_DEFAULTS contains the default depreciation rules that used for asset addition. A row is in... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategorybookdefaults-11742.html> |
| 56 | `FA_CEILINGS` | CEILING_ID | 28 | FA_CEILINGS contains detail information about the depreciation expense, depreciation cost, and Investment T... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faceilings-11748.html> |
| 57 | `FA_CEILINGS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CEILING_ID | 31 | FA_CEILINGS contains detail information about the depreciation expense, depreciation cost, and Investment T... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faceilings-11749.html> |
| 58 | `FA_CEILING_TYPES` | CEILING_TYPE_ID | 28 | FA_CEILING_TYPES contains the general information about the depreciation expense and cost ceilings. The det... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faceilingtypes-11745.html> |
| 59 | `FA_CEILING_TYPES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CEILING_TYPE_ID | 31 | FA_CEILING_TYPES contains the general information about the depreciation expense and cost ceilings. The det... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faceilingtypes-11747.html> |
| 60 | `FA_CONVENTIONS` | CONVENTION_TYPE_ID, START_DATE, END_DATE | 10 | FA_CONVENTIONS contains detailed information about the prorate conventions. Oracle Fusion Assets uses this ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faconventions-11771.html> |
| 61 | `FA_CONVENTIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CONVENTION_TYPE_ID, START_DATE, END_DATE | 13 | FA_CONVENTIONS contains detailed information about the prorate conventions. Oracle Fusion Assets uses this ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faconventions-11772.html> |
| 62 | `FA_CONVENTION_TYPES` | CONVENTION_TYPE_ID | 28 | FA_CONVENTION_TYPES contains general information about the prorate conventions. The detail information is s... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faconventiontypes-11767.html> |
| 63 | `FA_CONVENTION_TYPES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CONVENTION_TYPE_ID | 31 | FA_CONVENTION_TYPES contains general information about the prorate conventions. The detail information is s... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faconventiontypes-11770.html> |
| 64 | `FA_DEFERRED_DEPRN` | ASSET_ID, DISTRIBUTION_ID, TAX_BOOK_TYPE_CODE, TAX_PERIOD_COUNTER | 15 | FA_DEFERRED_DEPRN contains the deferred depreciation amounts calculated for each distribution of the assets... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeferreddeprn-11691.html> |
| 65 | `FA_DEFERRED_DEPRN_EVENTS` | ASSET_ID, TAX_BOOK_TYPE_CODE, TAX_PERIOD_COUNTER | 12 | FA_DEFERRED_DEPRN_EVENTS contains information about the deferred depreciation events created by the deferre... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeferreddeprnevents-11694.html> |
| 66 | `FA_DELETED_MASS_ADDITIONS` | MASS_ADDITION_ID | 485 | FA_DELETED_MASS_ADDITIONS contains information about the mass additions that are deleted for audit trail. T... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeletedmassadditions-11644.html> |
| 67 | `FA_DEPRN_BASIS_RULES` | DEPRN_BASIS_RULE_ID | 15 | FA_DEPRN_BASIS_RULES contains definitions of depreciable basis rules. Based on these definitions, Oracle Fu... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnbasisrules-11750.html> |
| 68 | `FA_DEPRN_DETAIL` | DISTRIBUTION_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 46 | FA_DEPRN_DETAIL contains the depreciation amounts that the depreciation program charges to the depreciation... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprndetail-11696.html> |
| 69 | `FA_DEPRN_DETAIL_H` | DISTRIBUTION_ID, BOOK_TYPE_CODE, PERIOD_COUNTER, DEPRN_RUN_ID | 48 | FA_DEPRN_DETAIL_H contains the depreciation information originally stored in FA_DEPRN_DETAIL for audit and ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprndetailh-11699.html> |
| 70 | `FA_DEPRN_EVENTS` | ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER, DEPRN_RUN_ID | 14 | FA_DEPRN_EVENTS contains information about the events created during each depreciation run and if applicabl... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnevents-11701.html> |
| 71 | `FA_DEPRN_EXTRACT` | DEPRN_EXTRACT_ID | 75 | FA_DEPRN_EXTRACT contains a denormalized and flattened representation of fixed assets and their depreciatio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnextract-11806.html> |
| 72 | `FA_DEPRN_OVERRIDE` | DEPRN_OVERRIDE_ID | 23 | FA_DEPRN_OVERRIDE contains depreciation information provided by users which overrides system calculated dep... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnoverride-11704.html> |
| 73 | `FA_DEPRN_PERIODS` | BOOK_TYPE_CODE, PERIOD_COUNTER | 16 | FA_DEPRN_PERIODS contains information about your depreciation periods. Oracle Fusion Assets uses this table... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnperiods-11871.html> |
| 74 | `FA_DEPRN_RULE_DETAILS` | DEPRN_BASIS_RULE_ID, DEPRN_RULE_DETAIL_ID | 19 | This table defines detailed information for depreciable basis rule. It contains the available combination o... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnruledetails-11752.html> |
| 75 | `FA_DEPRN_SUMMARY` | ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 61 | FA_DEPRN_SUMMARY contains depreciation information for the assets. Each time the depreciation program is ru... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnsummary-11706.html> |
| 76 | `FA_DEPRN_SUMMARY_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 64 | FA_DEPRN_SUMMARY contains depreciation information for the assets. Each time the depreciation program is ru... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnsummary-11707.html> |
| 77 | `FA_DEPRN_SUMMARY_H` | ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER, DEPRN_RUN_ID | 61 | FA_DEPRN_SUMMARY_H contains the depreciation information originally stored in FA_DEPRN_SUMMARY for audit an... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprnsummaryh-11708.html> |
| 78 | `FA_DEPRN_TAX_AUTHORITIES` | CODE, BOOK_TYPE_CODE | 65 | FA_DEPRN_TAX_AUTHORITIES stores tax-authority-level information required by Japanese Depreciable Assets Tax... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprntaxauthorities-11872.html> |
| 79 | `FA_DEPRN_TAX_AUTHORITIES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CODE, BOOK_TYPE_CODE | 68 | FA_DEPRN_TAX_AUTHORITIES stores tax-authority-level information required by Japanese Depreciable Assets Tax... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprntaxauthorities-11873.html> |
| 80 | `FA_DEPRN_TAX_NBVS_REP_T` | DEPRN_TAX_REP_NBV_ID | 21 | FA_DEPRN_TAX_NBVS_REP_T is used to track the previous reporting year's cost, the evaluated net book value (... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprntaxnbvsrept-11709.html> |
| 81 | `FA_DEPRN_TAX_REP_T` | REQUEST_ID, BOOK_TYPE_CODE, STATE, ASSET_ID, MINOR_CATEGORY | 37 | FA_DEPRN_TAX_REP_T is the Depreciable Assets Tax Reports interim table. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprntaxrept-11710.html> |
| 82 | `FA_DESCRIPTIVE_DETAILS_INT` | DESCRIPTIVE_DETAIL_ID | 127 | FA_DESCRIPTIVE_DETAILS_INT contains descriptive details information of assets which are used in the mass up... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadescriptivedetailsint-11895.html> |
| 83 | `FA_DISTRIBUTION_DEFAULTS` | DIST_SET_ID, DIST_DEFAULT_ID | 12 | FA_DISTRIBUTION_DEFAULTS contains the distribution set default details for each distribution set. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadistributiondefaults-11675.html> |
| 84 | `FA_DISTRIBUTION_DEFAULTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, DIST_SET_ID, DIST_DEFAULT_ID | 15 | FA_DISTRIBUTION_DEFAULTS contains the distribution set default details for each distribution set. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadistributiondefaults-11677.html> |
| 85 | `FA_DISTRIBUTION_HISTORY` | DISTRIBUTION_ID, BOOK_TYPE_CODE | 46 | FA_DISTRIBUTION_HISTORY contains information about the employee, location, and Accounting Flexfield values ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadistributionhistory-11807.html> |
| 86 | `FA_DISTRIBUTION_SETS` | DIST_SET_ID | 12 | FA_DISTRIBUTION_SETS contains header information for each distribution set. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadistributionsets-11678.html> |
| 87 | `FA_DISTRIBUTION_SETS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, DIST_SET_ID | 15 | FA_DISTRIBUTION_SETS contains header information for each distribution set. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadistributionsets-11679.html> |
| 88 | `FA_FISCAL_YEAR` | FISCAL_YEAR_NAME, FISCAL_YEAR | 27 | FA_FISCAL_YEAR contains information about fiscal years. Oracle Fixed Assets uses this table to define calen... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyear-11880.html> |
| 89 | `FA_FISCAL_YEAR_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FISCAL_YEAR_NAME, FISCAL_YEAR | 30 | FA_FISCAL_YEAR contains information about fiscal years. Oracle Fixed Assets uses this table to define calen... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyear-11881.html> |
| 90 | `FA_FISCAL_YEAR_TYPES_B` | FISCAL_YEAR_NAME | 23 | FA_FISCAL_YEAR_TYPES_B contains information about fiscal years. Oracle Fusion Assets uses this table to def... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyeartypesb-11882.html> |
| 91 | `FA_FISCAL_YEAR_TYPES_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FISCAL_YEAR_NAME | 26 | FA_FISCAL_YEAR_TYPES_B contains information about fiscal years. Oracle Fusion Assets uses this table to def... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyeartypesb-11884.html> |
| 92 | `FA_FISCAL_YEAR_TYPES_TL` | LANGUAGE, FISCAL_YEAR_NAME | 10 | FA_FISCAL_YEAR_TYPES_TL contains information about fiscal years for translation. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyeartypestl-11885.html> |
| 93 | `FA_FLAT_RATES` | METHOD_ID, FLAT_RATE_ID | 30 | FA_FLAT_RATES contains the annual depreciation rates the depreciation program uses to calculate depreciatio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faflatrates-11754.html> |
| 94 | `FA_FLAT_RATES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, METHOD_ID, FLAT_RATE_ID | 31 | FA_FLAT_RATES contains the annual depreciation rates the depreciation program uses to calculate depreciatio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faflatrates-11756.html> |
| 95 | `FA_FORMULAS` | METHOD_ID | 16 | FA_FORMULAS contains formulas used to calculate depreciation rates for formula-based methods. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faformulas-11757.html> |
| 96 | `FA_FORMULAS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, METHOD_ID | 17 | FA_FORMULAS contains formulas used to calculate depreciation rates for formula-based methods. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faformulas-11758.html> |
| 97 | `FA_GROUP_REP_T` | — | 80 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fagrouprept-11711.html> |
| 98 | `FA_IMPAIRMENTS` | IMPAIRMENT_ID | 37 | FA_IMPAIRMENTS contains information about impairment transactions applied to assets or cash generating unit... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faimpairments-11808.html> |
| 99 | `FA_INTERFACE_MAPS` | LOAD_REQUEST_ID, INTERFACE_TYPE_CODE, ALTERNATE_ID1, ALTERNATE_ID2, ALTERNATE_ID3, ALTERNATE_ID4, ALTERNATE_ID5 | 14 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fainterfacemaps-11811.html> |
| 100 | `FA_INVENTORY` | INVENTORY_NAME | 10 | This table stores audit trail information for the asset physical inventory. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fainventory-11812.html> |
| 101 | `FA_INVENTORY_INT` | INVENTORY_NAME, INVENTORY_LINE_NUM | 82 | This table stores physical inventory data used to run the asset physical inventory comparison. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fainventoryint-11813.html> |
| 102 | `FA_INVOICE_TRANSACTIONS` | INVOICE_TRANSACTION_ID | 10 | FA_INVOICE_TRANSACTIONS tracks all the transactions you perform on invoice lines within Oracle Assets. . Or... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fainvoicetransactions-11814.html> |
| 103 | `FA_ITC_RATES` | ITC_AMOUNT_ID | 27 | FA_ITC_RATES contains the rates for the investment tax credits. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faitcrates-11149.html> |
| 104 | `FA_ITC_RECAPTURE_RATES` | ITC_RECAPTURE_ID | 27 | FA_ITC_RECAPTURE_RATES contains the recapture rates for the investment tax credits. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faitcrecapturerates-11815.html> |
| 105 | `FA_ITF_IMPAIRMENTS` | IMPAIRMENT_ID, ASSET_ID | 104 | FA_ITF_IMPAIRMENTS contains information about impairment transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faitfimpairments-11816.html> |
| 106 | `FA_LEASES` | LEASE_ID | 120 | FA_LEASES contains information about lease assets including whether they are operating or capital lease ass... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleases-11817.html> |
| 107 | `FA_LEASES_INT` | LEASE_INTERFACE_ID | 129 | FA_LEASES_INT is an interface table for creating leases. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleasesint-11914.html> |
| 108 | `FA_LEASE_AMORT_SCHEDULES` | LEASE_AMORT_SCHEDULE_ID | 92 | This table contains amortization schedules for each lease schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseamortschedules-11896.html> |
| 109 | `FA_LEASE_AMORT_SCHEDULES_INT` | LEASE_AMORT_SCH_INTERFACE_ID | 108 | This table contains amortization schedules for each lease schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseamortschedulesint-11897.html> |
| 110 | `FA_LEASE_BOOKS` | LEASE_ID, BOOK_TYPE_CODE, DATE_EFFECTIVE | 99 | This table contains book level information of lease. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleasebooks-11898.html> |
| 111 | `FA_LEASE_BOOKS_INT` | LEASE_BOOKS_INTERFACE_ID | 128 | This table contains book level information of lease. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleasebooksint-11899.html> |
| 112 | `FA_LEASE_EXPENSE_DETAIL` | LEASE_EXPENSE_DETAIL_ID | 72 | This table contains the lease interest expense and lease expense values for a leased asset for each period ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpensedetail-11900.html> |
| 113 | `FA_LEASE_EXPENSE_DETAIL_H` | LEASE_EXPENSE_DETAIL_ID | 71 | This table contains the lease expense and lease interest information originally stored in FA_LEASE_EXPENSE_... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpensedetailh-11901.html> |
| 114 | `FA_LEASE_EXPENSE_EVENTS` | LEASE_EXPENSE_EVENT_ID | 16 | This table contains information about the events created for lease expense and lease interest accounting an... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpenseevents-11902.html> |
| 115 | `FA_LEASE_EXPENSE_SUMMARY` | LEASE_EXPENSE_SUMMARY_ID | 75 | This table contains the lease interest expense and lease expense values for a leased asset for each period. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpensesummary-11903.html> |
| 116 | `FA_LEASE_EXPENSE_SUMMARY_H` | LEASE_EXPENSE_SUMMARY_ID | 68 | This table contains the lease expense and lease interest information originally stored in FA_LEASE_EXPENSE_... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpensesummaryh-11904.html> |
| 117 | `FA_LEASE_INVOICES` | LEASE_INVOICE_ID | 108 | This table contains the header details of each lease invoice. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseinvoices-11906.html> |
| 118 | `FA_LEASE_INVOICE_LINES` | LEASE_INVOICE_LINE_ID | 56 | This table contains Invoces for each lease. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseinvoicelines-11905.html> |
| 119 | `FA_LEASE_SCHEDULES` | LEASE_SCHEDULE_ID | 70 | This table contains lease schedule information of lease for lease and asset level. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseschedules-11910.html> |
| 120 | `FA_LEASE_SCHEDULES_INT` | LEASE_SCHEDULE_INTERFACE_ID | 128 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseschedulesint-11913.html> |
| 121 | `FA_LEASE_SCHEDULE_ITEMS` | LEASE_SCHEDULE_ITEM_ID | 72 | This table contains all the payment types and amounts for both lease and asset level schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleasescheduleitems-11908.html> |
| 122 | `FA_LEASE_SCHEDULE_ITEMS_INT` | LEASE_SCH_ITEMS_INTERFACE_ID | 86 | This table contains all the payment types and amounts for both leae and asset level schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleasescheduleitemsint-11909.html> |
| 123 | `FA_LEASE_SCH_INT` | LEASE_SCH_INTERFACE_ID | 77 | This table contains all the payment types and amounts for both lease and asset level schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseschint-11907.html> |
| 124 | `FA_LOCATIONS` | LOCATION_ID | 46 | FA_LOCATIONS contains valid location flexfield segment value combinations. Oracle Fusion Assets uses this t... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocations-11685.html> |
| 125 | `FA_LOCATIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, LOCATION_ID | 49 | FA_LOCATIONS contains valid location flexfield segment value combinations. Oracle Fusion Assets uses this t... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocations-11687.html> |
| 126 | `FA_LOCATIONS_PRTL` | LOCATION_ID | 3 | FA_LOCATIONS_PRTL contains valid location partial flexfield segment value combinations. This is just a dumm... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationsprtl-11688.html> |
| 127 | `FA_LOCATION_ALIASES_B` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 47 | FA_LOCATION_ALIASES_B contains location aliases that represent frequently used category combinations or par... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationaliasesb-11680.html> |
| 128 | `FA_LOCATION_ALIASES_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE | 50 | FA_LOCATION_ALIASES_B contains location aliases that represent frequently used category combinations or par... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationaliasesb-11681.html> |
| 129 | `FA_LOCATION_ALIASES_TL` | STRUCTURE_INSTANCE_NUMBER, SHORTHAND_ALIAS_CODE, LANGUAGE | 12 | FA_LOCATION_ALIASES_TL contains asset location alias names in installed languages. Each row includes the as... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationaliasestl-11682.html> |
| 130 | `FA_LOCATION_MAPPINGS` | LOCATION_MAPPING_ID | 54 | This table stores the location mapping between Assets and other models. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationmappings-11683.html> |
| 131 | `FA_LOCATION_MAPPINGS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, LOCATION_MAPPING_ID | 57 | This table stores the location mapping between Assets and other models. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationmappings-11684.html> |
| 132 | `FA_MASSADD_DISTRIBUTIONS` | MASSADD_DIST_ID | 77 | FA_MASSADD_DISTRIBUTIONS contains distribution information for each mass addition line. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassadddistributions-11657.html> |
| 133 | `FA_MASSADD_DISTRIBUTIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, MASSADD_DIST_ID | 80 | FA_MASSADD_DISTRIBUTIONS contains distribution information for each mass addition line. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassadddistributions-11659.html> |
| 134 | `FA_MASS_ADDITIONS` | MASS_ADDITION_ID | 512 | FA_MASS_ADDITIONS stores information about assets that you want to automatically add to Oracle Assets from ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassadditions-11646.html> |
| 135 | `FA_MASS_ADDITIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, MASS_ADDITION_ID | 515 | FA_MASS_ADDITIONS stores information about assets that you want to automatically add to Oracle Assets from ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassadditions-11655.html> |
| 136 | `FA_MASS_ADDITIONS_GT` | — | 175 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassadditionsgt-11656.html> |
| 137 | `FA_MASS_CHANGES` | MASS_CHANGE_ID | 71 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasschanges-11665.html> |
| 138 | `FA_MASS_CHANGES_REP_T` | — | 36 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasschangesrept-11666.html> |
| 139 | `FA_MASS_RECLASS` | MASS_RECLASS_ID | 109 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassreclass-11661.html> |
| 140 | `FA_MASS_RECLASS_REP_T` | — | 38 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassreclassrept-11662.html> |
| 141 | `FA_MASS_RETIREMENTS` | MASS_RETIREMENT_ID | 117 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassretirements-11774.html> |
| 142 | `FA_MASS_RET_REP_T` | — | 20 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassretrept-11773.html> |
| 143 | `FA_MASS_REVAL_REP_T` | — | 32 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famassrevalrept-11822.html> |
| 144 | `FA_MASS_TAX_ADJ_REP_T` | — | 18 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstaxadjrept-11823.html> |
| 145 | `FA_MASS_TRANSACTIONS` | MASS_TRANSACTION_ID | 206 | FA_MASS_TRANSACTIONS contains information about mass transaction requests. Oracle Fusion Assets stores basi... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstransactions-11824.html> |
| 146 | `FA_MASS_TRANSACTIONS_GT` | — | 13 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstransactionsgt-11826.html> |
| 147 | `FA_MASS_TRANSFERS` | MASS_TRANSFER_ID | 137 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstransfers-11929.html> |
| 148 | `FA_MASS_TRANSFERS_REP_T` | — | 12 | This is an obsolete table and not in use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstransfersrept-11930.html> |
| 149 | `FA_MASS_TRX_DETAILS` | — | 129 | FA_MASS_TRX_DETAILS contains the new transaction details for mass transaction requests. Oracle Fusion Asset... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famasstrxdetails-11827.html> |
| 150 | `FA_MC_ADJUSTMENTS` | SET_OF_BOOKS_ID, TRANSACTION_HEADER_ID, ADJUSTMENT_LINE_ID | 32 | FA_MC_ADJUSTMENTS contains information necessary for Oracle Fusion Assets to create journal entries to the ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcadjustments-11828.html> |
| 151 | `FA_MC_ASSET_INVOICES` | SET_OF_BOOKS_ID, SOURCE_LINE_ID | 127 | FA_MC_ASSET_INVOICES table contains accounts payable and purchasing information about assets in each report... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcassetinvoices-11829.html> |
| 152 | `FA_MC_BOOKS` | SET_OF_BOOKS_ID, TRANSACTION_HEADER_ID_IN | 181 | FA_MC_BOOKS contains currency and financial information about assets in each reporting book associated with... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcbooks-11830.html> |
| 153 | `FA_MC_BOOKS_RATES` | SET_OF_BOOKS_ID, TRANSACTION_HEADER_ID | 16 | FA_MC_BOOKS _RATES contains exchange rate information that Oracle Assets uses to convert transaction amount... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcbooksrates-11831.html> |
| 154 | `FA_MC_BOOKS_SUMMARY` | SET_OF_BOOKS_ID, ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 132 | FA_MC_BOOKS_SUMMARY contains currency and financial information about asset depreciation in each reporting ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcbookssummary-11832.html> |
| 155 | `FA_MC_BOOK_CONTROLS` | SET_OF_BOOKS_ID, BOOK_TYPE_CODE | 26 | FA_MC_BOOK_CONTROLS table contains control information that affects all assets in a reporting depreciation ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcbookcontrols-11874.html> |
| 156 | `FA_MC_CONVERSION_HISTORY` | SET_OF_BOOKS_ID, BOOK_TYPE_CODE | 17 | FA_MC_CONVERSION_HISTORY contains information about the conversion of asset transactions in a primary asset... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcconversionhistory-11833.html> |
| 157 | `FA_MC_CONVERSION_RATES` | SET_OF_BOOKS_ID, BOOK_TYPE_CODE, ASSET_ID | 16 | FA_MC_CONVERSION_RATES contains exchange rate information to convert assets from primary to reporting books... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcconversionrates-11834.html> |
| 158 | `FA_MC_CONVERSION_RATES_INT` | CONVERSION_RATE_ID | 21 | FA_MC_CONVERSION_RATES_INT contains exchange rate information to convert existing asset transaction in the ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcconversionratesint-11835.html> |
| 159 | `FA_MC_DEFERRED_DEPRN` | SET_OF_BOOKS_ID, ASSET_ID, DISTRIBUTION_ID, TAX_BOOK_TYPE_CODE, TAX_PERIOD_COUNTER | 16 | FA_MC_DEFERRED_DEPRN contains currency and financial information about deferred depreciation amounts per as... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeferreddeprn-11712.html> |
| 160 | `FA_MC_DEPRN_DETAIL` | SET_OF_BOOKS_ID, DISTRIBUTION_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 57 | FA_MC_DEPRN_DETAIL contains currency and financial information about asset depreciation in each reporting b... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeprndetail-11713.html> |
| 161 | `FA_MC_DEPRN_DETAIL_H` | SET_OF_BOOKS_ID, DISTRIBUTION_ID, BOOK_TYPE_CODE, PERIOD_COUNTER, DEPRN_RUN_ID | 49 | FA_MC_DEPRN_DETAIL_H contains the depreciation information originally stored in FA_DEPRN_DETAIL for audit a... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeprndetailh-11714.html> |
| 162 | `FA_MC_DEPRN_PERIODS` | SET_OF_BOOKS_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 17 | FA_MC_DEPRN_PERIODS contains information about your depreciation periods for each reporting book. It is an ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeprnperiods-11875.html> |
| 163 | `FA_MC_DEPRN_SUMMARY` | SET_OF_BOOKS_ID, ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER | 61 | FA_MC_DEPRN_SUMMARY contains currency and financial information about asset depreciation in each reporting ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeprnsummary-11715.html> |
| 164 | `FA_MC_DEPRN_SUMMARY_H` | SET_OF_BOOKS_ID, ASSET_ID, BOOK_TYPE_CODE, PERIOD_COUNTER, DEPRN_RUN_ID | 62 | FA_MC_DEPRN_SUMMARY_H contains the depreciation information originally stored in FA_MC_DEPRN_SUMMARY for au... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcdeprnsummaryh-11716.html> |
| 165 | `FA_MC_IMPAIRMENTS` | SET_OF_BOOKS_ID, IMPAIRMENT_ID | 38 | FA_MC_IMPAIRMENTS contains information about impairment transactions for each reporting book. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcimpairments-11836.html> |
| 166 | `FA_MC_ITF_IMPAIRMENTS` | SET_OF_BOOKS_ID, IMPAIRMENT_ID, ASSET_ID | 103 | FA_MC_ITF_IMPAIRMENTS contains information about impairment transactions for each reporting book. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcitfimpairments-11837.html> |
| 167 | `FA_MC_LEASE_AMORT_SCHEDULES` | LEDGER_ID, LEASE_AMORT_SCHEDULE_ID | 89 | This table contains amortization schedules for each lease schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseamortschedules-11915.html> |
| 168 | `FA_MC_LEASE_BOOKS` | LEDGER_ID, LEASE_ID, BOOK_TYPE_CODE, DATE_EFFECTIVE | 100 | Table to store book level information for the lease. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleasebooks-11916.html> |
| 169 | `FA_MC_LEASE_EXPENSE_DETAIL` | LEDGER_ID, LEASE_EXPENSE_DETAIL_ID | 73 | This table contains lease expense details for each asset associated to lease at distribution level. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseexpensedetail-11917.html> |
| 170 | `FA_MC_LEASE_EXPENSE_DETAIL_H` | LEDGER_ID, LEASE_EXPENSE_DETAIL_ID | 73 | This table contains the history of lease expense and lease interest information for audit and inquiry purpo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseexpensedetailh-11918.html> |
| 171 | `FA_MC_LEASE_EXPENSE_SUMMARY` | LEDGER_ID, LEASE_EXPENSE_SUMMARY_ID | 74 | This table contains lease expense details for each asset associated to lease. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseexpensesummary-11919.html> |
| 172 | `FA_MC_LEASE_EXPENSE_SUMMARY_H` | LEDGER_ID, LEASE_EXPENSE_SUMMARY_ID | 74 | This table contains the history of lease expense and lease interest information for audit and inquiry purpo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseexpensesummaryh-11920.html> |
| 173 | `FA_MC_LEASE_SCHEDULES` | LEDGER_ID, LEASE_SCHEDULE_ID | 73 | This table contains lease schedule information of lease for lease and asset level. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleaseschedules-11922.html> |
| 174 | `FA_MC_LEASE_SCHEDULE_ITEMS` | LEDGER_ID, LEASE_SCHEDULE_ITEM_ID | 73 | This table contains all the payment types and amounts for both lease and asset level schedule. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcleasescheduleitems-11921.html> |
| 175 | `FA_MC_MASS_RATES` | SET_OF_BOOKS_ID, MASS_ADDITION_ID | 14 | FA_MC_MASS _RATES contains exchange rate information that Oracle Fusion Assets uses during the mass additio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcmassrates-11660.html> |
| 176 | `FA_MC_RETIREMENTS` | SET_OF_BOOKS_ID, RETIREMENT_ID | 71 | FA_MC_RETIREMENTS contains currency and financial information about asset retirements in each reporting boo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcretirements-11775.html> |
| 177 | `FA_MC_REVALUATIONS` | SET_OF_BOOKS_ID, TRANSACTION_HEADER_ID | 48 | FA_MC_REVALUATIONS stores revaluation transaction related information at asset level in each reporting book... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famcrevaluations-11838.html> |
| 178 | `FA_METHODS` | METHOD_ID | 89 | FA_METHODS contains information on depreciation methods. The depreciation program uses this table to identi... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famethods-11759.html> |
| 179 | `FA_METHODS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, METHOD_ID | 90 | FA_METHODS contains information on depreciation methods. The depreciation program uses this table to identi... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/famethods-11764.html> |
| 180 | `FA_PARALLEL_WORKERS` | — | 27 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faparallelworkers-11839.html> |
| 181 | `FA_PENDING_TRANSACTION_SUMMARY` | — | 11 | This table stores information of the count of pending financial transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fapendingtransactionsummary-11840.html> |
| 182 | `FA_PERIODIC_PRODUCTION` | ASSET_ID, BOOK_TYPE_CODE, START_DATE, END_DATE | 41 | FA_PERIODIC_PRODUCTION contains information on periodic production details for assets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faperiodicproduction-11717.html> |
| 183 | `FA_PRICE_INDEXES` | PRICE_INDEX_ID | 36 | FA_PRICE_INDEXES contains header level information of price index. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fapriceindexes-11843.html> |
| 184 | `FA_PRICE_INDEXES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PRICE_INDEX_ID | 39 | FA_PRICE_INDEXES contains header level information of price index. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fapriceindexes-11845.html> |
| 185 | `FA_PRICE_INDEX_VALUES` | PRICE_INDEX_VALUE_ID | 40 | FA_PRICE_INDEX_VALUE stores value of indexes for various period ranges in calendar for a price index. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fapriceindexvalues-11841.html> |
| 186 | `FA_PRICE_INDEX_VALUES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PRICE_INDEX_VALUE_ID | 43 | FA_PRICE_INDEX_VALUE stores value of indexes for various period ranges in calendar for a price index. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fapriceindexvalues-11842.html> |
| 187 | `FA_PRODUCTION_INTERFACE` | ASSET_ID, START_DATE, END_DATE | 16 | FA_PRODUCTION_INTERFACE contains information on production details for assets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faproductioninterface-11718.html> |
| 188 | `FA_RATES` | METHOD_ID, YEAR, PERIOD_PLACED_IN_SERVICE | 13 | FA_RATES stores the annual depreciation rates used by the depreciation program to calculate depreciation fo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/farates-11765.html> |
| 189 | `FA_RATES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, METHOD_ID, YEAR, PERIOD_PLACED_IN_SERVICE | 14 | FA_RATES stores the annual depreciation rates used by the depreciation program to calculate depreciation fo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/farates-11766.html> |
| 190 | `FA_RETIREMENTS` | RETIREMENT_ID | 72 | FA_RETIREMENTS contains information about asset retirements. Oracle Fusion Assets inserts a row into this t... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faretirements-11779.html> |
| 191 | `FA_RETIREMENTS_T` | RETIREMENT_INTERFACE_ID | 132 | FA_RETIREMENTS_T contains temporary storage data for retirement transaction. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faretirementst-11780.html> |
| 192 | `FA_RETIREMENT_DISTS_T` | RETIREMENT_INTERFACE_ID, LINE_ID | 53 | FA_RETIREMENT_DISTS_T contains asset distribution details for unit retirements entered in the retirements i... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faretirementdistst-11778.html> |
| 193 | `FA_RET_SRC_LINES_T` | RETIREMENT_INTERFACE_ID, SOURCE_LINE_ID | 37 | FA_RET_SRC_LINES_T contains information of the source lines from retirement transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faretsrclinest-11777.html> |
| 194 | `FA_REVALUATIONS` | TRANSACTION_HEADER_ID | 54 | FA_REVALUATIONS stores revaluation transaction related information at asset level. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/farevaluations-11846.html> |
| 195 | `FA_RSV_LEDGER_REP_GT` | — | 23 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/farsvledgerrepgt-11719.html> |
| 196 | `FA_SCHEDULE16_REP_T` | SCHEDULE16_REP_ID | 67 | FA_SCHEDULE16_REP_T stores information required by Japanese Corporate Tax Schedule 16 Reports. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faschedule16rept-11847.html> |
| 197 | `FA_SYSTEM_CONTROLS` | COMPANY_NAME | 31 | FA_SYSTEM_CONTROLS contains system-wide controls that affect all your assets. This table consists of a sing... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fasystemcontrols-11886.html> |
| 198 | `FA_SYSTEM_CONTROLS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, COMPANY_NAME | 34 | FA_SYSTEM_CONTROLS contains system-wide controls that affect all your assets. This table consists of a sing... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fasystemcontrols-11887.html> |
| 199 | `FA_TRACK_MEMBERS_GT` | — | 32 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatrackmembersgt-11848.html> |
| 200 | `FA_TRANSACTION_HEADERS` | TRANSACTION_HEADER_ID, BOOK_TYPE_CODE | 91 | Oracle Assets inserts rows to FA_TRANSACTION_HEADERS each time you enter a transaction. TRANSACTION_TYPE_CO... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatransactionheaders-11849.html> |
| 201 | `FA_TRANSFERS_T` | TRANSFER_INTERFACE_ID | 88 | FA_TRANSFERS_T contains temporary storage data for asset transfer transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatransferst-11932.html> |
| 202 | `FA_TRANSFER_DISTS_T` | TRANSFER_INTERFACE_ID, LINE_ID | 82 | FA_TRANSFERS_DISTS_T contains temporary storage data of asset distribution for transfer transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatransferdistst-11931.html> |
| 203 | `FA_TRX_EXTRACT` | TRX_EXTRACT_ID | 64 | FA_TRX_EXTRACT contains a denormalized and flattened representation of fixed assets and their transactions.... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatrxextract-11852.html> |
| 204 | `FA_TRX_REFERENCES` | TRX_REFERENCE_ID | 27 | FA_TRX_REFERENCES contains information about inter-asset transactions where two or more dependent transacti... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatrxreferences-11853.html> |
| 205 | `FA_WARRANTIES` | WARRANTY_ID | 47 | FA_WARRANTIES contains information about asset warranties. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fawarranties-11855.html> |
| 206 | `FA_WHATIF_REP_T` | — | 36 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fawhatifrept-11720.html> |
| 207 | `FA_WORK_ORDER_HEADERS` | ORDER_HEADER_ID | 85 | FA_WORK_ORDER_HEADERS contains work orders that you want to add to assets. When adding a work order for an ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faworkorderheaders-11857.html> |
| 208 | `FA_WORK_ORDER_LINES` | ORDER_LINE_ID | 124 | FA_WORK_ORDER_LINES contains work order line information for each work order. Each row represents a work or... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faworkorderlines-11859.html> |
| 209 | `FA_XLA_EXT_HEADERS_B_GT` | EVENT_ID | 48 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faxlaextheadersbgt-11861.html> |
| 210 | `FA_XLA_EXT_LINES_B_GT` | EVENT_ID, LINE_NUMBER, LEDGER_ID | 348 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faxlaextlinesbgt-11862.html> |
| 211 | `FA_XLA_EXT_LINES_STG_GT` | EVENT_ID, TRANSACTION_HEADER_ID | 348 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faxlaextlinesstggt-11863.html> |
| 212 | `FA_XLA_EXT_LINES_TL_GT` | EVENT_ID, LINE_NUMBER, LEDGER_ID, LANGUAGE | 7 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faxlaextlinestlgt-11864.html> |

## 2. Views — oedmf chapter 3 Assets (19)

Query SQL and column list are in `views.json`. Base tables are derived from the published `Query`
(comma joins and subqueries handled; `base_tables_derived` is best-effort — the `Query` is the authority).

| # | View | Columns | Base tables (from Query) | Oracle page |
|---|---|---|---|---|
| 1 | `FA_ADDITIONS_VL` | 113 | `FA_ADDITIONS_B`, `FA_ADDITIONS_TL` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadditionsvl-3946.html> |
| 2 | `FA_ADJ_RATES_INT_V` | 17 | `FA_BOOK_TRANSACTION_RATES_INT` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faadjratesintv-3930.html> |
| 3 | `FA_ASSET_KEY_ALIASES_VL` | 50 | `FA_ASSET_KEY_ALIASES_B`, `FA_ASSET_KEY_ALIASES_TL` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetkeyaliasesvl-3931.html> |
| 4 | `FA_ASSET_RETIREMENTS_V` | 73 | `FA_TRANSACTION_HEADERS`, `FA_RETIREMENTS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassetretirementsv-3936.html> |
| 5 | `FA_ASSET_TRANSFER_V` | 16 | `FA_DISTRIBUTION_HISTORY`, `FA_TRANSACTION_HEADERS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faassettransferv-3947.html> |
| 6 | `FA_BOOK_TRANSFER_RATES_INT_V` | 17 | `FA_BOOK_TRANSACTION_RATES_INT` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fabooktransferratesintv-3948.html> |
| 7 | `FA_CATEGORIES_VL` | 76 | `FA_CATEGORIES_TL`, `FA_CATEGORIES_B` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoriesvl-3933.html> |
| 8 | `FA_CATEGORY_ALIASES_VL` | 47 | `FA_CATEGORY_ALIASES_B`, `FA_CATEGORY_ALIASES_TL` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facategoryaliasesvl-3934.html> |
| 9 | `FA_CAT_CONTEXT_VALUES_V` | 2 | `FND_KF_STRUCTURES_B`, `FND_KF_SEGMENTS_B`, `FA_CATEGORIES_B` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/facatcontextvaluesv-3935.html> |
| 10 | `FA_DEFERRED_DEPRN_EVENTS_V` | 10 | `FA_DEFERRED_DEPRN_EVENTS`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeferreddeprneventsv-3937.html> |
| 11 | `FA_DEPRN_EVENTS_V` | 9 | `FA_DEPRN_EVENTS`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fadeprneventsv-3938.html> |
| 12 | `FA_FISCAL_YEAR_TYPES_VL` | 24 | `FA_FISCAL_YEAR_TYPES_B`, `FA_FISCAL_YEAR_TYPES_TL` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fafiscalyeartypesvl-3945.html> |
| 13 | `FA_INVOICE_TRANSFERS_V` | 13 | `FA_TRX_REFERENCES`, `FA_INVOICE_TRANSACTIONS`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fainvoicetransfersv-3939.html> |
| 14 | `FA_LEASE_EXPENSE_EVENTS_V` | 10 | `FA_LEASE_EXPENSE_EVENTS`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/faleaseexpenseeventsv-3940.html> |
| 15 | `FA_LOCATION_ALIASES_VL` | 47 | `FA_LOCATION_ALIASES_B`, `FA_LOCATION_ALIASES_TL` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falocationaliasesvl-3932.html> |
| 16 | `FA_LOOKUP_TYPES` | 3 | `FND_LOOKUP_TYPES_VL`, `FND_APPLICATION` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falookuptypes-3941.html> |
| 17 | `FA_LOOKUP_VALUES` | 7 | `FND_LOOKUP_VALUES`, `FND_LOOKUP_TYPES`, `FND_APPLICATION` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/falookupvalues-3942.html> |
| 18 | `FA_RESERVE_TRANSFERS_V` | 13 | `FA_TRX_REFERENCES`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fareservetransfersv-3943.html> |
| 19 | `FA_TRANSACTIONS_V` | 10 | `FA_TRANSACTION_HEADERS`, `FA_ADDITIONS_B`, `FA_ADDITIONS_TL`, `FA_DEPRN_PERIODS`, `FA_BOOK_CONTROLS` | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/fatransactionsv-3944.html> |

## 3. REST resources — farfa (26D)

`rest-endpoints.html` lists **2** Assets resources: two List-of-Values resources.
No Assets transactional/business resource (e.g. a fixed-assets or depreciation collection) is published in the 26D Financials REST book.

### `fixedAssetBooksLOV` — List of Values/Asset Books List of Values

The asset books list of values resource is used to query the books setup in Assets.

| Operation | Method | Path | Doc |
|---|---|---|---|
| Get all asset books | GET | `/fscmRestApi/resources/11.13.18.05/fixedAssetBooksLOV` | <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-fixedassetbookslov-get.html> |
| Get an asset book | GET | `/fscmRestApi/resources/11.13.18.05/fixedAssetBooksLOV/{fixedAssetBooksLOVUniqID}` | <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-fixedassetbookslov-fixedassetbookslovuniqid-get.html> |

Attributes (from the published response schema):

| Attribute | Type | Title | Description | Queryable |
|---|---|---|---|---|
| `AllowPhysicalInventoryFlag` | boolean | — | Indicates whether physical inventory is enabled for the asset book. | yes |
| `BookClass` | string | Book Class | Classification of the asset book as either Corporate or Tax. | yes |
| `BookTypeCode` | string | Name | Name of the asset book. | yes |
| `CurrencyCode` | string | — | Currency code of the asset book. | yes |
| `DateIneffective` | string(date) | Inactive On | Date when the asset book becomes inactive. | yes |
| `DeprnCalendar` | string | Depreciation Calendar | Name of the depreciation calendar. | yes |
| `GlPostingAllowedFlag` | boolean | Allow ledger posting | Option that indicates whether posting accounting entries to the ledger is enabled. | yes |
| `Name` | string | Name | Name of the ledger. | yes |
| `links` | array | Links | The link relations associated with the resource instance. | — |

### `fixedAssetCategoriesLOV` — List of Values/Asset Categories List of Values

This list of values includes the asset categories set up in Oracle Assets. An asset category is a classification used to group similar assets and define shared information, such as the depreciation method and the prorate convention.

| Operation | Method | Path | Doc |
|---|---|---|---|
| Get all asset categories | GET | `/fscmRestApi/resources/11.13.18.05/fixedAssetCategoriesLOV` | <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-fixedassetcategorieslov-get.html> |
| Get an asset category | GET | `/fscmRestApi/resources/11.13.18.05/fixedAssetCategoriesLOV/{fixedAssetCategoriesLOVUniqID}` | <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-fixedassetcategorieslov-fixedassetcategorieslovuniqid-get.html> |

Attributes (from the published response schema):

| Attribute | Type | Title | Description | Queryable |
|---|---|---|---|---|
| `EnabledFlag` | string | — | Indicates whether the asset category is enabled. | yes |
| `EndDateActive` | string(date) | — | The date when the asset category becomes inactive. | yes |
| `StartDateActive` | string(date) | — | The date on which the asset category becomes active. | yes |
| `_CATEGORY_ID` | integer(int64) | — | The unique identifier of the asset category combinations. | yes |
| `_STRUCTURE_INSTANCE_NUMBER` | integer | — | The unique number that links the structure instance to the structure. | yes |
| `links` | array | Links | The link relations associated with the resource instance. | — |

## 4. Business objects — fabof (26D)

47 Assets business objects. Full field lists (name, type, label, description, properties) are in `business_objects.json`.

| Business object | Business view | Business object description | Fields | Oracle page |
|---|---|---|---|---|
| `AssetDeferredDepreciationDetail` | `assetDeferredDepreciationDetailsExtract` | A deferred depreciation detail stores information about deferred depreciation amounts calculated for each d... | 10 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_AssetDeferredDepreciationDetail.html> |
| `AssetPeriodicDepreciationDetail` | `assetPeriodicDepreciationDetailsExtract` | The periodic depreciation detail stores the depreciation amount for each of the assets in the asset book ca... | 35 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_AssetPeriodicDepreciationDetail.html> |
| `AssetPeriodicDepreciationSummary` | `assetPeriodicDepreciationSummariesExtract` | A periodic depreciation summary history shows depreciation information used to audit and inquire on transac... | 46 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_AssetPeriodicDepreciationSummary.html> |
| `ReportingBookAssetDeferredDepreciationDetail` | `reportingBookAssetDeferredDepreciationDetailsExtract` | A deferred depreciation detail stores information about deferred depreciation amounts calculated for each d... | 11 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_ReportingBookAssetDeferredDepreciationDetail.html> |
| `ReportingBookAssetPeriodicDepreciationDetail` | `reportingBookAssetPeriodicDepreciationDetailsExtract` | The periodic depreciation detail stores the depreciation amount for each of the assets in the reporting ass... | 44 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_ReportingBookAssetPeriodicDepreciationDetail.html> |
| `ReportingBookAssetPeriodicDepreciationSummary` | `reportingBookAssetPeriodicDepreciationSummariesExtract` | The periodic depreciation summary stores the depreciation expense, year-to-date depreciation, depreciation ... | 48 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetDepreciation_ReportingBookAssetPeriodicDepreciationSummary.html> |
| `AssetAllSegmentsCategory` | `assetAllSegmentsCategoriesExtract` | The all segments category stores the flexfield segment values, category identifier, structure instance numb... | 22 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetAllSegmentsCategory.html> |
| `AssetAllSegmentsKey` | `assetAllSegmentsKeysExtract` | The all segments key stores the flexfield segment values of the asset key and key code combination identifi... | 20 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetAllSegmentsKey.html> |
| `AssetAllSegmentsLocation` | `assetAllSegmentsLocationsExtract` | The all segments location stores the flexfield segment values, location identifier, structure instance numb... | 17 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetAllSegmentsLocation.html> |
| `AssetBook` | `assetBooksExtract` | A book represents the grouping in which fixed assets of the entity are recorded, tracked, depreciated, repo... | 118 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetBook.html> |
| `AssetBookPeriod` | `assetBookPeriodsExtract` | A book period contains information about the depreciation period status, period open date, and period close... | 14 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetBookPeriod.html> |
| `AssetCalendar` | `assetCalendarsExtract` | A calendar contains depreciation calendar information, such as the fiscal year and the number of accounting... | 9 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetCalendar.html> |
| `AssetCalendarPeriod` | `assetCalendarPeriodsExtract` | Calendar periods contain the start and end date of the calendar period. The Calculate Depreciation process ... | 10 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetCalendarPeriod.html> |
| `AssetCashGeneratingUnit` | `assetCashGeneratingUnitsExtract` | A cash generating unit represents the smallest identifiable group of assets that generates cash inflows tha... | 9 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetCashGeneratingUnit.html> |
| `AssetCategoryBook` | `assetCategoryBooksExtract` | A category book contains the cost and reserve accounts for an asset book and the category combination. | 8 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetCategoryBook.html> |
| `AssetCategoryBookDefault` | `assetCategoryBookDefaultsExtract` | Depreciation rules defined for each asset category automatically default to asset addition and retirement t... | 56 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetCategoryBookDefault.html> |
| `AssetDepreciationCeiling` | `assetDepreciationCeilingsExtract` | A depreciation ceiling stores the depreciation expense, depreciation cost, and investment tax credit inform... | 9 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetDepreciationCeiling.html> |
| `AssetDepreciationMethod` | `assetDepreciationMethodsExtract` | A depreciation method contains the definitions for depreciation methods, such as the name, description, typ... | 19 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetDepreciationMethod.html> |
| `AssetFiscalYearDate` | `assetFiscalYearDatesExtract` | A fiscal year date stores the calendar and fiscal year in which the transaction occurs, including the start... | 9 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetFiscalYearDate.html> |
| `AssetPriceIndex` | `assetPriceIndexesExtract` | A price index measures how prices change over a period of time. They're used to revalue assets to their fai... | 7 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetPriceIndex.html> |
| `AssetProrateConvention` | `assetProrateConventionsExtract` | A prorate convention contains the date that maps a date placed in service to a prorate date for depreciatio... | 9 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetProrateConvention.html> |
| `AssetReportingBook` | `assetReportingBooksExtract` | A reporting book represents the secondary grouping in which fixed assets of the entity are recorded, tracke... | 14 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetReportingBook.html> |
| `AssetReportingBookPeriod` | `assetReportingBookPeriodsExtract` | A reporting book period contains information about the depreciation period status, period open date, and pe... | 15 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssetsSetup_AssetReportingBookPeriod.html> |
| `Asset` | `assetsExtract` | An asset contains the descriptive information such as units, asset type, tag number, manufacturer number, s... | 21 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_Asset.html> |
| `AssetAccountingLine` | `assetAccountingLinesExtract` | An accounting line contains journal entry lines for every asset transaction that has a financial impact on ... | 16 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetAccountingLine.html> |
| `AssetCategoryAndUnitHistory` | `assetCategoryAndUnitHistoriesExtract` | The category and unit history stores information about asset category changes, capitalizations, unit adjust... | 12 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetCategoryAndUnitHistory.html> |
| `AssetDistribution` | `assetDistributionsExtract` | The distribution history contains employee information, location information, and Accounting flexfield valu... | 11 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetDistribution.html> |
| `AssetFinancialDetail` | `assetFinancialDetailsExtract` | Financial detail transactions store the financial information and depreciation rules required for calculati... | 94 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetFinancialDetail.html> |
| `AssetImpairment` | `assetImpairmentsExtract` | An impairment transaction stores the impairment transaction details, such as the net selling price, value i... | 19 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetImpairment.html> |
| `AssetImpairmentDetail` | `assetImpairmentDetailsExtract` | Impairment details include the allocated impairment loss details, such as the net selling price, value in u... | 55 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetImpairmentDetail.html> |
| `AssetLease` | `assetLeasesExtract` | A lease stores information about assets that are leased, such as the lease terms, lessor, and whether the l... | 12 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetLease.html> |
| `AssetLeaseExpenseDetail` | `assetLeaseExpenseDetailsExtract` | A lease expense detail contains the lease interest expense and lease expense values for a leased asset for ... | 25 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetLeaseExpenseDetail.html> |
| `AssetLeaseExpenseSummary` | `assetLeaseExpenseSummariesExtract` | A lease expense summary contains the lease interest expense and lease expense values for a leased asset for... | 29 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetLeaseExpenseSummary.html> |
| `AssetPeriodicFinancialDetail` | `assetPeriodFinancialDetailsExtract` | A periodic financial detail stores information about group asset periodical financial information. It also ... | 96 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetPeriodicFinancialDetail.html> |
| `AssetRetirement` | `assetRetirementsExtract` | A retirement transaction stores information such as the retirement date, cost retired, retirement conventio... | 33 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetRetirement.html> |
| `AssetRevaluation` | `assetRevaluationsExtract` | A revaluation transaction contains the carrying value of a company's fixed asset or group of fixed assets t... | 47 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetRevaluation.html> |
| `AssetSourceLine` | `assetSourceLinesExtract` | A source line contains asset acquisition invoice information from source applications, such as Oracle Payab... | 28 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetSourceLine.html> |
| `AssetTransaction` | `assetTransactionsExtract` | A transaction stores addition, adjustment, transfer, retirement, CIP capitalization, and mass copy informat... | 15 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetTransaction.html> |
| `AssetTransactionBetweenAssetsHistory` | `assetTransactionBetweenAssetsHistoriesExtract` | A transaction between assets history contains information about interasset transactions, in which two or mo... | 16 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_AssetTransactionBetweenAssetsHistory.html> |
| `ReportingBookAssetAccountingLine` | `reportingBookAssetAccountingLinesExtract` | A reporting book accounting line contains journal entry lines for every asset transaction that has a financ... | 17 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetAccountingLine.html> |
| `ReportingBookAssetFinancialDetail` | `reportingBookAssetFinancialDetailsExtract` | Reporting book financial detail transactions store the financial information and depreciation rules require... | 90 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetFinancialDetail.html> |
| `ReportingBookAssetImpairment` | `reportingBookAssetImpairmentsExtract` | A reporting book impairment transaction stores the impairment transaction details, such as the net selling ... | 18 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetImpairment.html> |
| `ReportingBookAssetLeaseExpenseDetail` | `reportingBookAssetLeaseExpenseDetailsExtract` | A lease expense detail stores lease expense details for each asset associated with the lease at the distrib... | 26 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetLeaseExpenseDetail.html> |
| `ReportingBookAssetLeaseExpenseSummary` | `reportingBookAssetLeaseExpenseSummariesExtract` | A lease expense summary contains lease expense details for each asset associated with the lease in the repo... | 28 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetLeaseExpenseSummary.html> |
| `ReportingBookAssetRetirement` | `reportingBookAssetRetirementsExtract` | A retirement transaction stores information such as the retirement date, cost retired, retirement conventio... | 32 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetRetirement.html> |
| `ReportingBookAssetRevaluation` | `reportingBookAssetRevaluationsExtract` | A reporting book revaluation transaction contains the carrying value of a company's fixed asset or group of... | 41 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetRevaluation.html> |
| `ReportingBookAssetSourceLine` | `reportingBookAssetSourceLinesExtract` | A reporting book source line contains asset acquisition invoice information from source applications, such ... | 31 | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreFixedAssets_ReportingBookAssetSourceLine.html> |

**Business-object → table mapping:** the fabof pages give the business object, its business view,
the Data Source (Read-optimized data store) and field list — they do **not** name physical `FA_*` tables.
No table mapping is asserted here; it is an open question (see below).

## 5. Shared objects (Common Features)

Common `FND_*` objects referenced by Assets views (owned by Common Features, not Financials):

- `FND_APPLICATION`
- `FND_KF_SEGMENTS_B`
- `FND_KF_STRUCTURES_B`
- `FND_LOOKUP_TYPES`
- `FND_LOOKUP_TYPES_VL`
- `FND_LOOKUP_VALUES`

## 6. Open questions / to confirm on pod

1. **REST exposure is LOV-only in the 26D book.** Only `fixedAssetBooksLOV` and `fixedAssetCategoriesLOV` are published for Assets.
   Confirm on the pod (Step 7 `/describe`) whether any Assets business resource exists beyond the farfa book (e.g. a `fixedAssets` name);
   if not, the Assets module cannot be served end-to-end over the REST path this procedure assumes — a Step 7/12 finding, not a guess.
2. **Business-object ↔ table mapping.** `fabof` publishes business views over the read-optimized data store and does not name physical `FA_*` tables.
   Confirm the mapping from pod metadata (`ALL_VIEWS` / view `Query`, Step 10) before asserting any table per business object.
3. **17 tables publish no primary key** (mostly `*_GT` / `*_REP_T` / `*_T` staging and report tables):
   `FA_BALANCES_REP_GT`, `FA_CATEGORY_ACCOUNTS_GT`, `FA_GROUP_REP_T`, `FA_MASS_ADDITIONS_GT`, `FA_MASS_CHANGES_REP_T`, `FA_MASS_RECLASS_REP_T`, `FA_MASS_RET_REP_T`, `FA_MASS_REVAL_REP_T`, `FA_MASS_TAX_ADJ_REP_T`, `FA_MASS_TRANSACTIONS_GT`, `FA_MASS_TRANSFERS_REP_T`, `FA_MASS_TRX_DETAILS`, `FA_PARALLEL_WORKERS`, `FA_PENDING_TRANSACTION_SUMMARY`, `FA_RSV_LEDGER_REP_GT`, `FA_TRACK_MEMBERS_GT`, `FA_WHATIF_REP_T`.
   Confirm on pod whether they have keys not shown in the book (the book is the cited source; treat them as keyless until measured).
4. **Data security / visibility.** All 212 tables and 19 views are cited from the book only; no pod measurement yet (Steps 7–9).
5. **Report inventory (reports extract).** Not yet fetched — `reports.*` is produced in Step 27 (Financials report inventory).

## 7. Discovery verdict (Steps 7–12, 2026-12-17)

- **REST surface confirmed on pod:** only `fixedAssetBooksLOV` (52 rows) and
  `fixedAssetCategoriesLOV` (79 rows) — both `/describe` 200, LOV usage, no primaryKey.
  No transactional/business Assets resource is published (26D `farfa`) or exposed.
- **SQL:** all 231 documented chapter-3 objects exist in `FUSION` (as VIEWs); the asset
  register is `FA_ADDITIONS_B` (2,495 rows), depreciation `FA_DEPRN_SUMMARY` (177,182 rows),
  `FA_BOOK_CONTROLS` 52 = REST books, `FA_CATEGORIES_B` 79 = REST categories.
- **Verdict: REST-BLOCKED (LOV-ONLY)** — the Assets register/depreciation has no REST
  query target; SPIRE's entity path (MCP tool -> Fusion REST) cannot serve Assets.
  Full verdict: `evidence/w03_probe_VERDICT.md`.

## 8. SOAP discovery (Phase 2, 2026-12-18)

Source: `soap_operations.json` (built by `scripts/scrape_oeswf_soap.py` from the
`oeswf` 26D book, G59658-01) plus the pod service catalog probe
(`getAllServiceEndPoints` on `ServiceCatalogService`).

- **`oeswf` Assets pages: 5** — 1 service + 4 service data objects.
- **Service `Fixed Asset`** → `AddAssetService`
  (`{http://xmlns.oracle.com/apps/financials/assets/additions/addAssetService/}AddAssetService`),
  WSDL `/fscmService/AddAssetService?WSDL`, lifecycle Active.
  **One operation: `addAsset`** — request `assetDetails` (Fixed Asset Addition
  Interface), response `void`. **No get / find / query operation exists.**
- **SDOs:** Fixed Asset Addition Interface (111 attributes), Fixed Asset Addition
  Distribution Interface (6), Asset Category Global Descriptive Flexfield (4),
  Asset Invoice Global Descriptive Flexfield (4).
- **Pod catalog:** 319 services in total, 11 Financials, **1** asset-related
  (`AddAssetService`, LBO `FIN-Financials : FA-Assets : FA_ASSET-Fixed Asset`,
  Active). WSDL 200 for `AddAssetService`; 404 for `AssetService`,
  `FixedAssetService`, `AssetsService`, `AssetAdditionService`,
  `AssetRetirementService`.
- **Verdict: SOAP is write-only for Assets** — it can create a fixed asset and
  cannot answer any prompt. The route map records this on every object.

### 8.1 Read vs write — per service, not per protocol (measured 2026-12-18)

"Write-only" is a property of the **Assets service**, not of SOAP. The same pod
exposes other Financials SOAP services with read operations (WSDL operation
lists):

| Service | Operations | Kind |
|---|---|---|
| `AddAssetService` (Assets) | `addAsset` | **write only** |
| `InvoiceService` (Payables) | `getInvoiceStatus`, `findInvoiceStatus`, `getInvoiceInstallments`, `insertSingleHold`, `releaseSingleHold`, `cancelInvoice`, `updateInvoiceInstallments`, `createURLAttachment` | read + write |
| `CashPositionService` (Cash Management) | `getEntityList`, `getDfltObjAttrHints`, `getServiceLastUpdateTime`, `createManualDimMember` | read + write |
| `AccountCombinationService` (General Ledger) | `validateAndCreateAccounts` | write only |

The `oeswf` book documents the standard business-object operations (`get`,
`find`, `create`, `update`, `delete`, `process`) — a service has whichever of
them it publishes.

**REST read vs write.** The `farfa` book publishes business resources (listable
and keyed reads, plus writes) and **LOV** resources (read-only lookups). Assets
publishes only the two LOVs (`fixedAssetBooksLOV`, `fixedAssetCategoriesLOV` —
`/describe` `usage: "LOV"`, no primary key), so the Assets REST surface is
read-only by what is published, not because REST is read-only.

## 9. Compositions — local joins (Phase 3, 2026-12-18)

No single endpoint returns an asset together with its book's open period, so
those answers are **composed** from several allowed reads and joined in SPIRE.
The recipe is data in the KG (`kg_module_compose`, `kg_module_compose_leg`),
seeded by `scripts/sql/gen_module_compose_kg.py` →
`scripts/sql/modules/financials/assets_compose.sql`; executed by
`src/spire/mcp_server/tools/module_compose.py::run_composition`.

| Target | MCP tool | Legs | Key sets | max_calls | ttl |
|---|---|---|---|---|---|
| `AssetProfile` | `asset_profile` | `get_asset_information` + `get_asset_book_information` | `asset_id\|asset_number;book_type_code` | 6 | 0 |
| `AssetActivity` | `asset_activity` | + `get_asset_transaction_history` + `get_asset_retirement_history` (counts) | same | 10 | 0 |
| `BookOpenPeriod` | `books_open_period` | LIST `search_fixed_asset_books` → fan-out `get_asset_book_information` on `BookTypeCode` | `*` | 60 | 3600 |

Live-verified (`evidence/w03_phase3_compose_probe.json`): asset 100081 / US CORP
→ `COST 55750`, `DEPRN_RESERVE 47387.5`, `PERIOD_NAME DEC-26`; `TRANSACTION_COUNT
2`, `RETIREMENT_COUNT 0` (empty retirement leg disclosed, not fatal);
`BookOpenPeriod` limit 3 → 3 of 52 books, `truncated: true`, cached on the
second call.

**Recorded gap (measured):** no endpoint **lists assets**, so the asset register
and every search-by-attribute family stay GAP. The compositions answer per key;
key enumeration is the missing leg. Full record:
`../investigations/WINDOW03_PHASE3_COMPOSITION_INVESTIGATION.md`.

## 10. Prompt corpora and parser vocabulary (Phase 4, 2026-12-18)

| File | Prompts | Purpose |
|---|---|---|
| `prompts/financials/01_financials_smoke.txt` | 12 | baseline (unchanged) |
| `prompts/financials/02_financials_verify.txt` | 24 | baseline (unchanged) |
| `prompts/financials/03_financials_exhaust.txt` | 10 | baseline (unchanged) |
| `prompts/financials/financials_assets_depth.txt` | **180** | full-pipeline depth corpus: composed targets, gaps, refusals |
| `prompts/financials/financials_assets_matrix.txt` | 274 `EXPECT=` lines | parser matrix, complete over the 64 `kg_entity_tool` bindings |

Both new files are generated by `scripts/gen_phase4_assets_corpus.py`; the
prompt → expected-parse map is `prompts/financials/financials_assets_parse_map.json`.
The parser block (`src/spire/nl_parser/context/assets/b_assets.sysprompt`)
speaks ten targets — the seven primitive entities plus `AssetProfile`,
`AssetActivity`, `BookOpenPeriod` — and the recorded-gap rule:
`RECORDED GAP: <what was asked> — <measured reason>`, the reason read from
`kg_demand_family`. Full record:
`../investigations/WINDOW03_PHASE4_VOCABULARY_INVESTIGATION.md`.

## 11. Demand-coverage gate (Phase 5, 2026-12-18)

Command:

```bash
.venv/bin/python scripts/gate_demand_coverage.py --application Financials --module Assets
```

Measured result (`evidence/w03_phase5_gate.txt`), **exit 0 — GATE PASSED**:

| Measure | Value |
|---|---|
| dictionary objects | **231** |
| object-level route rows | 231 (every object has a verdict) |
| columns | 14,513 — **128 reachable** (10 objects) |
| column route kinds | `HANDLE/KEYED` 117, `REST/LIST` 11 |
| demand families | **47** — COVERED **0**, GAP **47** |
| violations | **0** |

Every one of the 47 Oracle report layouts is a recorded GAP with a measured
reason (the surface is two LOVs + five keyed handles, SOAP write-only; no
endpoint lists the register). None is "unknown" — a verdict other than
COVERED / GAP fails the gate, and so does a module with no families seeded at
all.

The gate's checks are the pure function `check_coverage(...)` in
`scripts/gate_demand_coverage.py`; `tests/test_gate_demand_coverage.py` (13
tests) covers each violation class on synthetic rows and asserts this measured
Assets state.
block (`src/spire/nl_parser/context/assets/b_assets.sysprompt`) now speaks ten
targets — seven primitive + `AssetProfile`, `AssetActivity`, `BookOpenPeriod` —
and the recorded-gap rule: `RECORDED GAP: <what was asked> — <measured reason>`,
the reason read from `kg_demand_family`. Full record:
`../investigations/WINDOW03_PHASE4_VOCABULARY_INVESTIGATION.md`.
