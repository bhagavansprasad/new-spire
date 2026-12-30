# Bill Management dossier — Financials, Oracle chapter 4 (module group C)

Window 09 (2026-12-20). Machine extracts live beside this file in
`docs/fusion_applications/dossiers/financials/` (`tables.json`, `views.json`,
`rest_resources.json`, `business_objects.json`, `soap_operations.json`,
`reports.json`, `pod_columns.csv`, `pod_objects.csv`); every object row
carries `module: "Bill Management"`.

`billmanagement` is a **NEW** module key — added to the six hardcoded places by
Step 5 of this module (the key did not exist).

## 1. Dictionary (oedmf chapter 4 + pod probe)

| Item | Measured |
|---|---|
| `oedmf` chapter `4 Bill Management` | **12 tables, 3 views** (15 objects) — the workbook row 4 figures |
| tables added to `tables.json` | 12 (total 1,534) |
| views added to `views.json` | 3 (total 483) |
| pod `ALL_OBJECTS` (chapter-4 objects) | 15 objects, **all expose as VIEW** in the `FUSION` schema (0 tables) — probe `evidence/w09_probe_objects.txt` |
| pod `ALL_TAB_COLUMNS` (chapter-4 objects) | **548 columns** over the 15 objects; every documented column present (0 missing) — probe `evidence/w09_probe_columns.txt` |
| dictionary (`kg_module_object` / `kg_module_column`) | 15 objects / **548 columns** (all `verified = Y`) |
| foreign keys | **15** (11 with a parent outside the dictionary) |
| indexes | **19** |

Objects are all `ARB_*` (`ARB_PAYMENT_AUDIT`, `ARB_PREFERENCE_ITEMS`,
`ARB_PREFERENCE_ITEMS_`, `ARB_REG_ACCESS_DETAILS`, `ARB_REG_ACCESS_REQUESTS`,
`ARB_REG_LDAP_REQUESTS`, `ARB_REG_PROVISIONABLE_ROLES`,
`ARB_REG_ROLE_REQUESTS`, `ARB_REG_USER_PROFILES`, `ARB_SYSTEM_PARAMETERS`,
`ARB_SYSTEM_PARAMETERS_`, `ARB_USER_ACCT_SITES_GT`,
`ARB_FUNDS_CAPTURE_ORDERS_V`, `ARB_LOOKUPS`, `ARB_USER_ACCT_SITES_V`).

### Pod populations (SQL probe, 2026-12-20, `evidence/w09_probe_counts.txt`)

| Object | Rows |
|---|---:|
| `ARB_PAYMENT_AUDIT` | 9 |
| `ARB_PREFERENCE_ITEMS` | 0 |
| `ARB_PREFERENCE_ITEMS_` | 0 |
| `ARB_REG_ACCESS_DETAILS` | 12 |
| `ARB_REG_ACCESS_REQUESTS` | 12 |
| `ARB_REG_LDAP_REQUESTS` | 12 |
| `ARB_REG_PROVISIONABLE_ROLES` | 1 |
| `ARB_REG_ROLE_REQUESTS` | 12 |
| `ARB_REG_USER_PROFILES` | 8 |
| `ARB_SYSTEM_PARAMETERS` | 1 |
| `ARB_SYSTEM_PARAMETERS_` | 0 |
| `ARB_USER_ACCT_SITES_GT` | 0 |
| `ARB_FUNDS_CAPTURE_ORDERS_V` | 0 |
| `ARB_LOOKUPS` | 38 |
| `ARB_USER_ACCT_SITES_V` | 8 |

## 2. REST surface (`farfa`, 1 endpoint group over 1 root)

`MODULE_ROOT_SETS["Bill Management"]` names the one root. `/describe` 200;
collection metrics measured 2026-12-20 (`evidence/w09_metrics.json`,
`evidence/w09_describe_billManagementUsers.json`):

| Root | `/describe` | collection | visible rows | SQL backing | verdict |
|---|---:|---:|---:|---|---|
| `billManagementUsers` | 200 (10 attrs) | 200 | **12** | `ARB_REG_ACCESS_REQUESTS` 12 joined to `ARB_REG_USER_PROFILES` 8 | EXISTS |

Attributes: `BillManagementUserRegistrationId` (integer, queryable),
`RegistrationStatus` (queryable), `CreationDate` / `LastUpdateDate` (datetime,
not queryable), `Name`, `EmailAddress`, `AccountNumber`, `CustomerName`,
`CreatedBy`, `LastUpdatedBy` (string, not queryable).

### Attribute → column aliases (value-compared on all 12 rows)

