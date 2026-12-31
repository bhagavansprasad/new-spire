# Why Spire refuses a prompt it has the data for

**The analogy, the measurement, and the root cause — written so a reader can
explain it back to someone else without reading the code.**

Date: 2026-12-31
Subject: **spire** — natural-language query over Oracle Fusion Cloud
(`/home/bhagavan/aura/spire`, read-only for this analysis)
Companion documents:
`docs/design/FIX_PLAN_FRAMEWORK.md` (the plan),
`docs/design/PROBE_HOLISTIC_QUERIES.md` (the measurement that tests it).

---

## 0. The whole thing in six sentences

Spire was given the whole dictionary — 3,204 tables, 909 views, 11,503 Payables
columns, 283 foreign keys, 548 REST resources, 168,705 pod columns. What it
built with them is a **phrasebook**: one entry for each sentence shape it has
already been taught. When a user says a sentence in the phrasebook, it answers.
When they say one it has never seen — even though every word in it is in the
dictionary — it refuses. On 72 user prompts it **answers 40 and only 22 are
right (31%)**; **31 are refused**, and **4 are wrong in a way that looks
normal** (a condition silently dropped). 
**Not one of the refusals was "this column does not exist"**. They
were all of the form *"this operation / this crossing-between-tables is not
declared"*. Because a question needs **verbs** (sum, average, group-by), not
only **nouns** (columns), and spire's verbs are a short hand-written list.

---

## 1. Analogy 1 — the dictionary and the phrasebook

| You gave it | What it is |
|---|---|
| tables, views, columns, types, keys, REST endpoints | **a dictionary** — every word that exists |

| It built | What that is |
|---|---|
| 2,558 named filter rows, 681 filter names, 3,333 named fields, 40 declared joins, 19 named aggregation tools, 143 prompt-file rule books (1.1 MB) | **a phrasebook** — one entry per sentence already taught |

A dictionary tells you which words exist. It does not tell you how to build a
sentence. A phrasebook lets you say exactly the sentences in it — and nothing
else. **Spire has a complete dictionary and a phrasebook with a few hundred
entries**, and a user prompt that is not in the phrasebook is refused even when
every one of its words is in the dictionary.

**The number that makes the point** (measured on the live knowledge graph and
catalogue, 2026-12-31):

| | value |
|---|---:|
| attributes on the REST `invoices` resource (pod) | **100** |
| attributes spire can be asked about at all (24 fields ∪ 14 filter fields) | **23** |
| **invisible to the parser** | **77** |

*77 of 100 invoice columns cannot be asked about — not because they are missing
from the pod, but because nothing maps a prompt word to them.*

---

## 2. Analogy 2 — the nouns are complete; the sentence needs verbs

> **A schema is a list of nouns. A question needs a verb, a relation, and a
> definition.**

| Part of a question | What it needs | Does spire have it? |
|---|---|---|
| **Nouns** — the things (`InvoiceAmount`, `ApprovalStatus`, `DueDate`) | columns | **Yes — complete** (11,503 Payables columns) |
| **Verbs** — what to do with them (`sum`, `average`, `count`, `group by`, `rank`, `bucket`, `ratio`, `compare`, `period over period`) | an **operator algebra** | **No — a hand-written list of 19 named aggregation tools, and spire's own rule says "a different grouping or measure is a different tool"** |
| **Relations** — how two things connect ("the supplier of this invoice") | a **join graph** | **Partially — 40 declared edges for 221 entities, while the Payables dictionary alone documents 283 foreign keys** |
| **Definitions** — what a word *means* ("outstanding", "overdue", "aging bucket", "early payment") | a **metric catalogue** | **No — these do not exist anywhere; a schema can never contain them** |

The clearest single example, measured on the pod:

| | the column | the only thing the vocabulary can say about it |
|---|---|---|
| `ApprovalStatus` | a column with **9 values on this pod** — `Not required` 42,693 (42,043 non-cancelled) · `Required` 4,943 · `Workflow approved` 1,356 · `Manually approved` 122 · `Initiated` 40 · `Resubmit for approval` 8 · `Rejected` 6 · `Stopped` 4 · `Held from approval` 1 | **`pending`** — one named filter, defined as `ApprovalStatus='Required'` |

So a question about any of the **other three values** is unexpressible. The
vocabulary holds a *decision* (`pending`), not a *column* (`ApprovalStatus`).
This is why *"Which invoices have been approved but are not yet paid?"* is
refused — the system cannot say `ApprovalStatus = 'Manually approved' AND
PaidStatus <> 'Paid'`, because the language has no way to write the first half.

