# Oracle Fusion Cloud Financials — Application Reference Guide

**Version / release:** 26D
**Source:** Oracle Fusion Cloud Applications documentation (docs.oracle.com)
**Scope:** One application — **Financials** — under the **ERP pillar** of the Oracle Fusion Cloud Applications Suite.
**Status:** Navigation and worked examples verified against the live 26D documentation (December 2026).

---

## 1. Placement in the Fusion hierarchy

```
Oracle Fusion Cloud Applications Suite
└── Pillar: ERP
    ├── Application: Financials
    │   ├── Sub-areas (chapters in Tables and Views for Financials)
    │   │   ├── 1 Overview
    │   │   ├── 2 Advanced Collections
    │   │   ├── 3 Assets
    │   │   ├── 4 Bill Management
    │   │   ├── 5 Budgetary Control
    │   │   ├── 6 Cash Management
    │   │   ├── 7 Expenses
    │   │   ├── 8 Financials Common Module
    │   │   ├── 9 Financials for Asia/Pacific
    │   │   ├── 10 Financials for EMEA
    │   │   ├── 11 Financials for Regional Localizations
    │   │   ├── 12 Financials for the Americas
    │   │   ├── 13 General Ledger
    │   │   ├── 14 Joint Venture Management
    │   │   ├── 15 Legal Entity Configurator
    │   │   ├── 16 Oracle Fusion U.S. Federal Financials
    │   │   ├── 17 Oracle Middleware Extensions for Applications
    │   │   ├── 18 Payables
    │   │   ├── 19 Payments
    │   │   ├── 20 Receivables
    │   │   ├── 21 Revenue Management
    │   │   ├── 22 Subledger Accounting
    │   │   └── 23 Tax
    │   ├── Tables and views (book: oedmf)
    │   ├── REST API (book: farfa)
    │   ├── SOAP Web Services (book: oeswf)
    │   └── Business Objects (book: fabof)
    └── Sibling applications: Accounting Hub, Procurement, Project Management, Risk Management and Compliance, ...
```

The pillar list comes from the suite index: <https://docs.oracle.com/en/cloud/saas/index.html> → **Enterprise Resource Planning (ERP)** → **Financials**.

> Note: the suite index does not itself use the label "pillar"; "pillar" is our shorthand for its top-level section headings (ERP, SCM, HCM, CX, Industry, Fusion AI). The application/books naming below is what Oracle publishes.

---

## 2. Navigation recipe — from the index to every Financials sub-item

Every path below was walked and verified.

| Step | Page | URL |
|---|---|---|
| 1 | Suite index | <https://docs.oracle.com/en/cloud/saas/index.html> |
| 2 | ERP → Financials application page (release selector) | <https://docs.oracle.com/en/cloud/saas/financials/index.html> |
| 3 | Financials 26D landing page | <https://docs.oracle.com/en/cloud/saas/financials/26d/index.html> |
| 4 | **All Books** (via "Review cumulative documentation") | <https://docs.oracle.com/en/cloud/saas/financials/26d/books.html> |

On `books.html`, the books are grouped under these headings:

- Get Started
- User
- Implementation
- Administration
- Configuration and Extension
- Security
- **APIs, Business Objects, & Schema** ← tables/views, REST, SOAP, business objects live here

From **APIs, Business Objects, & Schema**, open:

| Sub-item | Book title | URL | Doc ID |
|---|---|---|---|
| Tables and views | *Tables and Views for Financials* | <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/index.html> | G59650-01 |
| REST API | *REST API for Oracle Fusion Cloud Financials* | <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/index.html> | — |
| SOAP API | *SOAP Web Services for Financials* | <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/index.html> | G59658-01 |
| Business objects | *Business Objects for Oracle Fusion Cloud Financials* | <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/index.html> | — |
| Security reference | *Security Reference for Financials* | <https://docs.oracle.com/en/cloud/saas/financials/26d/oafrm…> (linked from books.html) | — |

**Shared, cross-pillar books** (hosted under `applications-common`, not owned by Financials):

- *Tables and Views for Common Features* — `https://docs.oracle.com/en/cloud/saas/applications-common/26d/…` (linked from the same books.html section)
- *REST API for Common Features in Oracle Fusion Cloud Applications* — `https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/index.html`
- *SOAP Web Services for Common Features* — `https://docs.oracle.com/en/cloud/saas/applications-common/26d/oeswa/index.html`

---

## 3. Tables and views — how the book is organized

`oedmf` is the Financials data-model book. Its left-hand table of contents is organized by the 23 chapters listed in §1. Each chapter expands into two sub-trees:

