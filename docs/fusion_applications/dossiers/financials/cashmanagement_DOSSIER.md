# Financials — `cashmanagement` module dossier (26D)

Built at window **04_Financials-CashManagementModule** (branch
`CashManagement-FinancialsModule`, cut off `ModuleSupport-Integration` at
`c50f069`) following `ADDING_A_FUSION_APPLICATION.md` Step 6. This is the
Cash Management (**module 2**, workbook `Modules` row 6 / S.No 5) module —
Oracle chapter **6 Cash Management** of the Financials data-model book.

## Provenance

| Field | Value |
|---|---|
| Application | Financials (ERP) |
| Module | Cash Management (`cashmanagement`) |
| Release | 26D |
| Tables and Views book | *Tables and Views for Financials* (`oedmf`), doc ID **G59650-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm> |
| REST API book | *REST API for Oracle Fusion Cloud Financials* (`farfa`), doc ID **G57900-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html> |
| Business Objects book | *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), doc ID **G61322-01** — <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm> |
| SOAP book (not used by SPIRE) | *SOAP Web Services for Financials* (`oeswf`), doc ID **G59658-01** |
| Fetch date | 2026-12-18 |
| Machine-readable extracts | `tables.json` (140 CM objects), `views.json` (40 CM), `rest_resources.json` (18 CM), `reports.json` (+10 CM rows), `soap_operations.json` (Cash Management section), `pod_columns.csv`, `pod_objects.csv` — this directory |
| Scraper | `scripts/scrape_oedmf_chapter.py` (new in this window — see *Open gaps*) |

Counts read from the Oracle TOC / books on 2026-12-18 (not hardcoded from prior notes):
- `oedmf` chapter 6 Cash Management: **140 tables**, **40 views** (matches the workbook `Modules` row: Tables 140, Views 40).
- documented columns: **6,288** (tables 4,090 + views 2,198).
- pod `ALL_TAB_COLUMNS` probe (`evidence/w04_pod_columns.csv`): **6,309** columns for these objects — 21 of them POD-ONLY (not printed in `oedmf`), recorded per object in the dictionary seed.
- primary keys published: **128** of 140 tables; indexes **289** (152 Unique, 137 Non Unique); foreign keys **119** distinct child→parent edges (121 own outgoing rows, deduped on (child, columns, parent); the extract holds 226 rows because `oedmf` prints each edge on BOTH the child and the parent page).
- `farfa` (`rest-endpoints.html`): **18** Cash Management resources — 7 top-level collections, 7 child resources, 4 List-of-Values resources.

## Ownership split

All 180 `oedmf` chapter 6 objects are **Financials-owned**: schema `FUSION`, object owner `CE`. Views reference common `FND_*` / `HZ_*` tables (see *Shared objects*) — those are owned by Common Features and recorded here for dependency, not duplicated.

## 1. Tables — oedmf chapter 6 Cash Management (140)

Full column detail (name, datatype, length, precision, not-null, comments),
primary key, foreign keys, indexes, description and page URL are in
`tables.json`. Every row cites its Oracle object page.

