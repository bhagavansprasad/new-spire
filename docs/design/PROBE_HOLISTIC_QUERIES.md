# PROBE — can the 24 family-A/B refusals be expressed over the generated schema?

**Date:** 2026-12-31 · **Corrected 2026-12-31:** probe 100.9 was marked *blocked*; it is actually **expressible** — see §4.5.
**Question:** the FIX_PLAN (§7, §8) claims spire refuses not because the schema is
missing but because the query **vocabulary is a closed, hand-enumerated list of
shapes**. Test it: take the 24 refusals of family A (operation not declared, 14)
and family B (filter owned by another entity, 10), and express each as an
ordinary predicate / aggregation over the **generated** schema — with no new
code.
**Script:** `scripts/probe_holistic_queries.py`
**Machine-readable result:** `docs/design/probe_holistic_results.json`
**Source prompts:** `docs/design/FIX_PLAN_FRAMEWORK.md` §11 (72-row mapping table),
evidence `evidence/w28_set{98,99,100}_verbose.log` (reads).

---

## 1. Result in one paragraph

**14 of the 24 refused prompts express directly as a predicate plus an aggregate
over columns the schema already has — no new code, only an operator.** 5 need a
**declared metric** (a bucketing / ratio / duration / period-over-period
definition), 4 need a **generated join path** (FK or child collection), and
**1 — 100.9 — was marked blocked, but is expressible too** (see §4.5: the
`LiabilityDistribution` column is on the invoice row).

Every predicate that could be sent was also **run against the live dev37 pod**:
**13 of 13 compiled (HTTP 200) and returned rows** — from 6 to 42,693.

| Verdict | Probes | Meaning |
|---|---:|---|
| **expressible** | **14** | an operator over attributes the generated schema already holds |
| **curated** | 5 | needs one declared metric (definition + date field, signed once) |
| **path** | 4 | needs a join path generated from FKs / child collections |
| **blocked** | 1 | a data path the REST API does not expose |
| **total** | **24** | = 14 family A + 10 family B |

**23 of the 24 are reachable with the proposed layers (14 now + 5 metrics + 4
paths); 1 is the data-path limit the FIX_PLAN already names (§8.2).**

---

## 2. What was actually run

```
scripts/probe_holistic_queries.py
  ├── reads data/catalogue.json          (519 resources, 11,547 attributes, 9,012 queryable)
  ├── for each of the 24 probes:
  │     ├── does every identifier exist AND is it queryable in the catalogue?
  │     └── does the predicate compile on dev37 (q=…, totalResults) and how many rows?
  └── writes docs/design/probe_holistic_results.json
```

```
id      fam  verdict      cat    pod     count  resource
98.11   A    curated      MISS   n/a     —      receivablesInvoices
98.14   A    curated      MISS   n/a     —      receivablesInvoices
99.1    A    expressible  OK     200     10,339 invoices
99.6    A    expressible  OK     n/a     —      invoices
99.7    A    curated      OK     n/a     —      invoices + invoiceApprovalsAndNotificationsHistory
99.10   A    curated      OK     n/a     —      invoices
99.11   A    curated      OK     200     38,834 invoices + payablesPayments
99.12   A    expressible  OK     200     10,339 invoices
99.13   A    expressible  OK     n/a     —      invoices
99.15   A    expressible  OK     200     10,339 invoices
99.18   A    expressible  OK     200     10,339 invoices
100.9   A    blocked      OK     n/a     —      invoices -> invoiceLines -> invoiceDistributions
100.10  A    expressible  OK     200      1,029 invoices
100.14  A    expressible  OK     200      1,849 payablesPayments
99.8    B    expressible  OK     200      5,396 invoices
99.9    B+A  expressible  OK     200          6 invoices
99.14   B    expressible  OK     200      4,925 invoices
99.17   B+A  expressible  OK     200     42,693 invoices
99.22   B    expressible  OK     200     10,339 invoices
100.4   B    path         MISS   n/a     —      invoices -> invoiceLines vs purchaseOrders -> lines -> schedules
100.5   B    path         MISS   n/a     —      purchaseOrders -> lines -> schedules vs invoices
100.8   B    expressible  OK     200        294 invoices
100.16  B    path         MISS   n/a     —      suppliers -> sites -> invoices
100.18  B    path         MISS   n/a     —      suppliers -> sites (having count > 1)
```