The same arithmetic explains the two biggest refusal families:

| Family | Refusals | Why it runs out |
|---|---:|---|
| **A — operation not declared** | **14 (45%)** | 19 aggregation ops; each (measure × grouping) would be another tool — a product space, enumerated by hand |
| **B — filter owned by another entity** | **10 (32%)** | 40 declared edges vs 283 documented FKs; the join graph was never generated |

**A + B = 77% of the refusals.** Close them and 97% are closed (three are honest
or out of scope).

---

## 3. Analogy 3 — the seven hands a word must survive

A word in a prompt has to be carried by **seven** places before an answer can
come out:

| # | Representation | What is typed by hand |
|---|---|---|
| R1 | the corpus (tables, views, REST) | scraped — the only genuinely generated layer |
| R2 | the knowledge graph (entities, filters, fields, edges, vocabulary) | **2,558 filters, 3,333 fields, 40 edges, 1,020 terms** |
| R3 | the tools | **253 hand-written MCP tools in 114 files** — projection lists, row caps, pod quirks in docstrings |
| R4 | the parser | **143 `.sysprompt` files, 1.1 MB**, 19 `_apply_*` repairs, 76 `re.compile` in a 5,571-line file |
| R5 | the planner | hard-coded registries (`_AGGREGATION_TOOLS` 19, `_COMPARISON_TOOLS` 3, …) |
| R6 | the synthesizer | 19,194 lines, 3,809 of them answer prompts |
| R7 | the test corpora | 410 prompts with `# Predict:` lines |

**A prompt is answerable only if all seven carry its words.** A refusal means
*one* of the seven dropped it — and it is not always the same one. That is why
the same *kind* of failure keeps coming back, and why every fix lands somewhere
different. It is also why adding a capability means typing the same word into
seven places by hand; miss one and it fails at that seam. That is the
"one fix per prompt" feeling, exactly.

---

## 4. Analogy 4 — the photocopier

One of the seven hands is a language model. Even at temperature 0 the same
sentence was read differently between two runs: **5 of 13 prompts** flipped
across three cold parses (`G50`–`G54`). Think of a photocopier that sometimes
changes a digit — no matter how good the form is, you cannot trust the count.

**The lesson is not "use a better copier".** It is that a decision which *can* be
made by a table must be made by the table. Determinism has to come from a list
of names and values, not from a sample.

This costs money too: the parser is sent **85,849 tokens per prompt** (6.18 M
input tokens for the 72 prompts) because the rule book is prose.

---

## 5. Analogy 5 — the shelf that does not exist

No grammar can produce a book that is not on the shelves. There is **no foreign
key** joining an AP payment to a bank statement line on this pod (issue G24). A
good system says *"there is no link — here is what I can compare instead"*
(amount ± N days, clearly labelled a heuristic) rather than joining on a lucky
guess.

---

## 6. Why giving it all the tables, views, columns and endpoints did not help

Because that is a description of **what exists**, not of **what can be asked**:

| The schema has | The query language accepts |
|---|---|
| `ApprovalStatus` (a column, 9 values) | `pending` (one decision) |
| `InvoiceAmount`, `AmountPaid` (columns) | `unpaid` (a decision), and 19 named aggregations |
| `PaidStatus` (a column, 3 values) | `unpaid`, `paid_only`, `overdue` — three decisions |
| `283` foreign keys (Payables) | `40` edges |
| `9,012` queryable attributes | `2,558` filters (~12 per entity, max 24) |

The schema is complete and still small compared with what a language can ask.
The missing piece is the **layer that turns a column into a predicate, an
aggregation, or a path** — and it was never built, because the first version of
each answer was written as a *phrase*, one prompt at a time, in prose.

**This is also why the fix never converges**: a new phrasing becomes a new
regex (19 `_apply_*` repairs, 76 `re.compile`), or a new filter row, or a new
tool — one at a time, forever.

---

## 7. Why the system refuses rather than guessing

The parser is instructed, in its own words:

> *"Only produce a normal Intent (unanswerable=false) when the question maps
> cleanly onto the allowed entities and filters."*
> — `src/spire/nl_parser/context/core/signoff.sysprompt`

Given a closed list and a question outside it, the model has exactly **two legal
moves**:

1. **Force-map** to the nearest declared filter — which yields a wrong answer
   (the "a wrong value became the right value" family).