| # | Table | PK | Columns | Description | Oracle page |
|---|---|---|---|---|---|
| 1 | `CE_ACCT_HISTORY` | ACCT_HISTORY_ID | 22 | CE_ACCT_HISTORY contains information about account history. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceaccthistory-11348.html> |
| 2 | `CE_ACCT_TRX_CREAT_RULES` | ACCT_TRX_CREATION_RULE_ID | 10 | CE_ACCT_TRX_CREAT_RULES contains information related to bank account transaction creation rules. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceaccttrxcreatrules-11271.html> |
| 3 | `CE_ACCT_TRX_CREAT_RULES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, ACCT_TRX_CREATION_RULE_ID | 13 | CE_ACCT_TRX_CREAT_RULES contains information related to bank account transaction creation rules. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceaccttrxcreatrules-11273.html> |
| 4 | `CE_AP_PM_DOC_CATEGORIES` | AP_PM_DOC_CATEGORY_ID | 10 | CE_AP_PM_DOC_CATEGORIES contains information about payment document categories and payment methods for bank... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceappmdoccategories-11274.html> |
| 5 | `CE_AP_PM_DOC_CATEGORIES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, AP_PM_DOC_CATEGORY_ID | 13 | CE_AP_PM_DOC_CATEGORIES contains information about payment document categories and payment methods for bank... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceappmdoccategories-11275.html> |
| 6 | `CE_BALANCE_ACCT_GROUP` | USER_GUID, GROUP_NAME | 9 | This table contains the details of the bank account groups defined by users | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebalanceacctgroup-11409.html> |
| 7 | `CE_BANK_ACCOUNTS` | BANK_ACCOUNT_ID | 151 | CE_BANK_ACCOUNTS contains Legal Entity Level bank account information. Each bank account must be affiliated... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccounts-11279.html> |
| 8 | `CE_BANK_ACCOUNTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, BANK_ACCOUNT_ID | 154 | CE_BANK_ACCOUNTS contains Legal Entity Level bank account information. Each bank account must be affiliated... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccounts-11292.html> |
| 9 | `CE_BANK_ACCOUNT_CASH_CCIDS` | BANK_ACCOUNT_ID, CASH_CCID | 13 | This table stores the cash account flexfield identifiers for bank accounts that use multiple cash accounts ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountcashccids-11276.html> |
| 10 | `CE_BANK_ACCOUNT_GRANTS` | GRANT_ID | 14 | CE_BANK_ACCOUNT_GRANTS contains information about bank account grants. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountgrants-11277.html> |
| 11 | `CE_BANK_ACCOUNT_GRANTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, GRANT_ID | 17 | CE_BANK_ACCOUNT_GRANTS contains information about bank account grants. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountgrants-11278.html> |
| 12 | `CE_BANK_ACCT_USES_ALL` | BANK_ACCT_USE_ID | 53 | CE_BANK_ACCT_USES_ALL contains Operating Unit level bank account use information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankacctusesall-11293.html> |
| 13 | `CE_BANK_ACCT_USES_ALL_` | LAST_UPDATE_DATE, BANK_ACCT_USE_ID | 55 | CE_BANK_ACCT_USES_ALL_ is the audit table for CE_BANK_ACCT_USES_ALL. CE_BANK_ACCT_USES_ALL contains Operati... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankacctusesall-11297.html> |
| 14 | `CE_BANK_BRANCH_IDENTIFIERS` | BANK_BRANCH_IDENTIFIER_ID | 28 | This table stores the information about the network specific identifiers of banks or branches | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankbranchidentifiers-11298.html> |
| 15 | `CE_BANK_BRANCH_IDENTIFIERS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, BANK_BRANCH_IDENTIFIER_ID | 31 | This table stores the information about the network specific identifiers of banks or branches | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankbranchidentifiers-11300.html> |
| 16 | `CE_BANK_VAL_GT` |  | 8 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankvalgt-11301.html> |
| 17 | `CE_BAT_TRANSFERS` | TRANSFER_ID | 70 | This table contains the details of the bank account transfer and ad hoc payment transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebattransfers-11267.html> |
| 18 | `CE_CASH_POOLS` | CASH_POOL_ID | 30 | This table stores the cash pools set up to aggregate bank account balances for the purpose of optimising in... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecashpools-11441.html> |
| 19 | `CE_CASH_POOLS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CASH_POOL_ID | 33 | This table stores the audit entries for cash pools set up to aggregate bank account balances. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecashpools-11443.html> |
| 20 | `CE_CASH_POOL_MEMBERS` | CASH_POOL_MEMBER_ID | 27 | This table stores the subsidiary members that comprise a cash pool. A member can be bank account or a neste... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecashpoolmembers-11440.html> |
| 21 | `CE_CASH_POOL_MEMBERS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CASH_POOL_MEMBER_ID | 30 | This table stores audit entries for the subsidiary members that comprise a cash pool. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecashpoolmembers-11442.html> |
| 22 | `CE_CHECKBOOKS` | CHECKBOOK_ID | 13 | CE_CHECKBOOKS contains information related to payment checkbook. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecheckbooks-11302.html> |
| 23 | `CE_CHECKBOOKS_` | LAST_UPDATE_DATE, CHECKBOOK_ID | 15 | CE_CHECKBOOKS_ is the audit table for CE_CHECKBOOKS. CE_CHECKBOOKS contains information related to payment ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecheckbooks-11303.html> |
| 24 | `CE_CLEARING_PARAMS_GT` |  | 10 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceclearingparamsgt-11349.html> |
| 25 | `CE_CONTACT_ASSIGNMENTS` | CONTACT_ASSIGNMENT_ID | 12 | CE_CONTACT_ASSIGNMENTS contains the information about the level (bank, branch, account) to which the contac... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecontactassignments-11304.html> |
| 26 | `CE_CP_BANK_ACCOUNT_DIM` | BANK_ACCOUNT_NAME, BANK_NAME | 10 | This table contains the bank account dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpbankaccountdim-11410.html> |
| 27 | `CE_CP_BANK_DIM` | BANK_NAME | 6 | This table contains the bank dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpbankdim-11412.html> |
| 28 | `CE_CP_CASH_POOL_DIM` | CASH_POOL_NAME, PARENT_CASH_POOL_NAME | 10 | This table stores the entries for cash pool dimension that are maintained for cash position and forecast data. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcashpooldim-11414.html> |
| 29 | `CE_CP_CUBE_DIMENSIONS` | CP_CUBE_DIMENSION_ID | 10 | This table contains the custom cube dimensions defined by users. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcubedimensions-11434.html> |
| 30 | `CE_CP_CUBE_DIMENSIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CP_CUBE_DIMENSION_ID | 13 | This table contains the custom cube dimensions defined by users. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcubedimensions-11436.html> |
| 31 | `CE_CP_CURRENCY_DIM` | CURRENCY_CODE | 6 | This table contains the currency dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcurrencydim-11415.html> |
| 32 | `CE_CP_CUSTOM_DIM` | DIMENSION_NAME, MEMBER_NAME | 7 | This table contains the custom dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcustomdim-11416.html> |
| 33 | `CE_CP_DIMENSION_MAPPING` | ORIGINAL_NAME, DIMENSION_COLUMN_NAME | 8 | This table stores the mapping of dimension member names that are greater than 80 characters or have Oracle ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpdimensionmapping-11417.html> |
| 34 | `CE_CP_DIMENSION_SOURCES` | CP_DIMENSION_SOURCE_ID | 13 | This table contains the source attributes that each dimension is mapped to. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpdimensionsources-11437.html> |
| 35 | `CE_CP_DIMENSION_SOURCES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CP_DIMENSION_SOURCE_ID | 16 | This table contains the source attributes that each dimension is mapped to. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpdimensionsources-11439.html> |
| 36 | `CE_CP_DRILLTHROUGHS` | APP_SHORT_NAME | 7 | This table contains the application short name. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpdrillthroughs-11418.html> |
| 37 | `CE_CP_FACTS` | CP_FACT_ID | 92 | This table contains the fact data to build the cube. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpfacts-11419.html> |
| 38 | `CE_CP_GL_PERIODS_DIM` | PERIOD_SET_NAME, PERIOD_NAME | 9 | This interface table contains the Fusion Financials GL periods dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpglperiodsdim-11420.html> |
| 39 | `CE_CP_LAST_JOB_RUNS` | SOURCE_JOB_NAME | 7 | This table contains the job name and time that ran last time. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecplastjobruns-11421.html> |
| 40 | `CE_CP_LEGAL_ENTITY_DIM` | LEGAL_ENTITY_NAME, LEGAL_ENTITY_REGION | 8 | This table contains the legal entity dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecplegalentitydim-11423.html> |
| 41 | `CE_CP_LEGAL_ENTITY_REGION_DIM` | LEGAL_ENTITY_REGION | 6 | This table contains the legal entity region dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecplegalentityregiondim-11425.html> |
| 42 | `CE_CP_OPTIONS` | CP_OPTION_ID | 16 | This table contains the cash positioning and forecasting data extraction start date. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptions-11446.html> |
| 43 | `CE_CP_OPTIONS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CP_OPTION_ID | 19 | This table contains the cash positioning and forecasting data extraction start date. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptions-11447.html> |
| 44 | `CE_CP_OPTION_TIME_DIMS` | CP_OPTION_TIME_DIM_ID | 9 | This table contains the accounting calendar used to create the time dimension for the cash positioning tran... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptiontimedims-11444.html> |
| 45 | `CE_CP_OPTION_TIME_DIMS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, CP_OPTION_TIME_DIM_ID | 12 | This table contains the accounting calendar used to create the time dimension for the cash positioning tran... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpoptiontimedims-11445.html> |
| 46 | `CE_CP_SOURCE_DIM` | SOURCE | 6 | This table contains the source dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpsourcedim-11426.html> |
| 47 | `CE_CP_SOURCE_SYSTEM_DIM` | SOURCE_SYSTEM | 6 | This table contains the application dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpsourcesystemdim-11427.html> |
| 48 | `CE_CP_STMT_HEADERS_INT` | CP_STMT_HEADER_ID | 81 | This interface table contains the bank statement header. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpstmtheadersint-11428.html> |
| 49 | `CE_CP_STMT_LINES_INT` | CP_STMT_LINE_ID | 37 | This interface table contains the bank statement line. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpstmtlinesint-11429.html> |
| 50 | `CE_CP_SYS_TRX_INT` | CP_SYS_TRX_ID | 48 | This interface table contains the system transaction. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpsystrxint-11430.html> |
| 51 | `CE_CP_TRANSACTION_TYPES_DIM` | TRANSACTION_TYPE | 6 | This table contains the transaction type dimension. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecptransactiontypesdim-11431.html> |
| 52 | `CE_CP_USER_ACCESS` | USER_NAME, BANK_ACCOUNT_NAME | 8 | This table contains the user name with access to bank account. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpuseraccess-11432.html> |
| 53 | `CE_CP_USER_ACCESS_INT` | USER_INTERFACE_ID | 10 | This interface table contains the user name with access to bank account. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpuseraccessint-11433.html> |
| 54 | `CE_CTRY_SPECIFIC_UI_RULES` | UI_RULE_ID | 17 | This table contains the metadata country specific display rules for each country. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cectryspecificuirules-11305.html> |
| 55 | `CE_EXTERNAL_RECON_INT` | RECON_SOURCE_CODE, SOURCE_ID, SOURCE_LINE_ID | 13 | This table is an interface table used to load grouping of bank statement lines and system transactions for ... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceexternalreconint-11350.html> |
| 56 | `CE_EXTERNAL_TRANSACTIONS` | EXTERNAL_TRANSACTION_ID | 58 | CE_EXTERNAL_TRANSACTIONS contains information related to external transactions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceexternaltransactions-11449.html> |
| 57 | `CE_EXT_TRX_INTERFACE` | EXT_TRX_INTERFACE_ID | 115 | CE_EXT_TRX_INTERFACE contains information related to external transactions that need to be loaded into ce_e... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceexttrxinterface-11448.html> |
| 58 | `CE_FINANCING_PROGRAMS_B` | FINANCING_PROGRAM_ID | 53 | This table contains information about financing program. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinancingprogramsb-11313.html> |
| 59 | `CE_FINANCING_PROGRAMS_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FINANCING_PROGRAM_ID | 54 | This table is the audit table for CE_FINANCING_PROGRAMS_B. CE_FINANCING_PROGRAMS_B contains information abo... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinancingprogramsb-11318.html> |
| 60 | `CE_FINANCING_PROGRAMS_TL` | FINANCING_PROGRAM_ID, LANGUAGE | 14 | This table is the translation table for CE_FINANCING_PROGRAMS_B. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinancingprogramstl-11319.html> |
| 61 | `CE_FINANCING_PROGRAMS_TL_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FINANCING_PROGRAM_ID, LANGUAGE | 15 | This table is the audit table for CE_FINANCING_PROGRAMS_TL. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinancingprogramstl-11320.html> |
| 62 | `CE_FIN_PROGRAM_CAMPAIGNS_B` | FINANCING_PROGRAM_CAMPAIGN_ID | 47 | This table contains financing program campaign Information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcampaignsb-11306.html> |
| 63 | `CE_FIN_PROGRAM_CAMPAIGNS_B_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FINANCING_PROGRAM_CAMPAIGN_ID | 50 | This table is the audit table for CE_FIN_PROGRAM_CAMPAIGNS_B. CE_FIN_PROGRAM_CAMPAIGNS_B contains financing... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcampaignsb-11307.html> |
| 64 | `CE_FIN_PROGRAM_CAMPAIGNS_TL` | FINANCING_PROGRAM_CAMPAIGN_ID, LANGUAGE | 11 | This table is the translation table for CE_FIN_PROGRAM_CAMPAIGNS_B. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcampaignstl-11308.html> |
| 65 | `CE_FIN_PROGRAM_CAMPAIGNS_TL_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FINANCING_PROGRAM_CAMPAIGN_ID, LANGUAGE | 14 | This table is the audit table for CE_FIN_PROGRAM_CAMPAIGNS_TL. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcampaignstl-11309.html> |
| 66 | `CE_FIN_PROGRAM_CONTROLS` | FIN_PROGRAM_CONTROL_ID | 16 | This table contains program control information for financing programs. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcontrols-11310.html> |
| 67 | `CE_FIN_PROGRAM_CONTROLS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FIN_PROGRAM_CONTROL_ID | 17 | CE_FIN_PROGRAM_CONTROLS contains program control information for financing programs. CE_FIN_PROGRAM_CONTROL... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcontrols-11311.html> |
| 68 | `CE_FIN_PROGRAM_LE_ASSOC` | FIN_PROGRAM_LE_ASSOC_ID | 38 | This table contains the relationship between financial programs and associated legal entities. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramleassoc-11312.html> |
| 69 | `CE_FIN_PROGRAM_LE_ASSOC_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, FIN_PROGRAM_LE_ASSOC_ID | 41 | This table is the audit table for CE_FIN_PROGRAM_LE_ASSOC. CE_FIN_PROGRAM_LE_ASSOC contains the relationshi... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramleassoc-11314.html> |
| 70 | `CE_FIN_PROGRAM_OFFERS` | FIN_PROGRAM_OFFER_ID | 53 | This table contains financing program offer information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramoffers-11315.html> |
| 71 | `CE_GL_ACCOUNTS_CCID` | BANK_ACCT_USE_ID | 25 | CE_GL_ACCOUNTS_CCID contains information about code combination identifiers per bank account use. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceglaccountsccid-11321.html> |
| 72 | `CE_GL_ACCOUNTS_CCID_` | LAST_UPDATE_DATE, BANK_ACCT_USE_ID | 27 | CE_GL_ACCOUNTS_CCID_ is the audit table for CE_GL_ACCOUNTS_CCID. CE_GL_ACCOUNTS_CCID contains information a... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceglaccountsccid-11322.html> |
| 73 | `CE_INDEX_BANKS` | BANK_PARTY_ID | 17 | This table contains bank information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceindexbanks-11324.html> |
| 74 | `CE_INDEX_BANK_BRANCHES` | BRANCH_PARTY_ID | 24 | This table contains bank branch information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceindexbankbranches-11323.html> |
| 75 | `CE_INSTRUMENT_ATTRIBUTES` | INSTRUMENT_ATTRIBUTE_ID | 19 | This table stores the information about the additional attributes associated to an entity that are specific... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceinstrumentattributes-11327.html> |
| 76 | `CE_JE_MAPPINGS` | JE_MAPPING_ID | 21 | CE_JE_MAPPINGS contains the journal entry mappings information for a given bank account. Each row in this t... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cejemappings-11452.html> |
| 77 | `CE_JE_MAPPINGS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, JE_MAPPING_ID | 24 | CE_JE_MAPPINGS contains the journal entry mappings information for a given bank account. Each row in this t... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cejemappings-11453.html> |
| 78 | `CE_JE_MESSAGES` | JE_MESSAGE_ID | 10 | CE_JE_MESSAGES contains the errors that occurred during the Journal Entry Creation program execution. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cejemessages-11451.html> |
| 79 | `CE_ORG_PROFILE_VAL_GT` |  | 138 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceorgprofilevalgt-11328.html> |
| 80 | `CE_PARSING_RULES` | PARSING_RULE_ID | 15 | CE_PARSING_RULES Contains information about parsing rules. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrules-11402.html> |
| 81 | `CE_PARSING_RULES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PARSING_RULE_ID | 18 | CE_PARSING_RULES Contains information about parsing rules. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrules-11404.html> |
| 82 | `CE_PARSING_RULE_SETS` | PARSING_RULE_SET_ID | 10 | CE_PARSING_RULE_SETS contains information about parsing rule sets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrulesets-11399.html> |
| 83 | `CE_PARSING_RULE_SETS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PARSING_RULE_SET_ID | 13 | CE_PARSING_RULE_SETS contains information about parsing rule sets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceparsingrulesets-11401.html> |
| 84 | `CE_PARTY_VAL_GT` |  | 32 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepartyvalgt-11329.html> |
| 85 | `CE_PAYEES` | PAYEE_ID | 12 | This table contains payee information used for ad hoc payments. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepayees-11269.html> |
| 86 | `CE_PAYEES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PAYEE_ID | 15 | This table contains payee information used for ad hoc payments. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepayees-11270.html> |
| 87 | `CE_PAYMENT_DOCUMENTS` | PAYMENT_DOCUMENT_ID | 37 | CE_PAYMENT_DOCUMENTS contains information related to payment documents. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepaymentdocuments-11330.html> |
| 88 | `CE_PAYMENT_DOCUMENTS_` | LAST_UPDATE_DATE, PAYMENT_DOCUMENT_ID | 39 | CE_PAYMENT_DOCUMENTS_ is the audit table for CE_PAYMENT_DOCUMENTS. CE_PAYMENT_DOCUMENTS contains informatio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepaymentdocuments-11333.html> |
| 89 | `CE_PAYMENT_INSTRUMENTS` | PAYMENT_INSTRUMENT_ID | 51 | This table stores the information of all the available payment instruments. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepaymentinstruments-11334.html> |
| 90 | `CE_PAYMENT_INSTRUMENTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PAYMENT_INSTRUMENT_ID | 54 | This table stores the information of all the available payment instruments. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepaymentinstruments-11337.html> |
| 91 | `CE_PGM_THIRD_PARTY_CAND_HIST` | PGM_THIRD_PARTY_CAND_HIST_ID | 46 | This table contains the change history for financing program candidates. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdpartycandhist-11338.html> |
| 92 | `CE_PGM_THIRD_PTY_CANDIDATES` | PGM_THIRD_PTY_CANDIDATE_ID | 60 | This table contains information related to third parties that are candidates for financing programs. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptycandidates-11339.html> |
| 93 | `CE_PGM_THIRD_PTY_CANDIDATES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PGM_THIRD_PTY_CANDIDATE_ID | 63 | This table is the audit table for CE_PGM_THIRD_PTY_CANDIDATES. CE_PGM_THIRD_PTY_CANDIDATES contains informa... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptycandidates-11340.html> |
| 94 | `CE_PGM_THIRD_PTY_ENROLLMENT` | PGM_THIRD_PARTY_ENROLLMENT_ID | 43 | ce_pgm_third_pty_enrollment stores information about third parties enrolled into various financing programs. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptyenrollment-11341.html> |
| 95 | `CE_PGM_THIRD_PTY_ENROLLMENT_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PGM_THIRD_PARTY_ENROLLMENT_ID | 46 | ce_pgm_third_pty_enrollment_ is the audit table for ce_pgm_third_pty_enrollment. ce_pgm_third_pty_enrollmen... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptyenrollment-11342.html> |
| 96 | `CE_PGM_THIRD_PTY_LE_ASSOC` | PGM_THIRD_PTY_LE_ASSOC_ID | 37 | This table contains the relationship between third parties enrolled into a financial program and applicable... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptyleassoc-11343.html> |
| 97 | `CE_PGM_THIRD_PTY_LE_ASSOC_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PGM_THIRD_PTY_LE_ASSOC_ID | 40 | This table is the audit table for CE_PGM_THIRD_PTY_LE_ASSOC. CE_PGM_THIRD_PTY_LE_ASSOC contains the relatio... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepgmthirdptyleassoc-11344.html> |
| 98 | `CE_PMT_INSTR_BU_ASSIGNMENTS` | PMT_INSTR_BU_ASSIGNMENT_ID | 33 | This table stores the information about the operating units associated to a payment instrument | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepmtinstrbuassignments-11345.html> |
| 99 | `CE_PMT_INSTR_BU_ASSIGNMENTS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, PMT_INSTR_BU_ASSIGNMENT_ID | 36 | This table stores the information about the operating units associated to a payment instrument | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepmtinstrbuassignments-11346.html> |
| 100 | `CE_RECON_EXCEPTIONS` | RECON_EXCEPTION_ID | 15 | CE_RECON_EXCEPTIONS contains information about reconciliation exceptions. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconexceptions-11351.html> |
| 101 | `CE_RECON_EXCEPTIONS_GT` |  | 8 | This global temporary table is used in Auto Reconciliation program to temporarily store the auto reconcilia... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconexceptionsgt-11355.html> |
| 102 | `CE_RECON_HISTORY` | RECON_HISTORY_ID | 13 | CE_RECON_HISTORY contains information about reconciliation history. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconhistory-11356.html> |
| 103 | `CE_RECON_HISTORY_GT` |  | 11 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconhistorygt-11358.html> |
| 104 | `CE_RECON_HISTORY_ITEMS` | RECON_HISTORY_ITEM_ID | 13 | CE_RECON_HISTORY_ITEMS contains information about reconciliation history items. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconhistoryitems-11359.html> |
| 105 | `CE_RECON_HISTORY_UNRECON_GT` |  | 1 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconhistoryunrecongt-11361.html> |
| 106 | `CE_RECON_MATCHING_RULES` | RECON_MATCHING_RULE_ID | 27 | CE_RECON_MATCHING_RULES contains reconciliation matching rules that are used during automatic reconciliation. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconmatchingrules-11454.html> |
| 107 | `CE_RECON_MATCHING_RULES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, RECON_MATCHING_RULE_ID | 28 | CE_RECON_MATCHING_RULES contains reconciliation matching rules that are used during automatic reconciliation. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconmatchingrules-11456.html> |
| 108 | `CE_RECON_RULESETS` | RECON_RULESET_ID | 10 | CE_RECON_RULESETS contains the reconciliation rule sets. Reconciliation rule sets are used during automatic... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulesets-11461.html> |
| 109 | `CE_RECON_RULESETS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, RECON_RULESET_ID | 13 | CE_RECON_RULESETS contains the reconciliation rule sets. Reconciliation rule sets are used during automatic... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulesets-11462.html> |
| 110 | `CE_RECON_RULESET_ITEMS` | RECON_RULESET_ITEM_ID | 11 | CE_RECON_RULESET_ITEMS contains items that belong to reconciliation rule sets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulesetitems-11458.html> |
| 111 | `CE_RECON_RULESET_ITEMS_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, RECON_RULESET_ITEM_ID | 14 | CE_RECON_RULESET_ITEMS contains items that belong to reconciliation rule sets. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulesetitems-11460.html> |
| 112 | `CE_RECON_RULE_GROUPBYS` | RECON_RULE_GROUPBY_ID | 10 | CE_RECON_RULE_GROUPBYS contains the attribute grouping information for one to many, many to one, or many to... | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulegroupbys-11457.html> |
| 113 | `CE_RECON_STMTAGGR_GT` |  | 83 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconstmtaggrgt-11363.html> |
| 114 | `CE_RECON_STMT_GT` |  | 82 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconstmtgt-11362.html> |
| 115 | `CE_RECON_TOLERANCE_RULES` | RECON_TOLERANCE_RULE_ID | 19 | CE_RECON_TOLERANCE_RULES contains tolerance rule definitions. Tolerance rules are used during reconciliation. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cerecontolerancerules-11463.html> |
| 116 | `CE_RECON_TOLERANCE_RULES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, RECON_TOLERANCE_RULE_ID | 22 | CE_RECON_TOLERANCE_RULES contains tolerance rule definitions. Tolerance rules are used during reconciliation. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cerecontolerancerules-11464.html> |
| 117 | `CE_RECON_TXNSAGGR_GT` |  | 86 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cerecontxnsaggrgt-11365.html> |
| 118 | `CE_RECON_TXNS_GT` |  | 85 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cerecontxnsgt-11364.html> |
| 119 | `CE_RELATIONSHIP_VAL_GT` |  | 38 | This is a temporary table which is used internally by Oracle. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cerelationshipvalgt-11347.html> |
| 120 | `CE_STATEMENT_HEADERS` | STATEMENT_HEADER_ID | 56 | CE_STATEMENT_HEADERS contains the statement header information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestatementheaders-11366.html> |
| 121 | `CE_STATEMENT_HEADERS_INT` | STATEMENT_HEADER_INT_ID | 58 | CE_STATEMENT_HEADERS_INT contains information related to statement headers interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestatementheadersint-11368.html> |
| 122 | `CE_STATEMENT_LINES` | STATEMENT_LINE_ID | 83 | CE_STATEMENT_LINES contains information about statement lines. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestatementlines-11373.html> |
| 123 | `CE_STATEMENT_LINES_INT` | STATEMENT_LINE_INT_ID | 83 | CE_STATEMENT_LINES_INT contains information about statement lines data. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestatementlinesint-11377.html> |
| 124 | `CE_STMT_BALANCES` | STMT_BALANCE_ID | 13 | CE_STMT_BALANCES contains information about statement balances. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtbalances-11385.html> |
| 125 | `CE_STMT_BALANCES_INT` | STMT_BALANCE_INT_ID | 19 | CE_STMT_BALANCES_INT contains information about statement balance interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtbalancesint-11387.html> |
| 126 | `CE_STMT_BAL_AVALBTY` | STMT_BAL_AVALBTY_ID | 12 | CE_STMT_BAL_AVALBTY contains information related to bank balance distributed availability. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtbalavalbty-11383.html> |
| 127 | `CE_STMT_BAL_AVALBTY_INT` | STMT_BAL_AVALBTY_INT_ID | 14 | CE_STMT_BAL_AVALBTY_INT contains information about statement balance availability interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtbalavalbtyint-11384.html> |
| 128 | `CE_STMT_HDR_TOTALS_INT` | STMT_HDR_TOTALS_INT_ID | 21 | CE_STMT_HDR_TOTALS_INT contains information about statement header totals interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmthdrtotalsint-11390.html> |
| 129 | `CE_STMT_HDR_TOT_AVBTY_INT` | STMT_HDR_TOTALS_AVBTY_ID | 14 | CE_STMT_HDR_TOT_AVBTY_INT contains information about statement header total availability interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmthdrtotavbtyint-11389.html> |
| 130 | `CE_STMT_IMPORT_ERRORS` | STMT_IMPORT_ERROR_ID | 14 | CE_STMT_IMPORT_ERRORS contains information related to statement import errors. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtimporterrors-11392.html> |
| 131 | `CE_STMT_LINE_AVALBTY` | STMT_LINE_AVALBTY_ID | 11 | CE_STMT_LINE_AVALBTY contains information about statement line availability. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlineavalbty-11393.html> |
| 132 | `CE_STMT_LINE_AVALBTY_INT` | STMT_LINE_AVALBTY_INT_ID | 15 | CE_STMT_LINE_AVALBTY_INT contains information about statement line availability interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlineavalbtyint-11394.html> |
| 133 | `CE_STMT_LINE_BATCHES_INT` | STMT_LINE_BATCH_ID | 12 | CE_STMT_LINE_BATCHES_INT contains information about statement line batches interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlinebatchesint-11395.html> |
| 134 | `CE_STMT_LINE_CHARGES` | STMT_LINE_CHARGES_ID | 17 | CE_STMT_LINE_CHARGES contains information about statement line charges. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlinecharges-11396.html> |
| 135 | `CE_STMT_LINE_CHARGES_INT` | STMT_LINE_CHARGES_INT_ID | 18 | CE_STMT_LINE_CHARGES_INT contains information about statement line charges interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlinechargesint-11397.html> |
| 136 | `CE_STMT_LINE_DETAILS_INT` | STMT_LINE_DETAIL_INT_ID | 19 | CE_STMT_LINE_DETAILS_INT contains information about statement line details interface. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlinedetailsint-11398.html> |
| 137 | `CE_TRANSACTION_CODES` | TRANSACTION_CODE_ID | 14 | CE_TRANSACTION_CODES contains information on transaction codes. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cetransactioncodes-11405.html> |
| 138 | `CE_TRANSACTION_CODES_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, TRANSACTION_CODE_ID | 17 | CE_TRANSACTION_CODES contains information on transaction codes. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cetransactioncodes-11406.html> |
| 139 | `CE_TRX_TYPE_MAPPING` | TRX_TYPE_MAPPING_ID | 16 | CE_TRX_TYPE_MAPPING contains the transaction type for payment or receipt method mapping information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cetrxtypemapping-11407.html> |
| 140 | `CE_TRX_TYPE_MAPPING_` | LAST_UPDATE_DATE, LAST_UPDATED_BY, TRX_TYPE_MAPPING_ID | 17 | CE_TRX_TYPE_MAPPING contains the transaction type for payment or receipt method mapping information. | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cetrxtypemapping-11408.html> |

## 2. Views — oedmf chapter 6 Cash Management (40)

Query SQL and column list are in `views.json` (`base_tables_derived` is
best-effort — the published `Query` is the authority).

| # | View | Columns | Base tables (from Query) | Oracle page |
|---|---|---|---|---|
| 1 | `CE_ALL_BANKS_SIMPLE_V` | 12 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceallbankssimplev-3885.html> |
| 2 | `CE_ALL_BANKS_V` | 44 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceallbanksv-3886.html> |
| 3 | `CE_ALL_BANK_BRANCHES_SIM_V` | 17 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceallbankbranchessimv-3887.html> |
| 4 | `CE_ALL_BANK_BRANCHES_V` | 44 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceallbankbranchesv-3888.html> |
| 5 | `CE_AP_AVAILABLE_TRX_V` | 76 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceapavailabletrxv-3907.html> |
| 6 | `CE_AR_AVAILABLE_TRX_V` | 76 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cearavailabletrxv-3908.html> |
| 7 | `CE_AVAILABLE_TRANSACTIONS_V` | 84 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceavailabletransactionsv-3909.html> |
| 8 | `CE_BANKS_MERGE_V` | 17 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebanksmergev-3889.html> |
| 9 | `CE_BANKS_SIMPLE_V` | 12 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankssimplev-3890.html> |
| 10 | `CE_BANKS_V` | 44 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebanksv-3891.html> |
| 11 | `CE_BANK_ACCOUNTS_CE_V` | 118 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountscev-3892.html> |
| 12 | `CE_BANK_ACCOUNTS_PAY_V` | 118 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountspayv-3893.html> |
| 13 | `CE_BANK_ACCOUNTS_V` | 118 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankaccountsv-3894.html> |
| 14 | `CE_BANK_ACCT_USES` | 45 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankacctuses-3895.html> |
| 15 | `CE_BANK_ACCT_USES_OU_V` | 45 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankacctusesouv-3896.html> |
| 16 | `CE_BANK_BRANCHES_MERGE_V` | 16 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankbranchesmergev-3897.html> |
| 17 | `CE_BANK_BRANCHES_SIMPLE_V` | 14 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankbranchessimplev-3898.html> |
| 18 | `CE_BANK_BRANCHES_V` | 43 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cebankbranchesv-3899.html> |
| 19 | `CE_CP_CASH_POOL_V` | 4 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcashpoolv-3917.html> |
| 20 | `CE_CP_ESTIMATED_BALANCE_V` | 27 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpestimatedbalancev-3918.html> |
| 21 | `CE_CP_INCREMENTAL_UPDATE_V` | 30 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpincrementalupdatev-3919.html> |
| 22 | `CE_CP_INTERFACE_V` | 30 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpinterfacev-3920.html> |
| 23 | `CE_DOCUMENTS_PAYABLE` | 131 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cedocumentspayable-3884.html> |
| 24 | `CE_FINANCING_PROGRAMS_VL` | 52 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinancingprogramsvl-3900.html> |
| 25 | `CE_FIN_PROGRAM_CAMPAIGNS_VL` | 49 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefinprogramcampaignsvl-3901.html> |
| 26 | `CE_FUNDING_CARD_ACCOUNTS_V` | 42 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cefundingcardaccountsv-3902.html> |
| 27 | `CE_GL_AVAILABLE_TRX_V` | 75 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceglavailabletrxv-3910.html> |
| 28 | `CE_INTERNAL_BANK_ACCOUNTS_V` | 0 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceinternalbankaccountsv-3903.html> |
| 29 | `CE_INTERNAL_BANK_ACCTS_BU_V` | 141 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceinternalbankacctsbuv-3904.html> |
| 30 | `CE_INTERNAL_BANK_ACCTS_V` | 146 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceinternalbankacctsv-3905.html> |
| 31 | `CE_INT_BANK_ACCTS_NET_V` | 138 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/ceintbankacctsnetv-3906.html> |
| 32 | `CE_LOOKUPS` | 0 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/celookups-3921.html> |
| 33 | `CE_LOOKUP_TYPES` | 12 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/celookuptypes-3922.html> |
| 34 | `CE_LOOKUP_VALUES` | 34 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/celookupvalues-3923.html> |
| 35 | `CE_PR_AVAILABLE_TRX_V` | 69 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cepravailabletrxv-3911.html> |
| 36 | `CE_RECON_HISTORY_ITEMS_V` | 22 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconhistoryitemsv-3912.html> |
| 37 | `CE_STMT_LINES_INT_V` | 87 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cestmtlinesintv-3913.html> |
| 38 | `CE_XLA_EXT_EXTRACT_V` | 87 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cexlaextextractv-3914.html> |
| 39 | `CE_XLA_EXT_TRX_V` | 9 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cexlaexttrxv-3915.html> |
| 40 | `CE_XT_AVAILABLE_TRX_V` | 70 |  | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cextavailabletrxv-3916.html> |

## 3. REST resources — farfa (26D), 18 Cash Management resources

| # | Resource | Title | Attributes | Operations | Doc path |
|---|---|---|---|---|---|
| 1 | `cashBankAccounts` | Bank Accounts | 57 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts` |
| 2 | `cashBankBranches` | Bank Branches | 23 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankBranches` |
| 3 | `cashBanks` | Banks | 14 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBanks` |
| 4 | `cashBankAccountTransfers` | Cash Bank Account Transfers | 28 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccountTransfers` |
| 5 | `cashExternalTransactions` | External Cash Transactions | 36 | 2 | `/fscmRestApi/resources/11.13.18.05/cashExternalTransactions` |
| 6 | `bankAccountUserRules` | Bank Account User Rules | 17 | 2 | `/fscmRestApi/resources/11.13.18.05/bankAccountUserRules` |
| 7 | `cashPools` | Cash Pools | 13 | 2 | `/fscmRestApi/resources/11.13.18.05/cashPools` |
| 8 | `bankAccountUses` | Bank Accounts/Bank Account Uses | 14 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/bankAccountUses` |
| 9 | `bankAccountGrants` | Bank Accounts/Bank Account Grants | 12 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/bankAccountGrants` |
| 10 | `bankAccountPaymentDocuments` | Bank Accounts/Bank Account Payment Documents | 18 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/bankAccountPaymentDocuments` |
| 11 | `bankAccountTransactionCreationRules` | Bank Accounts/Bank Account Transaction Creation Rules | 9 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/bankAccountTransactionCreationRules` |
| 12 | `cashBankAccountDFF` | Bank Accounts/Bank Account Descriptive Flexfields | 3 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/cashBankAccountDFF` |
| 13 | `cashBankAccountGlobalDFF` | Bank Accounts/Bank Account Global Descriptive Flexfields | 3 | 2 | `/fscmRestApi/resources/11.13.18.05/cashBankAccounts/{BankAccountId}/child/cashBankAccountGlobalDFF` |
| 14 | `cashPoolMembers` | Cash Pools/Cash Pool Members | 11 | 2 | `/fscmRestApi/resources/11.13.18.05/cashPools/{CashPoolId}/child/cashPoolMembers` |
| 15 | `cashBankAccountsLOV` | List of Values/Bank Accounts List of Values | 3 | 1 | `/fscmRestApi/resources/11.13.18.05/cashBankAccountsLOV` |
| 16 | `cashBankBranchesLOV` | List of Values/Bank Branches List of Values | 6 | 1 | `/fscmRestApi/resources/11.13.18.05/cashBankBranchesLOV` |
| 17 | `cashBanksLOV` | List of Values/Banks List of Values | 3 | 1 | `/fscmRestApi/resources/11.13.18.05/cashBanksLOV` |
| 18 | `bankCollectionBusinessUnitsLOV` | List of Values/Bank Collection Business Units List of Values | 2 | 1 | `/fscmRestApi/resources/11.13.18.05/bankCollectionBusinessUnitsLOV` |