`cat` = every identifier exists and is queryable in the generated catalogue.
`MISS` = at least one identifier the catalogue marks *not queryable* (or absent)
— see §5; in two of those cases the pod disagrees with the catalogue.

---

## 3. The 24 probes — the expression in each case

`where` is a literal `q=` clause `;`-joined; `measure`/`group_by` are the
operator the holistic layer would need.

### Family A — operation / metric not declared (14)

| # | Prompt | Expression | Verdict |
|---:|---|---|---|
| 98.11 | Can you generate a report showing customer balances across four aging buckets? | `sum(InvoiceBalanceAmount)` group by `bucket(DueDate, [30,60,90,+∞])` on `receivablesInvoices` | curated — metric `aging_bucket` |
| 98.14 | Can you provide an aging analysis using a common currency? | as 98.11 + `convert(InvoiceBalanceAmount, InvoiceCurrencyCode)` via a declared rate source | curated — `aging_bucket` + currency rule |
| 99.1 | What is the total outstanding liability in Accounts Payable? | `q=PaidStatus<>'Paid'` → `sum(InvoiceAmount − AmountPaid)` | **expressible** — pod 10,339 |
| 99.6 | Which suppliers have the highest average invoice values? | `avg(InvoiceAmount)` group by `Supplier`, order desc, top N | **expressible** |
| 99.7 | What is the average time taken to process an invoice from creation to approval? | `avg(date(approval.CreationDate) − date(invoice.CreationDate))`, join on `InvoiceId` | curated — `derived_duration` + path |
| 99.10 | Which suppliers have experienced the highest increase in invoice value compared with the previous period? | `sum(InvoiceAmount)` per `period(InvoiceDate, month)` → delta | curated — `period_over_period` |
| 99.11 | What percentage of invoices were paid before their due dates? | `q=PaidStatus='Paid'` → `count(PaymentDate ≤ DueDate) / count(*)` | curated — `ratio` metric + payment date |
| 99.12 | Which payment terms are associated with the highest outstanding liabilities? | `q=PaidStatus<>'Paid'` → `sum(InvoiceAmount − AmountPaid)` group by `PaymentTerms` | **expressible** — pod 10,339 |
| 99.13 | What is the monthly trend in invoice processing volume? | `count(*)` group by `period(InvoiceDate, month)` | **expressible** |
| 99.15 | What is the distribution of AP liabilities across different currencies? | `q=PaidStatus<>'Paid'` → `sum(InvoiceAmount − AmountPaid)` group by `InvoiceCurrency` | **expressible** — pod 10,339 |
| 99.18 | Which suppliers have the highest number of invoices awaiting payment? | `q=PaidStatus<>'Paid'` → `count(*)` group by `Supplier` | **expressible** — pod 10,339 |
| 100.9 | Summarize AP liability balances by General Ledger liability account. | `sum(InvoiceAmount − AmountPaid)` group by **`LiabilityDistribution`** on `invoices` | **expressible** — the column is on the invoice row (see §4.5) |
| 100.10 | Which accounting periods contain AP invoices that have not been fully accounted? | `q=AccountingStatus<>'Accounted'` → `count(*)` group by `period(AccountingDate)` | **expressible** — pod 1,029 |
| 100.14 | Summarize outstanding AP payments by payment bank account and currency. | `q=PaymentStatus<>'Cleared'` → `sum(PaymentAmount)` group by `DisbursementBankAccountName, PaymentCurrency` | **expressible** — pod 1,849 |

### Family B — filter owned by another entity (10)