- **Tables**
- **Views**

### 3.1 What a table/view page contains

Each object page has three sections:

1. **Details** — `Schema`, `Object owner`, `Object type` (TABLE or VIEW).
2. **Columns** — the column list for the object.
3. **Query** — for views, the `SELECT` statement that defines the view (e.g. which base tables it joins).

Primary keys and relationships are not published as an ERD in this book. They are reconstructed from:

- the key columns marked on the table page column list;
- **foreign-key naming conventions** (`*_ID` columns);
- the `Query` section of views (reveals base tables and joins);
- *Business Objects for Oracle Fusion Cloud Financials* (`fabof`), which maps business objects to their underlying tables/views and is the closest thing to a logical data dictionary.

### 3.2 Worked example — a view page

`FLA_ACCOUNTING_BALANCES_V` — <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/flaaccountingbalancesv-3464.html#8-Financials-Common-Module-19>

- **Location in TOC:** chapter *8 Financials Common Module* → **Views**
- **Schema:** `FUSION`
- **Object owner:** `FUN`
- **Object type:** `VIEW`
- **Columns (partial, as listed):** `TRANSACTION_ID`, `LEASE_ID`, `LEASE_DETAIL_ID`, `ORG_ID`, `VERSION_NUM`, `TRANSACTION_TYPE_CODE`, `TRANSACTION_NUMBER`, `TRANSACTION_DATE`, `ACCOUNTING_DATE`, `PAYMENT_NUMBER`, `REGIME_CODE`, `LEDGER_ID`, `CURRENCY_CODE`, `PERIOD_NAME`, `EVENT_ID`, `HEADER_REVERSED_FLAG`, `PARENT_TRANSACTION_ID`, `ACCOUNTED_IN_GL_FLAG`, `BALANCE_SYNC_REQUEST_ID`, `TRANSACTION_LINE_ID`, `LINE_NUM`, `DESCRIPTION`, `SCHEDULE_TYPE_CODE`, `DR_ACCOUNT_CLASS_CODE`, `CR_ACCOUNT_CLASS_CODE`, `ENTERED_AMOUNT`, `ACCOUNTED_AMOUNT`, `DR_CODE_COMBINATION_ID`, `CR_CODE_COMBINATION_ID`, `CONVERSION_RATE`, `CONVERSION_DATE`, `CONVERSION_RATE_TYPE_CODE`, …
- **Query section:** shows the defining `SELECT` joining aliases `fah` (header) and `fal` (lines), e.g. `SELECT fah.transaction_id, fah.lease_id, fah.lease_detail_id, fah.org_id, … fal.payment_number, …`

### 3.3 Worked example — how to find any table's schema / owner / type