Attributes (type, title, description, queryable) are in `rest_resources.json`.
Every resource is `GET` + `POST` (the LOVs are `GET` only); SPIRE reads only.

### 3.1 Which of them the route map uses

`scripts/sql/gen_module_route_kg.py` maps 14 of the 18 resources onto
dictionary objects and columns (`CM_REST` + `CM_LOVS`):

| Kind | Resources |
|---|---|
| LIST (top-level collection) | `cashBankAccounts` (139 rows), `cashBanks` (99), `cashBankBranches` (143), `cashBankAccountTransfers` (13), `cashExternalTransactions` (591), `bankAccountUserRules` (1,687), `cashPools` (2) |
| CHILD (one request per parent) | `cashPoolMembers`, `bankAccountGrants`, `bankAccountPaymentDocuments`, `bankAccountTransactionCreationRules` |
| LOV | `cashBankAccountsLOV`, `cashBankBranchesLOV`, `cashBanksLOV` |
| recorded UNMAPPED | `bankAccountUses` (14 attributes, none name-matches a dictionary column), `cashBankAccountDFF`, `cashBankAccountGlobalDFF`, `bankCollectionBusinessUnitsLOV` |

Row counts above are the pod measurements of 2026-12-18 in the per-resource
describe captures `evidence/w04_describe_*.json`.