| # | Prompt | Expression | Verdict |
|---:|---|---|---|
| 99.8 | Which invoices have been approved but are not yet paid? | `q=ApprovalStatus<>'Required';PaidStatus<>'Paid'` → `count(*)` | **expressible** — pod 5,396 |
| 99.9 | What is the total value of invoices rejected during approval? | `q=ApprovalStatus='Rejected'` → `sum(InvoiceAmount)` | **expressible** — pod 6 |
| 99.14 | Which suppliers have invoices pending for an unusually long time? | `q=ApprovalStatus='Required';InvoiceDate<'2026-09-01'` → `count(*)` group by `Supplier` | **expressible** — pod 4,925 |
| 99.17 | What is the total value of invoices that have not yet entered the approval process? | `q=ApprovalStatus='Not required'` → `sum(InvoiceAmount)` | **expressible** — pod 42,693 |
| 99.22 | Display invoice number, supplier name, invoice date, due date, and days overdue for outstanding invoices. | `q=PaidStatus<>'Paid'` → fields + `derived days_overdue = today − DueDate` | **expressible** — pod 10,339 |
| 100.4 | Identify invoices where the invoiced quantity exceeds the quantity received against the purchase order. | `sum(invoiceLines.Quantity)` vs `sum(schedules.ReceivedQuantity)` per PO line | **path** — invoiceLines ↔ PO schedules |
| 100.5 | Which purchase orders have received goods or services but have no corresponding supplier invoice? | `schedules.ReceivedQuantity>0` AND NOT EXISTS invoice on `PurchaseOrderNumber` | **path** — PO → schedules + anti-join |
| 100.8 | Identify AP invoices that have been validated but are not yet transferred to General Ledger. | `q=ValidationStatus='Validated';AccountingStatus<>'Accounted'` → `count(*)` | **expressible** — pod 294 |
| 100.16 | Show AP invoices associated with suppliers whose payment sites are inactive. | `sites.SitePurposePayFlag=true` AND `sites.Status<>'ACTIVE'` → invoices on `SupplierSite` | **path** — supplier → sites child |
| 100.18 | Which suppliers have multiple active payment sites associated with AP transactions? | `count(active sites) > 1` AND EXISTS invoice → group by `Supplier` | **path** + `having` |

---

## 4. Findings that change the design

### 4.1 The REST filter language composes with `;` — and `and` is broken

Measured on `invoices` (dev37), `totalResults=true` — a controlled pair:

| `q=` | rows | reading |
|---|---:|---|
| `PaidStatus<>'Paid'` | 10,339 | single clause |
| `PaidStatus<>'Paid' and ApprovalStatus='Required'` | **0** | `and` breaks (known quirk) |
| `PaidStatus<>'Paid';ApprovalStatus='Required'` | 4,943 | **`;` = AND** (every Required is unpaid) |
| `PaidStatus<>'Paid';ValidationStatus='Validated'` | 9,163 | ≤ min(10,339, 47,927) ✓ |
| `PaidStatus<>'Paid';InvoiceAmount>10000` | 4,243 | ≤ min(10,339, 18,705) ✓ |
| `ValidationStatus='Validated';InvoiceAmount>10000` | 18,592 | ≤ min(47,927, 18,705) ✓ |
| `PaidStatus<>'Paid';DueDate<'2026-01-01'` | 9,746 | date composes with `;` ✓ |
| `PaidStatus<>'Paid',ApprovalStatus='Required'` | 49,173 | `,` ignored → no filter |
| `DueDate<'2026-01-01' and PaidStatus<>'Paid'` | **HTTP 400** | date parser eats the rest |

Two consequences:

1. **A compositional predicate language can be pushed server-side** — a `;`-joined
   conjunction works across different fields (verified 5×). spire's tool docstring
   says "single clause only" — that is true for `and`, not for `;`.
2. **Two clauses on the same field do not conjunct — and this breaks every
   two-sided date range.** Verified 2026-12-31: the returned count is the
   **second** condition alone.

   | Filter sent | Oracle returned | Right answer | Second condition alone |
   |---|---:|---:|---:|
   | `DueDate>='2026-12-31';DueDate<'2027-01-07'` | 49,157 | 2 | 49,157 |
   | `InvoiceDate>='2026-09-01';InvoiceDate<'2026-10-01'` | 49,078 | 38 | 49,078 |
   | `PaymentDate>='2026-02-01';PaymentDate<='2026-02-28'` | 8,369 | 6 | 8,369 |
   | `ApprovalStatus<>'Not required';ApprovalStatus<>'Required'` | 44,230 | 1,537 | 44,230 |

   `BETWEEN` returns HTTP 400 and `IN (...)` returned 0 instead of 46. **The
   rule that follows:** Oracle filters only *narrow the read* — send **at most
   one condition per field**, using only tested operators, and the **engine
   re-applies every condition to the rows it received**.

### 4.2 The pod's value vocabulary — measured from the rows, not guessed

**Corrected 2026-12-31: the first list here was incomplete.** Counting a few
candidate strings is not a value set; the value set must be read from the rows.