2. **Refuse** — which yields the 31 refusals.

There is **no third move: compose.** "Put a predicate on this column, another on
that column, and intersect them" is not in the language. That single missing
ability is why 14 prompts are refused for lack of an operator and 10 for lack of
a path.

---

## 8. The analogy in numbers

| Measure | Value | Where |
|---|---:|---|
| commits / merged PRs | 1,825 / 361 | `git log` in spire |
| source lines | 124,103 | `src/spire` |
| MCP tools (hand-written) | 253 in 114 files | `src/spire/mcp_server/` |
| parser | 5,571 lines, 76 regexes, 19 repairs | `src/spire/nl_parser/parser.py` |
| rule book | 143 `.sysprompt` files, 1.1 MB | `src/spire/nl_parser/context/` |
| KG: entities / filters / fields / edges / terms | 221 / 2,558 / 3,333 / 40 / 1,020 | live KG, 2026-12-31 |
| KG aggregation ops / comparison ops | 19 / 3 | `src/spire/planner/registries.py` |
| schema: Payables objects / columns / FKs | 203 / 11,503 / 283 | `docs/.../payables_DOSSIER.md` |
| schema: REST-queryable attributes | 9,012 of 11,547 | catalogue (new-spire) |
| **invoice attributes reachable** | **23 of 100** | measured |
| unseen prompts: correct / answered / refused / error | **22 / 40 / 31 / 1** | `evidence/w28_set{98,99,100}_verbose.log` + `anthropic-report/03_SCORECARD_72.md` |
| refusals: family A / B / D / C / E | **14 / 10 / 3 / 3 / 1** | `docs/design/FIX_PLAN_FRAMEWORK.md` §5.2 |
| **wrong answers (silent drop)** | **4** — 99 #16, #21, #24, #32 | `anthropic-report/03_SCORECARD_72.md` |
| prompts that flip between runs (temp 0) | 5 of 13 | `docs/.../gaps/G50`–`G54` |
| tokens spent parsing one prompt | 85,849 (prototype: **5,900**) | `evidence/w28_*_verbose.log` |

**And the independent prototype built on this analysis** (`docs/design/anthropic-report/`) — **no prompt rule anywhere**, same five layers, 353-line engine: **22 correct → 43 correct** on the same 72, and **45 right of 58 prompts it had never seen**. That is the evidence that a *grammar* works where the phrasebook did not.

---

## 9. What "holistic" looks like, in the same analogy

**Stop writing a phrasebook. Give the machine a grammar.**

| Layer | Today | Holistic |
|---|---|---|
| **Nouns** (schema) | complete — and mostly unused | **generated from the corpus + the pod's live row shape** (the spec alone misses 7 invoice attributes, including `DueDate`, which every aging bucket needs) |
| **Verbs** (operators) | 19 named aggregations | **~15 fixed operators** — `filter`, `list`, `count`, `sum`, `avg`, `group_by`, `rank`, `bucket`, `ratio`, `period_over_period`, `derived_duration`, `compare`, `having` — over *any* column |
| **Relations** (paths) | 40 hand-declared edges | **generated** from 283 FKs + child collections (invoices 10, POs 16, suppliers 21) |
| **Definitions** (metrics) | none | **a small signed catalogue** — `outstanding`, `overdue`, `aging_bucket` — each with a date field and boundaries |
| **Values** (vocabulary) | 1,020 curated terms | the pod's real values, **read from the rows**: `ApprovalStatus` 9 · `PaidStatus` 3 · `ValidationStatus` 8 · `AccountingStatus` 4 |

**One caveat the values expose — the meanings can contradict each other.** The
first 22-meaning list used `Not required` (42,043 non-cancelled invoices) for
**both** "approved" *and* "not yet entered the approval process"; `Required`
(4,943) means approval has not started yet "not yet entered" leaves it out; and
"outstanding" ignores supplier credits (9,689 unpaid = 9,618 with money owed +
28 credits + 27 zero-remaining + 16 with no installment). Those are **business
definitions — the sponsor decides, not the engine**; if the decision differs
from the SQL, the SQL is changed and the prompt rescored.
| **Who decides** | the model reads 1.1 MB of prose and *chooses* | the **table** decides; the model may only pick from what the table declares |

Then *"Which invoices have been approved but are not yet paid?"* is not a new
capability — it is:

```
resource: invoices
where:    ApprovalStatus <> 'Required' AND PaidStatus <> 'Paid'
```