### 3.2 Resources that DO NOT exist (probed 2026-12-12 and 2026-12-18)

| Guess | Path | Verdict |
|---|---|---|
| Bank statements | `/cashBankStatements`, `/cashStatementHeaders`, `/bankStatements`, `/cashBankStatementHeaders` | HTTP 404 |
| Account balance | any balance resource | HTTP 404 |
| Bank branches / banks (guessed names) | `/banks`, `/bankBranches` | HTTP 404 — the live names are `/cashBanks`, `/cashBankBranches` |

## 4. Business objects — fabof (26D)

**NOT EXTRACTED in this window — recorded gap (P-W04-5).** The `fabof`
Business Objects book has a Cash Management section, but the Step 6g extract
that produced `business_objects.json` for Assets was not repeated for Cash
Management, so `business_objects.json` in this directory still holds the 47
Assets business objects only. No route, family or tool in Window 04 depends on
it; the next window to touch this application owes the extract.

## 5. Shared objects (Common Features)

Views in chapter 6 join these non-CE objects (owners in brackets):
`FND_TERRITORIES_VL`, `FND_LOOKUPS`, `FND_LOOKUP_VALUES`, `FND_CURRENCIES_VL`
(Common Features); `HZ_PARTIES`, `HZ_PARTY_SITES` (Trading Community);
`XLE_ENTITY_PROFILES` (Legal Entity); `AR_RECEIPT_METHODS`,
`AP_PAYMENT_TEMPLATES`, `IBY_PAYMENTS_ALL` (sibling Financials modules).
They are referenced, not duplicated.