1. Open `oedmf` and pick the chapter (module) the table belongs to, e.g. *18 Payables*.
2. Expand **Tables** (or **Views**) and open the object page.
3. Read **Details** for `Schema` / `Object owner` / `Object type`.
4. Read **Columns** for the column list (use the page's search box to jump to a column name).
5. For a view, read **Query** to see its base tables.

---

## 4. REST API — how the book is organized

`farfa` = *REST API for Oracle Fusion Cloud Financials*.

Key pages from `farfa/index.html`:

| Page | URL |
|---|---|
| About the REST APIs | `…/26d/farfa/index.html` |
| All REST Endpoints | `…/26d/farfa/rest-endpoints.html` |
| Quick Start | `…/26d/farfa/Quick_Start.html` |
| Use Cases | `…/26d/farfa/Use_Cases.html` |
| Learn More | `…/26d/farfa/Learn_More.html` |
| Reference | `…/26d/farfa/Reference.html` |
| Change History | `…/26d/farfa/Change_History.html` |

Resources are listed alphabetically as `api-<resource>.html` (e.g. `api-invoices.html`, `api-payables-payments.html`, `api-receivables-invoices.html`, `api-tax-registrations.html`, …). Each resource page lists:

- the resource description;
- the **endpoint table**: operation name, HTTP method, and path;
- **subcategories** (child resources), e.g. for `Invoices`: Applied Prepayments, Attachments, Available Prepayments, Invoice Installments, Invoice Lines, Invoices Descriptive Flexfields, Invoices Global Descriptive Flexfields.

### 4.1 Worked example — Invoices resource

Resource page: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/api-invoices.html>

| Operation | Method | Path |
|---|---|---|
| Get all invoices | GET | `/fscmRestApi/resources/11.13.18.05/invoices` |
| Get an invoice | GET | `/fscmRestApi/resources/11.13.18.05/invoices/{invoicesUniqID}` |
| Create an invoice | POST | `/fscmRestApi/resources/11.13.18.05/invoices` |
| Update an invoice | PATCH | `/fscmRestApi/resources/11.13.18.05/invoices/{invoicesUniqID}` |
| Delete an invoice | DELETE | `/fscmRestApi/resources/11.13.18.05/invoices/{invoicesUniqID}` |
| Apply prepayments | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/applyPrepayments` |
| Calculate tax | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/calculateTax` |
| Cancel an invoice | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/cancelInvoice` |
| Cancel an invoice line | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/cancelLine` |
| Generate distributions | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/generateDistributions` |
| Reverse distributions | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/reverseDistributions` |
| Unapply a prepayment | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/unapplyPrepayments` |
| Validate an invoice | POST | `/fscmRestApi/resources/11.13.18.05/invoices/action/validateInvoice` |

Each operation page (`op-*.html`) documents the parameters, request body, and response fields. Standard REST query parameters (`fields`, `q`, `orderBy`, `limit`, `onlyData`, `totalResults`) are documented in *About the REST APIs* / *Quick Start*.

> **API version note:** the paths above carry the version segment `11.13.18.05` as published in the 26D docs. Confirm the live pod's version segment before calling.

---

## 5. SOAP Web Services — how the book is organized

`oeswf` = *SOAP Web Services for Financials* (G59658-01, 26D) — <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/index.html>.

The book's table of contents lists the available web services and their operations/WSDL definitions, organized by business area (the same chapter/area names as the data model book, e.g. Payables, Payments, Receivables, Tax, General Ledger). Use the book's search/TOC to locate the service for a given object and open its page for the service name, operations, and WSDL URL pattern.

*(A specific SOAP service page was not transcribed in this first pass; open `oeswf/index.html` and expand the TOC for the area you need.)*

---

## 6. How to retrieve the same details for any other Fusion application

The recipe is identical; only the app/prefix changes.

1. Open the suite index: `https://docs.oracle.com/en/cloud/saas/index.html`.
2. Pick the **pillar** (ERP, SCM, HCM, CX, …) and then the **application**.
3. On the app landing page, pick the release (e.g. 26D).
4. Open **All Books** (`…/{pillar-or-app}/{release}/books.html`).
5. In **APIs, Business Objects, & Schema**, open:
   - **Tables and Views** — note the book prefix (Financials uses `oedmf`; the app-specific prefix changes per application);
   - **REST API** — resource pages `api-*.html`, endpoint table, subcategories;
   - **SOAP Web Services** — service list;
   - **Business Objects** — business-object → table mapping.
6. For shared objects, use the **Applications Common** books (`applications-common/{release}/…`) — *Tables and Views for Common Features*, *REST API for Common Features*, *SOAP Web Services for Common Features*.
7. Record the book's **doc ID** and **release** at the top of your notes — they change between releases.

---

## 7. How to prepare and maintain the document

1. **Pin the snapshot.** Record release (`26D`), doc IDs (e.g. `G59650-01` for Tables and Views for Financials, `G59658-01` for SOAP Web Services for Financials), and the date the pages were fetched.
2. **One chapter at a time.** For each area (Payables, Payments, Receivables, Tax, …) capture:
   - table list, and for each table: schema, owner, type, columns, key columns;
   - view list, and for each view: schema, owner, columns, base tables (from **Query**);
   - REST resources and endpoints (resource → method → path);
   - SOAP services (service → operations).
3. **Relationships.** Build them from `*_ID` columns, the view `Query` joins, and the Business Objects book. Do not expect an ERD in Oracle's docs.
4. **Mark provenance.** Every row should point to the Oracle page (URL or doc ID) it came from; separate Financials-owned objects from Common Features objects.
5. **Refresh on release change.** When moving to a new release (e.g. 26D → 27A), re-walk §2 and diff the chapter lists and doc IDs.

---

## 8. Quick-reference URLs

- Suite index: <https://docs.oracle.com/en/cloud/saas/index.html>
- Financials app: <https://docs.oracle.com/en/cloud/saas/financials/index.html>
- Financials 26D landing: <https://docs.oracle.com/en/cloud/saas/financials/26d/index.html>
- Financials 26D All Books: <https://docs.oracle.com/en/cloud/saas/financials/26d/books.html>
- Tables and Views for Financials: <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/index.html>
- REST API for Financials: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/index.html>
- REST endpoints index: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html>
- SOAP Web Services for Financials: <https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/index.html>
- Business Objects for Financials: <https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/index.html>
- Example view: <https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/flaaccountingbalancesv-3464.html#8-Financials-Common-Module-19>
- Example REST resource: <https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/api-invoices.html>