| Field | Values measured on the pod |
|---|---|
| `ApprovalStatus` | **all 9 values, verified:** Not required 42,693 (non-cancelled 42,043) · Required 4,943 · Workflow approved 1,356 · Manually approved 122 · Initiated 40 · Resubmit for approval 8 · Rejected 6 · Stopped 4 · Held from approval 1 |
| `PaidStatus` | Paid 38,834 · Unpaid 10,329 · Partially paid 10 |
| `ValidationStatus` | Validated 47,927 · Canceled 650 · **Not validated 357** · Needs revalidation 152 — reviewer counted **8** |
| `AccountingStatus` | Accounted 48,144 · Unaccounted 992 · **Partially accounted 9** — reviewer counted **4** |
| `InvoiceStatus` | Completed 43,028 · Incomplete 17 |

This is the layer spire's KG never had: **`pending` is one of these values; the
other five of `ApprovalStatus` have no filter at all.**

**And the earlier claim that "approved is not a value on this pod" was wrong**
— it tested only the literal string `Approved` (0 rows). `Workflow approved`
(1,356) and `Manually approved` (122) both exist. A word like *approved* must
resolve to a **declared value set** or be refused, not guessed — and because the
engine rejects a value that is not on its list, **a short list blocks valid
questions**.

### 4.3 The generated catalogue is not yet the pod's schema

`invoices`: **pod 100 attributes, OpenAPI catalogue 93** — 7 missing:

`DueDate`, `InvoiceStatus`, `InvoiceStatusCode`, `Exception`, `ExceptionCode`,
`DocumentName`, `StreamDefinitionCode`

`DueDate` is the field an **aging bucket** needs. A generated layer must merge
the **live row shape** (one `GET ?limit=1`) into the OpenAPI attribute set, not
trust the spec alone.

### 4.4 Queryability is not uniform — 6 of 24 probes touch a non-filterable column

The catalogue's `queryable` flag was confirmed against the pod:

| Identifier | catalogue | pod |
|---|---|---|
| `receivablesInvoices.DueDate` | not queryable | **HTTP 400** *"The attribute(s) [DueDate] are not queriable."* |
| `receivablesInvoices.InvoiceCurrencyCode` | not queryable | **HTTP 400** |
| `purchaseOrderSchedules.ReceivedQuantity` | not queryable | **HTTP 400** |
| `suppliers/sites.Status` | not queryable | **200** — pod *can* filter it (catalogue flag is wrong) |

So a probe that needs `DueDate` bucketing on AR invoices (98.11, 98.14) must
**fetch and bucket client-side** — the attribute is *returned* in the row but
not *filterable*. This is the `capped scan` caveat from §8.2 of the FIX_PLAN:
the answer must state what it scanned.

### 4.5 Correction — probe 100.9 is **expressible**, not blocked