## 6. Pod probes (Steps 7–12, 2026-12-18)

Evidence: `evidence/w04_pod_objects.csv` (579 objects matching the CM name
pattern), `evidence/w04_pod_columns.csv` (6,310 lines),
`evidence/w04_probe_*.sql|err`, and one `/describe` capture per resource in
`evidence/w04_describe_*.json`.

| Probe | Result |
|---|---|
| `oedmf` object list vs pod `ALL_OBJECTS` | every documented table/view is present; 21 pod-only columns recorded |
| `/describe` on each of the 18 resources | 18 answered (attribute counts in §3); no 401/403 |
| counts | bank accounts 139, banks 99, branches 143, transfers 13, external transactions 591, user rules 1,687, cash pools 2, account uses 143 |
| statements / balances | HTTP 404 (both) — recorded as module gaps |
| status vocabularies | transfer Status: Completed 11 / Canceled 1 / Pending Approval 1; transaction Status: REC 553 / UNR 31 / VOID 7 |
| date ranges | transfer TransactionDate 2016-04-19 .. 2026-09-27; 2023 transactions 267 |
| quirks | `/cashBanks` keeps a LEADING SPACE on some `BankName`; `bankAccountUserRules` unfiltered answers 0 rows and must be paged with `q=CountrySpecificUIRuleId>0` (1,687 reported); `q=CountryCode='AE'` returns 25 rows and `CountryCode='US'` 26 |