| Attribute | Column |
|---|---|
| `BillManagementUserRegistrationId` | `ARB_REG_ACCESS_REQUESTS.REG_ACCESS_REQ_ID` (12 ids match row-for-row) |
| `RegistrationStatus` | `ARB_REG_ACCESS_REQUESTS.REQ_STATUS` (`ORA_REGISTERED` on all 12 → REST `Registered`) |
| `CreationDate` / `CreatedBy` / `LastUpdateDate` / `LastUpdatedBy` | `CREATION_DATE` / `CREATED_BY` / `LAST_UPDATE_DATE` / `LAST_UPDATED_BY` |
| `EmailAddress` | `ARB_REG_USER_PROFILES.EMAIL_ADDRESS` |
| `Name` | `ARB_REG_USER_PROFILES.FIRST_NAME || ' ' || LAST_NAME` |
| `AccountNumber`, `CustomerName` | customer account via `ARB_REG_ACCESS_DETAILS.CUST_ACCOUNT_ID` (joined, not a column of the two registry tables) |

### Behaviour findings (Step 9)

| Finding | Measured |
|---|---|
| `fields=` projection | accepted (`fields=BillManagementUserRegistrationId` 200); an invalid name **400**s the whole request |
| `orderBy` | **PascalCase only** (`BillManagementUserRegistrationId:asc` → 300000152365391; `:desc` → 300000274070618); lowercase **400** |
| `q=` numeric | `BillManagementUserRegistrationId>0` 200 |
| `q=` string equality on the integer key | **500** |
| `queryable` flags | `BillManagementUserRegistrationId` and `RegistrationStatus` true; `Name`, `EmailAddress`, `AccountNumber`, `CustomerName`, `CreationDate` false ⇒ name/date filters run **client-side** |
| keyed GET | `/billManagementUsers/300000187479432` 200 |
| value spread | `RegistrationStatus` `Registered` 12/12; `Name` 8 distinct (Dustin Busch 3, Maribelle Wayne 3, …); `CustomerName` 7 distinct (Dixon Industries 6); `AccountNumber` 8 distinct (59300 ×3, 59301 ×3); `CreationDate` 2017-09-27 .. 2023-10-18 |

### Verdict

**REST SINGLE-ROOT (ENROLLMENT USERS), 13/15 OBJECTS HAVE NO ROUTE.**
Business objects (`fabof`): 0 Bill Management pages. SOAP (`oeswf`): 0 pages
(0 services, 0 SDOs). Reports: **0** Bill Management report layouts in
`financials-reports.xls`, `security-reports.xls`, `setup-reports.xls`; no Bill
Management report book is linked from `analyze-and-report.html`.

## 3. Route map and demand families

- **22 route rows** (15 object-level + 7 column-level): 2 REST LIST objects
  (`ARB_REG_ACCESS_REQUESTS`, `ARB_REG_USER_PROFILES` — through the one
  `billManagementUsers` root), 13 NONE with the measured reason.
- **1 demand family** — the measured absence record
  `Bill Management (no published report layout)`, verdict **GAP** with the
  measured reason (the inventory publishes 0 Bill Management report layouts;
  the `/Financials/Receivables/Bill Presentment` catalog locations belong to
  the Receivables product family). Seeded so the gate is never vacuous.
- `scripts/gate_demand_coverage.py --application Financials --module
  "Bill Management"` → **GATE PASSED** (15 objects, 22 route rows, 548 columns,
  7 reachable on 2 objects, 1 family).

## 4. Entities

Built from `specs/entities/*.yaml` via `scripts/gen_entity_plumbing.py`
(`scripts/sql/generated/billmanagement_entities.sql`):

| Entity | Resource | Rows | Notes |
|---|---|---:|---|
| `BillManagementUser` | `/billManagementUsers` | 12 | 10 attributes; key `BillManagementUserRegistrationId`; all 12 `Registered`; 8 distinct names, 7 customers, 8 account numbers; `CreationDate` 2017–2023 |

**F-102 reconciliation:** the one LIST-routed root (`billManagementUsers`) is
built as the `BillManagementUser` entity; the 13 NONE-routed objects carry a
measured reason in the route map.

## 5. Evidence

`evidence/w09_probe_VERDICT.md`, `evidence/w09_describe_billManagementUsers.json`,
`evidence/w09_metrics.json`, `evidence/w09_probe_behaviors.json`,
`evidence/w09_billManagementUsers_rows.json`, `evidence/w09_probe_objects.txt`,
`evidence/w09_probe_columns.txt`, `evidence/w09_probe_counts.txt`,
`evidence/w09_probe_billmanagement.py`, `evidence/w09_pod_csv.py`,
`evidence/w09_merge_describe.py`, `evidence/w09_reports.py`.