Two predicates on two existing columns. One rule replaces 10 refusals.

**The probe tested exactly this** (`docs/design/PROBE_HOLISTIC_QUERIES.md`): of
the 24 A/B refusals, **14 express directly**, 5 need a declared metric, 4 need a
generated path — and the one that looked blocked (`LiabilityDistribution`) turned
out to be **on the invoice row** (§4.5), so **24 of 24 are expressible**. The 13
predicates that could be sent to the pod **all compiled (HTTP 200)** and returned
between 6 and 42,693 rows — **but running is not answering**: against SQL, 10 of
those 13 returned *different rows* (cancelled invoices, voided payments,
`Required` vs `Initiated`). The missing piece there is the **definition**, not the
grammar — which is why agreeing the meanings is the first step.

**And a prototype has already shown the grammar works.** An independent report
(`docs/design/anthropic-report/`) built a **353-line engine with no rule for any
prompt**, added a 22-line meaning list, and moved the same 72 prompts from
**22 correct → 43 correct** (and **45 of 58 never-seen prompts** right). That is
the proof of the claim above: the engine carries no prompt rule; capability grew
only by declarations.

**And a refusal becomes a named data gap:** not *"the system can't do this"* but
*"no metric `outstanding` is declared on Invoice — add one row: `sum(InvoiceAmount −
AmountPaid) where PaidStatus in (Unpaid, Partially paid)`."*

---

## 10. What remains impossible — the shelf that is not there

| Limit | Proof | What the system must do |
|---|---|---|
| **No join key**: AP payments ↔ bank statement transactions | measured twice (no FK, no shared key); *not* G24 — G24 is payment-invoice → invoice and is fixed | refuse, or a declared heuristic labelled as such |
| **Returned but not filterable**: `receivablesInvoices.DueDate` → HTTP 400 "not queriable" (likewise `InvoiceCurrencyCode`, PO-schedule `ReceivedQuantity`) | probe §4.4 | fetch and filter client-side, disclose the scan |
| Per-invoice GL journal detail is not in the REST API | G47 family | state the basis |
| A total over a capped scan is a sample | G17/G28/G33/G49 | label it, or scan fully |
| Business definitions cannot be inferred | — | declare and sign, or refuse |
| A model-chosen decision cannot be promised stable | 5 of 13 flips at temp 0 (spire); 9 of 72 varied across 3 runs (prototype) | a table decides |

**Two things that looked impossible, and are not:** `LiabilityDistribution` is
on the invoice row; `ReconciledFlag` filters at Oracle (1,849 including 70 voided;
**1,779 excluding voided = SQL truth**). The
boundary is smaller than this document first claimed — and every line left in it
is measured.
| Some columns cannot be filtered — `receivablesInvoices.DueDate` is *returned* but **HTTP 400 "not queriable"** | probe §4.4 | fetch and filter client-side, disclose the scan |

**One sentence:** a schema can tell you what *is*; it can never tell you what *is
not there*, nor what a word should mean. That is the boundary of what any
"holistic" design can promise — and it must be stated rather than papered over.

---

## 11. The takeaway, in one line

> Spire is not failing because it lacks knowledge of Fusion. It is failing
> because it holds that knowledge as **a closed, hand-written list of question
> shapes**, while a question is a sentence in **an open language**. A holistic
> fix is possible precisely because the open space is already documented and
> measurable — **9,012 queryable attributes, 283 foreign keys, 4 status
> vocabularies** — and the only thing missing is the **grammar that joins them**.

---

### Glossary

| Term | Plain meaning |
|---|---|
| **resource** | a Fusion REST collection, e.g. `invoices` |
| **attribute** | a field on it, e.g. `InvoiceAmount` |
| **operator** | a query verb: `sum`, `group_by`, `rank`, `bucket` |
| **metric** | a named business definition: `outstanding = sum(InvoiceAmount − AmountPaid) where PaidStatus in …` |
| **path** | how entity A reaches entity B (FK, child collection, declared key) |
| **seam** | the layer at which a word is dropped |
| **capped scan** | a read limited by a page cap — its total is a sample |
| **defect-shaped refusal** | a refusal where the entity already declares the same capability under another name |

*End of document. Sources: `docs/design/FIX_PLAN_FRAMEWORK.md` (evidence §5–§8),
`docs/design/PROBE_HOLISTIC_QUERIES.md` (the test), spire paths as cited (§8).*