## 7. Route map and demand families (Step 13)

`scripts/sql/modules/financials/cashmanagement_routes.sql` — **333 route
rows** (180 object-level + 153 column-level: 118 `REST/LIST`, 35
`REST/KEYED`); 153 columns reachable over 11 objects.

Demand families (`kg_demand_family`, 4 for this module):

| # | Family | Verdict | Covered by | Reason |
|---|---|---|---|---|
| 1 | Bank Statement ISO Processing Report | GAP | — | template for the Bank Statement Processing program, not a standalone report; no statement resource exists (404) |
| 2 | Bank Statement Report | GAP | — | statement tables are in the dictionary but no REST resource lists them (404); `cashExternalTransactions` are transactions, not statements |
| 3 | Cash in Transit Report | COVERED | `CE_EXTERNAL_TRANSACTIONS` | `cashExternalTransactions` with the uncleared reading (no `ClearedDate`: 8 rows) |
| 4 | Cash to General Ledger Reconciliation Report | GAP | — | compares statement transactions with GL entries; no statement resource and no GL entry surface in the module |

Gate (`scripts/gate_demand_coverage.py --application Financials --module "Cash Management"`) — **PASSED**: every object has a route verdict and every family a COVERED route or a recorded GAP reason.

## 8. Module dictionary in the KG (Steps 19–21)