The probe marked 100.9 (*"Summarize AP liability balances by GL liability
account"*) **blocked**, on the reasoning that the liability side lives on
`invoiceDistributions` behind the line's opaque `links[0].href`.

**That was wrong.** An independent report (`docs/design/anthropic-report/`)
pointed out that **`LiabilityDistribution` is on the invoice row itself**. I
verified it on dev37:

```
GET /invoices?limit=5&fields=InvoiceNumber,LiabilityDistribution  →  200
  101.10.22100.000.000.000
  101.10.22100.000.000.000   (every sampled invoice carries a value)
```

So 100.9 is **`sum(InvoiceAmount − AmountPaid)` group by `LiabilityDistribution`
on `invoices`** — no child path, no href. **Verdict: expressible.**

**And the reconciliation row is a correction too.** 100.12/100.13 are answered by
**`ReconciledFlag`**, which filters at Oracle:

```
GET /payablesPayments?q=ReconciledFlag=false&totalResults=true  →  1,849
        (includes 70 voided; excluding Voided = 1,779 = the SQL truth)
GET /payablesPayments?q=ReconciledFlag=true&totalResults=true   →  6,638
```

Spire already fetches that field (`src/spire/mcp_server/tools/fin_reference.py:464`)
and never declared it.

**Net after both corrections: 24 of 24 are *expressible*** — 11 directly, 3 more
after this correction, 5 metrics, 4 paths, 0 blocked. The only limit left in this
set is **100.11 (payments ↔ bank statements)**: no join key on either side.

### 4.6 What the probe does **not** show — it counted rows, not correct answers

**Corrected 2026-12-31 (reviewer's correction C).** Running a query is not
answering it. Against the supplied SQL, **10 of the 13 live queries select
different rows**:

| Prompts | Probe | SQL | Why |
|---|---:|---:|---|
| 99 #1, #12, #15, #18, #22 | 10,339 | 9,618 | includes **cancelled** invoices (`;CanceledFlag=false` → 9,689; schedules 9,618) |
| 99 #8 | 5,396 | 4,629 | counts `Initiated` as approved |
| 99 #9 | 6 | 25 | current status, not rejection **history** |
| 99 #14 | 4,925 | 40 | `Required` instead of `Initiated` |
| 99 #17 | 42,693 | 42,051 | includes cancelled, drops resubmitted |
| 100 #14 | 1,849 | 1,779 | includes **voided** payments |
| 100 #8 | 294 | 294 | **matches** |

**The gap is not the query language — every one of these queries runs. The gap
is the definition**: what counts as cancelled, voided, approved, submitted. So
the probe's claim is narrowed to what it proves:

> **24 of 24 are expressible.** Correctness is a separate, measured question and
> lives in the meaning list (L5) — which is exactly why step 0a is first.

---

## 5. What the probe shows about the root cause

| Claim (FIX_PLAN §7) | Probe evidence |
|---|---|
| The schema is complete; the bottleneck is the query vocabulary | 14/24 express directly over existing columns; **0** needed a new column |
| Family A (14) = a missing operator/metric layer | 9 of 14 express with `sum`/`count`/`group_by`/`rank` alone; 5 need a declared metric (bucket / ratio / duration / period-over-period) |
| Family B (10) = a missing path + a name-resolution table | 6 of 10 express as two predicates on **existing** columns once composition (`;`) and the value vocabulary exist; 4 need a generated path |
| Some things are not solvable | 1 of 24 was marked blocked (`invoiceDistributions`, opaque href) — **corrected in §4.5**: `LiabilityDistribution` is on the invoice row, so **24 of 24 are expressible** |
| The query is right when it runs | **no** — §4.6: SQL differs on **10 of 13** live queries; what is missing is the *definition*, not the language |

**Net:** **24 of 24** refused prompts are **expressible** with
`L1 schema + L2 values/vocabulary + L3 paths + L4 operators + L5 metrics` —
and **0 of those 13 live queries is proven correct** until the meanings are
agreed. Running is not answering.

---

## 6. What this means for the plan

1. **Sequence the work by value:**
   - **L4 operators** (`sum`, `count`, `avg`, `group_by`, `rank`, `filter`,
     `having`, `bucket`, `ratio`, `period_over_period`, `derived_duration`) —
     closes 9 now plus 5 with L5;
   - **L2 value vocabulary** (the table in §4.2) — needed for any status word;
   - **L3 path graph** (from the 283 Payables FKs + child collections) — the 4
     family-B path prompts;
   - **L5 metrics** (5 definitions, signed).
2. **Add the found quirks to the pack as declared behaviour facts**:
   `;` = AND, same-field double clause overrides, `and` breaks, a date in a
   compound needs `;`, and the per-attribute `queryable` flag must be measured
   (not taken from the spec).
3. **The schema layer must come from the pod row shape**, not only the OpenAPI
   spec: 7 invoice attributes (incl. `DueDate`) exist on the pod and not in the
   spec.
4. **Scope to write into Phase 0→3:** the 24 probes are a ready-made acceptance
   set for L4/L5.

---

## 7. Reproduce

```bash
cd /home/bhagavan/aura/new-spire
/home/bhagavan/virtenv/spire/bin/python scripts/probe_holistic_queries.py
# → table on stdout, JSON at docs/design/probe_holistic_results.json
```

Pod variables used read-only: `IKS_FUSION_BASE_URL`, `IKS_FUSION_USERNAME`,
`IKS_FUSION_PASSWORD` (dev37; `GET` + `totalResults` only — no writes).

*End of probe. Companion documents: `docs/design/FIX_PLAN_FRAMEWORK.md` (§5
evidence, §9 design, §11 the 72-row table), `docs/design/ANALOGY_AND_ROOT_CAUSE.md`.*