`scripts/sql/modules/financials/cashmanagement.sql` — 180 objects (140 TABLE,
40 VIEW), **6,309** columns (all verified `PROBE/Y`), **119** `kg_module_fk`
rows (51 with `parent_in_dict='N'`), **289** `kg_module_index` rows.

`gen_module_dict_kg.py` needed two changes to seed a SECOND module (see
`FIX_PLAN.md` P-W04-2): a `module=` filter on `_load_dossier` (it otherwise
union-matched both modules in the same dossier) and `_sql_clob` (views whose
published query runs past 4,000 characters raised ORA-01704).

`scripts/sql/gen_w04_kg.py` adds the CashPool entity the route map exposed but
the dictionary did not carry as an entity: 13 fields, 10 filters, 2 group
flags, 4 synonyms, with 5 assertions on the generated rows.

`scripts/validate_kg_schema.py --kg-only` — PASS after the rebuild; the
classifier menu (`scripts/build_classifier_context.py`) was regenerated
afterwards (P-W04-4: the menu is not rebuilt by `rebuild_kg.sh`).

## 9. SOAP discovery

`soap_operations.json` gained a `by_module` Cash Management section with **2**
services. They are not used as routes: SPIRE has no SOAP runtime and every CM
question in the 43-prompt corpus is answerable (or disclosed) over REST. The
SOAP catalog exists so a future gap is checked against it before being called
a gap.

## 10. Reports

`reports.json` gained **10** Cash Management report rows from the Financials
reports index and **4** Report Layouts. Every CM demand family above is one of
those report rows; the ISO-processing and reconciliation families are the
template-only / no-surface cases.

## 11. Open gaps

1. **Business objects not extracted** (P-W04-5) — see §4.
2. **No bank statement surface.** `/cashBankStatements`,
   `/cashStatementHeaders`, `/bankStatements`, `/cashBankStatementHeaders` all
   answer HTTP 404 (measured twice). Three of the four demand families are
   therefore recorded GAPs, and the answers that touch them disclose the gap
   rather than inventing a statement.
3. **No balance surface.** `cashBankAccounts` has no balance column and every
   balance resource is HTTP 404. Every account answer carries that sentence.
4. **`bankAccountUses` child unmapped** — its 14 attributes name-match no
   dictionary column, so it rides as a tool-side child read (`CE_BANK_ACCT_
   USES_ALL` carries `BANK_ACCT_USE_ID` / `ORG_ID`, not the REST names).
5. **`transfer 19021` parse instability** (F-106) — see `FIX_PLAN.md`.

