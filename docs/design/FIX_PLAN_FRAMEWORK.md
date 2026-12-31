# FIX PLAN — from per-prompt patches to a generated query layer

**Document control**

| | |
|---|---|
| Status | **PROPOSAL — for approval.** No code written. Nothing committed on account of this document. |
| Date | 2026-12-31 |
| Prepared for | Sr. Principal Engineer (approval), sponsor bhagavan |
| Subject system | **spire** — NL query over Oracle Fusion Cloud (`/home/bhagavan/aura/spire`, 1,825 commits, 361 merged PRs) |
| Companion PoC | **new-spire** — REST-only promptkit (`/home/bhagavan/aura/new-spire`, 3 PRs) |
| Provenance rule | spire paths are cited **read-only** for evidence. Nothing from spire is copied into new-spire, and nothing in spire is edited by this plan. |
| How to verify | Appendix B lists every command used to produce every number in this document. |

---

## 0. One paragraph for the approver

Spire has been given a **complete** schema: 3,204 tables, 909 views, 548 REST resources, 11,503 documented Payables columns, 283 foreign keys, and the pod's own column inventory (168,705 columns). It has 124,103 lines of code, 253 hand-written MCP tools, 277 test files, 68 registered gap files, and a 49-gap fix round that landed 361 guard tests. On 72 user prompts it **answers 40 (56%) and refuses 31 — but only 22 of the 72 answers are actually correct (31%)**: 11 are incomplete, 4 are wrong (a condition was silently dropped), 3 returned no data (see §5.1). **Not one of the 31 refusals is "the column is missing."** They are almost all *"this operation is not declared"* (14) or *"this filter belongs to another entity"* (10) — i.e. the schema is complete and the **language-to-query semantic layer is not**. We propose to build that layer as **two generated artefacts (schema, join paths) plus two small curated catalogues (operators, metrics)**, and to let the LLM resolve words into that vocabulary rather than plan freely. On the measured evidence this closes an estimated 26–30 of the 31 refusals. Some things are **not** solvable — a join the pod does not carry, an out-of-scope report layout, a total over a capped scan — and the plan names them instead of pretending. **The ask: approve Phase 0a (agree the 22 meanings) and 0b (repeatable scoring) now, and the definition of done — 60 correct of 72 as a target (arithmetic 52–56, measured so far 43), with wrong answers measured and falling.** An independent reviewer has agreed with the direction and with starting on 0a — and, after revision 4, **has no objection to step 1** once the four points in §8.8–§8.11 are settled (§8.7, §8.8–§8.11).

> **Revision 5, 2026-12-31.** Built on revision 4 and the reviewer's response to it (agree to start **0a and 0b**; four points before step 1; `09_REVIEW_OF_REVISION_3.md` and the reviewer's second letter). Added: **§8.8 the 0a meaning conflicts** (the meanings contradict each other — the sponsor decides), **§8.9 SQL for all 19 hand-checked prompts** (both baselines restated under the "matches SQL" rule), **§8.10 "today 4" is not comparable with the engine's 7–9** (recount spire by the unwarned rule; step 3 gains the unwarned gate), **§8.11 "no stored copy" defined** (a question may read what it needs without keeping it, time limit, partial answers disclose). Also fixed the six leftover lines the reviewer listed.
>
> **Revision 4** added: the probe counted rows not correct answers (§8.4a), the value lists were incomplete (§8.4 item 2 — all **9** `ApprovalStatus` values), and the 60–66 estimate did not add up (§8.1: 52–56; 60 is a target).

---

## 1. The ask

| # | Decision | Why now |
|---|---|---|
| 1 | Approve the **diagnosis** (§7): the bottleneck is a missing query-semantics layer, not missing schema | 72-prompt evidence (§5) |
| 2 | Approve the **design** (§9): 5 layers, 2 generated + 2 curated + 1 engine | closes 71% of refusals with two catalogues |
| 3 | Approve **Phase 0a/0b first** (§12, §8.7): agree the 22 meanings and freeze repeatable scoring | without it, "is this better?" is unanswerable — and the meanings are the gap (§8.4a) |
| 4 | Approve the **definition of done**: 60/72 as a **target**, wrong answers *given without a warning* measured and falling, remaining refusals named | makes the work falsifiable without over-claiming |

Not asked: a rewrite of spire. The stage pipeline, the deterministic planner, the KG, the guard tests and the corpora stay (§10).

---

## 2. Problem statement

### 2.1 In the sponsor's words (verbatim, 2026-12-31)

> 1. "I keep getting refused prompts, inspite of adding tables, views, columns, schema and REST API details at the beginning"
> 2. "After some time, it has become I need to give a fix every prompt, I wanted to be generic because it has all the details"
> 3. "I need to get the columns based on the prompt"
>
> "I spend enough time in understanding gaps, where to fix, which part of the pipeline, but had very little success."

All three are symptoms of **one** structural condition: *a capability must be declared in seven places before spire can answer, and the seventh hand is a model sample.*

### 2.2 Formal statement

Let a prompt be a sentence $p$ and the Fusion API a set of resources $R$ with attributes $A$, relationships $E$, and a pod behaviour function $\beta$. Today spire answers $p$ iff a hand-written entry exists in each of seven representations (rows **R1–R7**, §7.1). The capability surface is therefore **the intersection of seven hand-maintained sets**, which grows by enumeration (one prompt class at a time), not by composition.

The measured consequences:

| Symptom | Measurement | Where |
|---|---|---|
| Refusals on unseen prompts | 31 of 72 (43%) | `evidence/w28_set{98,99,100}_verbose.log` |
| The same failure class returns | 10 seam families, PF-1 … PF-10 | `docs/fusion_applications/gaps/HUNTING_PLAN.md` §12 |
| Per-prompt patch growth | 19 `_apply_*` repairs, 76 `re.compile` calls, 5,571-line `parser.py` | `src/spire/nl_parser/parser.py` |
| Non-determinism of the decision | 5 of 13 BIP prompts differ across 3 cold parses at temperature 0 | `docs/fusion_applications/gaps/G5_no_stability_contract.md` |
| Context cost per prompt | 72 parse calls, **85,849 input tokens average**, 6,181,103 total | `evidence/w28_set*_verbose.log` |
| False statements about data | "the pod holds no value" when the column exists | `docs/fusion_applications/gaps/G21_country_column_blank_after_projection.md`, `.../G22_phantom_enabled_column.md` |

### 2.3 What "done" looks like

1. A prompt that names any attribute in the resource's vocabulary, and any filter on any entity reachable by a path, **gets planned without new code**.
2. A prompt outside the vocabulary gets a refusal that **names the missing declaration** ("no metric `outstanding` on Invoice — add one row"), not a general "cannot".
3. Adding a capability is **one declaration**, not seven edits.
4. The same prompt returns the same answer on repeat runs (tabled decisions, not sampled ones).
5. The honest refusals stay honest: no invented join, no sample presented as a total.

---

## 3. The analogy (plain language)

**3.1 You gave it a dictionary, and it built a phrasebook.**

Spire was handed the whole dictionary: every table, view, column, REST resource, foreign key and endpoint. A dictionary tells you what words exist — it does not tell you how to build a sentence. So spire wrote itself a **phrasebook**: one entry per sentence it has already seen. The 253 tools, 143 `.sysprompt` files (1.1 MB), 19 repairs and 67 regexes *are* the phrasebook. When a user says a sentence that is in the phrasebook, it answers instantly. When a user says a sentence the phrasebook has never seen — even though every word in it is in the dictionary — it says *"I can't"*.

**3.2 The seven hands.**

A word has to travel through seven hands before an answer comes out (corpus → knowledge graph → tool → parser prose → repairs → planner registry → answer template). A refusal means *some* hand dropped it — and it is not always the same hand. That is why each fix lands somewhere different, and why the same *kind* of failure keeps coming back. Adding a capability today means writing the same word into seven places by hand; miss one and it fails at that seam. That is symptom 2 exactly: "one fix every prompt."

**3.3 The photocopier.**

One of the hands is a language model. Even with temperature 0, the same sentence came back with two different readings in 5 of 13 trials. It is a photocopier that sometimes changes a digit: no matter how good the form is, you cannot trust the count. **Determinism has to come from a table, not from a sample.**

**3.4 The shelf that does not exist.**

No grammar can produce a book that is not on the shelves. There is no foreign key joining an AP payment to a bank statement line on this pod. A good system says "there is no link — here is what I can compare" rather than joining on a lucky guess.

### 3.5 The mapping

| Analogy | System | Evidence |
|---|---|---|
| Dictionary | corpus + generated schema: 3,204 tables, 909 views, 548 REST resources, 11,503 Payables columns | `docs/fusion_applications/dossiers/financials/{tables,views,rest_resources}.json` |
| Phrasebook | 253 tools + 143 sysprompt files + repairs + regexes | `src/spire/mcp_server/server.py`, `src/spire/nl_parser/context/` |
| Seven hands | the seven representations (§7.1) | this document §7 |
| Grammar missing | no operator catalogue, no metric catalogue, no path graph | §5.2 families A, B, D |
| Photocopier | model parse at temp 0 flipping 5/13 | `docs/fusion_applications/gaps/G50_ap_invoice_aging_outcome_flips.md` … `G54_unposted_journals_outcome_flips.md` (all five named in §14.2) |
| Empty shelf | no FK payments ↔ bank transactions | `docs/fusion_applications/gaps/G24_no_paymentinvoice_to_invoice_link.md` |

---

## 4. Efforts to date — what was built, what it produced

### 4.1 By the numbers (all measured 2026-12-31)

| Dimension | Measure | Path |
|---|---:|---|
| Commits / merged PRs | **1,825 / 361** | `git log` in `/home/bhagavan/aura/spire` |
| Python, `src/spire` | **124,103 lines** | `find src/spire -name '*.py' \| xargs wc -l` |
| — MCP server + tools | 72,056 lines, **253 `@mcp.tool()` tools in 114 tool files** | `src/spire/mcp_server/` |
| — synthesizer | 19,194 lines (of which 3,809 are prompt text) | `src/spire/synthesizer/` |
| — parser | 14,210 lines; `parser.py` 5,571 lines, 76 `re.compile`, 19 `_apply_*` repairs | `src/spire/nl_parser/` |
| — planner | 4,660 lines | `src/spire/planner/` |
| — executor | 1,007 lines | `src/spire/executor/executor.py` |
| Tests | **277 `test_*.py`**; 361 guard tests added in the last fix round | `tests/` |
| Gap files | **68** (G1 … G68) | `docs/fusion_applications/gaps/` |
| Prompt sets | 101 files; **410 prompt blocks** in the fix round | `prompts/financials/` |
| System prompt corpus | **143 `.sysprompt` files, 1.1 MB** | `src/spire/nl_parser/context/` |
| Generator scripts | ~80 in `scripts/`, 40+ `gen_wNN_kg.py` one-shot generators | `scripts/` |

**The cost, in one line:** 124k lines and 361 PRs bought a system that answers a *known* sentence class deterministically and refuses an *unknown* one — because capability is typed in by hand, seven times, one sentence class at a time.

### 4.2 The last fix round, honestly (Window 21–27, 2026-12-26 → 12-30)

| Measure | Result |
|---|---:|
| Gaps closed in 7 groups (A–G) | **49** |
| Guard tests added | **361** |
| Gate after every gap | 21 pass / 0 fail |
| Whole-set run (sets 44–92) | **410 prompts: 348 answer / 61 refusal / 1 timeout / 0 error** |
| Matched its own `# Predict:` line | **402 of 410** |
| **New gaps the round's own stability check found** | **G50–G54 (5)** |

The round was executed well — nine-question root cause per gap, revert control, guard test, gate. And it still found **five new defects in its last measurement**, because the decision itself flips between runs (§6.3). That is the strongest single argument that more gaps of the same kind are waiting.

### 4.3 What worked — keep it

| Holds | Evidence |
|---|---|
| Stage pipeline (classify → parse → plan → execute → synthesize → render) | failures localise to one stage |
| **KG as planner, deterministic** | `generate_plan(intent, reference_date)` makes no model call — `src/spire/planner/planner.py:108` |
| Guard tests + matrix/depth corpora | 277 test files |
| Hallucination guard | `src/spire/synthesizer/response_validation.py` (955 lines) |
| Honest refusal as a first-class outcome | refusal flavours in `src/spire/nl_parser/result.py` |
| A pattern register for every gap | `HUNTING_PLAN.md` §12 |

---

## 5. Evidence 1 — the 72 user prompts (Window 28, 2026-12-31)

**Why this is the most useful evidence in the document:** these are the sponsor's own prompts — **not the sentence classes the system was built for.** Everything else in this document is about a system; this section is about whether it answers questions a real user asks. The **correct** answer rate on these 72 is the honest measure — and note it is **52 new prompts plus 19 repeats**, not 72 unseen (§5.1a).

**Provenance.** Three user-written sets, no overlap with the 410-prompt corpus (all three files record "0 corpus hits"):

- `prompts/financials/98_financials_advcollections_queries.txt` (21)
- `prompts/financials/99_financials_ap_queries.txt` (33)
- `prompts/financials/100_financials_cross_module_ap.txt` (18)
- driver: `temp/w28_run_new_sets.sh`; logs: `evidence/w28_set98_verbose.log`, `evidence/w28_set99_verbose.log`, `evidence/w28_set100_verbose.log`

### 5.1 Run summary

| Set | Prompts | Answered | Refused | Error | Answer rate |
|---|---:|---:|---:|---:|---:|
| 98 — Advanced Collections | 21 | 17 | 4 | 0 | 81% |
| 99 — Payables | 33 | 18 | 15 | 0 | 55% |
| 100 — cross-module AP | 18 | 5 | 12 | 1 | 28% |
| **Total** | **72** | **40** | **31** | **1** | **56%** |

Answer rate falls as the questions get more ambitious: single-entity lookups 81%, Payables aggregates 55%, cross-module 28%.

### 5.1a Answered is not the same as correct — **22 of 72 correct (31%)**

A per-answer re-score of the same logs (`docs/design/anthropic-report/03_SCORECARD_72.md`) found that **only 22 of the 40 "answered" answers are actually right**. This is the honest baseline, and it is the one used in §8.6 and §12:

| Set | Prompts | Correct | Incomplete | Wrong | No data | Refused | Error |
|---|---:|---:|---:|---:|---:|---:|---:|
| 98 — Advanced Collections | 21 | 17 | 0 | 0 | 0 | 4 | 0 |
| 99 — Payables | 33 | **5** | 7 | 4 | 2 | 15 | 0 |
| 100 — cross-module AP | 18 | **0** | 4 | 0 | 1 | 12 | 1 |
| **Total** | **72** | **22 (31%)** | 11 | 4 | 3 | 31 | 1 |

- **correct** — answers what was asked (showing 25 rows of a larger list counts when the total is stated)
- **incomplete** — on topic, but a requested column, total, condition or level of detail is missing
- **wrong** — a condition was dropped or widened, so the rows are not the ones asked for
- **no data** — counted as answered, but returned no rows

**And set 98 is mostly not new.** Its own header says *"20 of the 21 ask the same question as a prompt already in `prompts/financials/advcollections/`… in different words"*. On the **52 genuinely new prompts**, **6 look correct (12%)**. So the earlier "72 unseen prompts" framing in this document is overstated: the real unseen set is 52, and the real baseline on it is 12%.

### 5.1b The four wrong answers — the failure the refusals hide

The 4 wrong answers matter more than the 31 refusals because they look normal:

| Prompt | What spire answered | What was asked | The defect |
|---|---|---|---|
| 99 #16 *partially paid invoices* | all **9,689** unpaid invoices | **10** partially paid | `PaidStatus='Partially paid'` widened to `<> 'Paid'` |
| 99 #21 *partially paid, balances remain* | same | same | same widening |
| 99 #24 *PO-matched invoices* | 22 of 25 rows have **no PO** | matched only | `PurchaseOrderNumber` condition **dropped** |
| 99 #32 *foreign-currency invoices* | 25 rows, **all USD**; no rate | non-USD only | currency condition **dropped**, `ConversionRate` missing |

`src/spire/nl_parser/clause_coverage.py` exists to catch exactly this, and flags **none of the four** — it needs a sentence split on "and"/"but", it stays silent when no other clause was applied, it only knows words that appear in filter names ("partially", "matched", "foreign" pass), and it skips aggregate questions. **This is a fifth family: F — a condition stated and not applied (`silent drop`).** It is the one nobody can see in a refusal count.

### 5.2 The 31 refusals, by family

Grouped by the **shape of the ask**, not by module — because the same shape recurs across modules (see the end of §5.7).

| Family | What it is | 98 | 99 | 100 | Total | Share |
|---|---|---:|---:|---:|---:|---:|
| **A. Operation not declared** — aggregate / group / bucket / ratio / trend / derived duration | the query needs an operator or a named metric the system does not have | 2 | 9 | 3 | **14** | **45%** |
| **B. Filter owned by another entity** — the filter exists in the vocabulary but on a sibling entity | needs a path (FK) or a correct owner | 0 | 5 | 5 | **10** | **32%** |
| **D. Comparison / join** | needs a declared metric pair and a join key | 0 | 0 | 3 | **3** | **10%** |
| **C. Root / vocabulary resolution** | wrong entity picked, or record type unknown | 1 | 1 | 1 | **3** | **10%** |
| **E. Out of scope** — report layout | a BI Publisher layout, not a data query | 1 | 0 | 0 | **1** | **3%** |
| **Total refused** | | **4** | **15** | **12** | **31** | |
| **+ Error** | answer synthesis exceeded the model's output cap (8,246 completion tokens) | | | **1** | **1** | |

**Two families — A (14) and B (10) — are 24 of 31 refusals (77%).** Add C (root/vocabulary) and D (comparison) and you have 30 of 31 (**97%**); the one remaining refusal is a report layout, correctly out of scope.

**Reconciliation with the first reading of this run (recorded honestly).** A first chat-level tally split the same 31 refusals into **seven** families: aggregation 13 · filter-other 9 · root/vocabulary 3 · comparison 3 · include 1 · ambiguity 1 · out-of-scope 1. That tally has two errors and this table is the corrected one:

| Error in the first tally | Corrected |
|---|---|
| set 99 #18 (*"Which suppliers have the highest number of invoices awaiting payment?"*) was omitted from the aggregation family | **A is 14, not 13** (set 99 = 9, not 8) |
| set 100 #16 (inactive supplier site, an **include/edge** ask) was kept separate | folded into **B** — it needs the supplier→sites path, same mechanism |
| set 100 #2 (`missing_identifier` guard) was listed as "ambiguity" | folded into **C** — a root/guard policy, not a capability gap |

**Net: A 14 · B 10 · D 3 · C 3 · E 1 = 31** — consistent with the 72-row table in §11. The earlier shares (42% / 29% / 10% / 10% / 3% / 3% / 3%) therefore become **45% / 32% / 10% / 10% / 3%**.

### 5.3 Representative refusal texts (verbatim from the logs)

| Prompt | Refusal, as the user saw it | Family |
|---|---|---|
| "What is the total outstanding liability in Accounts Payable?" | `unsupported_operation` — *"needs an aggregation/total over invoices; no aggregation op covers AP outstanding totals"* | A |
| "Which suppliers have the highest average invoice values?" | `unsupported_operation` — *"an aggregation (average per supplier, then ranked) that is not one of the supported…"* | A |
| "What is the monthly trend in invoice processing volume?" | `unsupported_operation` — *"grouping invoice volume by month over time… the allowed vocabulary has…"* | A |
| "Which invoices have been approved but are not yet paid?" | `unsupported_filter` — **"Invoice cannot be filtered by 'approval_status' — it is a AbsenceEntry filter"** | B (and see §5.4) |
| "Which suppliers have invoices pending for an unusually long time?" | `unsupported_filter` — *"Supplier cannot be filtered by 'pending' — it is a Invoice filter"* | B |
| "Display invoice number, supplier name, … for outstanding invoices." | `unsupported_filter` — *"Supplier cannot be filtered by 'unpaid' — it is a filter of Invoice"* | B |
| "Identify invoices where the invoiced quantity exceeds the quantity received…" | `unsupported_filter` — *"Invoice cannot be filtered by 'received_less_than_ordered' — it is a PurchaseOrder filter"* | B |
| "Compare AP payments with … bank statement transactions…" | `unsupported_operation` — *"BankTransaction is not a valid include on Payment."* | D — **my reading: no FK exists** (see §8.2) |
| "Show AP invoices associated with suppliers whose payment sites are inactive." | `unsupported_filter` — *"Site is not a valid target entity…"* | B (needs the supplier→sites child path) |
| "Summarize outstanding AP payments by payment bank account and currency." | `unsupported_operation` — *"a grouping/aggregation over payments that is not one of the supported…"* | A |

### 5.4 Two refusal texts that are themselves defects

These matter because they mislead the reader about the system:

1. **"Invoice cannot be filtered by 'approval_status' — it is a AbsenceEntry filter"** (set 99 #8, #9, #17). **Corrected 2026-12-31:** the ownership is *not* wrong — `approval_status` really is declared only on `AbsenceEntry` (measured in the KG), and `Invoice` declares **no approval filter at all** apart from `pending`. `Invoice` *does* have `ApprovalStatus` as a **field** (so it can be shown) and its 4 pod values are `Not required`, `Required`, `Manually approved`, `Rejected`. The defect is that the refusal text blames another entity instead of saying "Invoice has no approval-status filter"; the capability is missing, not mis-owned. Closable by declaring **one** filter over a measured value set.
2. **"The question names suppliers, but the query was rooted on supplier invoices"** (set 99 #20). The prompt asks for invoice columns *for invoices in the current accounting year*; nothing in it asks for suppliers to be the root. This is a **root-choice** failure, not a missing capability.

Also: set 100 #2 was refused `missing_identifier` (*"PurchaseOrder root has no identifier and no explicit list request"*) for *"Which purchase orders have been invoiced but have not yet been fully billed?"* — the guard demanded an identifier from a question that was asking for a filtered list. A guard, not a gap.

**And one capability the refusal claimed was missing, but exists:** 98 #11 (*"customer balances across four aging buckets"*) was refused `unsupported_operation` with *"no aging bucket exists"*. But **AR/AP aging tools were added on 2026-12-22** (commit `626d1c9`, gaps **G55–G57**: `aggregate_ap_invoice_aging.py` 258 lines, `aggregate_ar_invoice_aging.py`, `aggregate_invoice_spend_by_month.py`). The refusal is a **trigger-word defect** — the AR aging op needs "receivable" or "AR" in the prompt (`parser.py:2377`). So 98 #11 is not a missing operator; it is one prompt-word away from an existing tool. Same for 98 #14 (aging exists; **converting to one currency** does not).

### 5.5 The one error

```
ERROR: synthesize: Could not parse response content as the length limit was reached -
CompletionUsage(completion_tokens=8246, prompt_tokens=152553, total_tokens=160799, ...)
```
`evidence/w28_set100_verbose.log:593`

The answer was composed by a language model, and the answer was longer than the model's output cap, so **the whole prompt was lost**. This is an architectural, not a vocabulary, failure — see §9.4.

**The argument this makes for one design choice.** A long list of suppliers × sites × terms needs a long answer, and an LLM-composed answer runs into the output cap and loses the whole prompt. In the companion PoC (new-spire) synthesis is **local** — an `answer_template` renders from computed facts — so it can produce a 10,000-row answer without spending a single output token and **cannot fail this way**. On these three sets spire's error rate would be **0** with local synthesis, and nothing about the answers would be less honest. That is also why spire's synthesizer is the largest stage after the tools (**19,194 lines, 3,809 of them prompt text**, §4.1): every answer shape has its own prompt. Local deterministic synthesis is cheaper and unbounded-output-robust — it should be kept in any version of the framework.

### 5.6 Context cost per prompt

| Measure | Value |
|---|---:|
| parse calls (one per prompt) | 72 |
| mean input tokens per parse call | **85,849** |
| total input tokens for 72 prompts | **6,181,103** |
| cache hit rate (sample, set 98 block 1) | 99.6% |

The parse step sends ~86k tokens per prompt because the module rule books are prose (§4.1: 1.1 MB of `.sysprompt`). Cost is mitigated by caching; **correctness is not** — a prose rule book is the mechanism that produced the 19 repairs (G7).

### 5.7 What each refusal reason really is (the diagnostic)

This is the key table of the whole document. **Read the refusal reasons — not one of the 31 is "the pod does not have this column."** Every one is of the form *"this operation, or this cross-entity statement, is not declared"*.

| Reason on the report | What it really is | Family |
|---|---|---|
| "no aggregation op" (×8) | the aggregation **operator** is not declared for that shape | A |
| "filter belongs to another entity" (×9) | a **path** from Supplier/PO to Invoice is not declared (one FK hop, computable) | B |
| "needs grouped total", "needs grouping by period" | `group by` + `sum` is not a general operator — it is a **whitelist of aggregation tools** | A |
| "average time from creation to approval" | a **derived metric** (a duration between two dates), not a column | A |
| "GLBalance is single-combination" | a **data path**, not schema | §8.2 |
| "BankTransaction not a valid include on Payment" | **no FK exists** — an honest refusal | D / §8.2 |
| "vocabulary has no join" | the **join graph** does not cover that pair | D |
| "Invoice cannot be filtered by 'approval_status' — it is a AbsenceEntry filter" | the capability exists; its **ownership is mis-declared** (§5.4) | B, by data |

**So the schema was never the bottleneck.** The system was given everything, and still refuses — because what a question needs is not just a column, it needs **an operator and a metric definition**. A schema says `InvoiceAmount` exists. It cannot say that *outstanding* = `sum(InvoiceAmount − AmountPaid)` where `PaidStatus in (Unpaid, Partially paid)`, or that an *aging bucket* is a bucketed metric with declared boundaries on a declared date field.

And the three biggest families are **not module-specific at all** — the same operators in every module:

- **aggregation** — 14 refusals across Advanced Collections, Payables and General Ledger
- **cross-entity filter** — 10 refusals; one FK hop answers most of them mechanically
- **comparison** — 3 refusals; a declared pair of metrics plus a join key

### 5.8 Reading the number honestly — and which refusals should STAY refused

**This is the real test.** Earlier in the engagement the companion PoC (new-spire) reported "8 of 9 prompts work". That number is **not comparable to this report**: those 9 were hand-built, one skill each — the answers were already known when the code was written. **These 72 were written without looking at the implementation, and the honest answer rate is 56% (40/72).**

That is why these 72 (plus any next unseen set) are the proposed **benchmark harness**: the number to beat is **40/72**, and the target is *"all but the 2 honest refusals and the 1 guard case"* (see below).

**Two refusals should stay refused.** Treating "100% answered" as the goal would push the system into inventing a link that does not exist:

| Prompt | Why refusing is correct |
|---|---|
| set 98 #12 — dunning letters report | a BI Publisher report **layout**, not a record query |
| set 100 #11 — payments vs bank statement transactions | **no FK** joins `payablesPayments` to `cashExternalTransactions` (G24) — any "match" is a heuristic and must be labelled as one |

**A third is a guard, not a gap.** Set 100 #2 (*"which purchase orders have been invoiced but not fully billed?"*) was refused `missing_identifier` — **a guard demanded an identifier from a question that asked for a filtered list.** The question is answerable; the fix is a guard-policy change.

**On ambiguity — a clarifying question is the right answer, and the system has no such outcome.** Where a prompt genuinely does not say which record is meant, the ideal is to ask back rather than refuse. Today `src/spire/nl_parser/result.py` carries refusals, not questions; a `clarify` outcome alongside `refuse` is a small addition worth making with the data work.

**Caveats to keep in the record:**

1. **There are always more families.** 98–100 is a small sample; the 10 seam families of `HUNTING_PLAN.md` §12 still stand, and a new module will bring new seams.
2. **Metrics are where correctness lives, and mistakes there are expensive.** "Aging bucket" must say *which date* and *which boundaries*; "early payment %" must define *early*. Those definitions must be **declared and cited**, or the model will invent one and be confidently wrong.
3. **"100% answered" is the wrong target** — see the three refusals above.

---

## 6. Evidence 2 — the 410-prompt fix round (Window 27, 2026-12-30)

**Source:** `docs/fusion_applications/gaps/CLOSE-OUT_REPORT_2026-12-30.md`, log `evidence/w27_all_44_92.log`.

| Measure | Value |
|---|---:|
| Prompts | 410 |
| Answer / refusal / timeout / error | **348 / 61 / 1 / 0** |
| Matched its own `# Predict:` line | 402 of 410 |
| Gaps closed (groups A–G) | 49 |
| Guard tests added | 361 |
| Refusals that are **defect-shaped** (the entity already declares a filter for the same condition) | **24 of 61** |

**24 defect-shaped refusals — six shapes:**

| Shape | Blocks | What the entity declares instead |
|---|---:|---|
| `PurchaseOrder` filtered by `by_supplier_name` | **12** | `PurchaseOrder` declares `supplier` — no step maps the two |
| `Supplier` asked for the status of a named supplier | 5 | a column request read as a filter |
| "carriers for shipment 21" | 3 | `Delivery` declares `Carrier`, `Shipment` |
| `StandardReceipt` period | 1 | declares `created_since` / `created_before` |
| router sent it to the wrong entity | 1 | `Invoice` declares `by_supplier_number` |
| `Job` with a status | 1 | `Job` declares `active_only` |

Read that first row again: **12 of the 24 are one alias (`by_supplier_name` → `supplier`) that nothing maps.** That is not a missing capability. It is a **name-resolution table that was never written.**

### 6.3 Stability — the decision is not repeatable (G50–G54)

`scripts/stability_check.py` parses one prompt three times in cold subprocesses (LLM caches disabled):

| Pass | Stable | DIFF |
|---|---:|---:|
| 1 (13 BIP prompts) | 9/13 | blocks 6, 10, 12, 13 |
| 2 (same 13) | **8/13** | blocks 1, 6, 10, 12, 13 |

| Gap | What moved |
|---|---|
| G50 | `outcome`: refusal `unsupported_operation` ↔ an intent |
| G51 | `refusal.offending_entity`: `""` ↔ `"Invoice"` |
| G52 | `intent.fields` (`PeriodActivity` on one parse only); `by_period` `Sep-26` ↔ `09-26` |
| G53 | `modules`: `['generalledger']` ↔ `['budgetarycontrol','generalledger']` |
| G54 | `outcome`: intent (`GLJournalBatch`) ↔ refusal (`unsupported_filter`, `unposted`) |

Files (all under `docs/fusion_applications/gaps/`):
`G50_ap_invoice_aging_outcome_flips.md`, `G51_bip_report_refusal_entity_flips.md`,
`G52_gl_trial_balance_fields_flip.md`, `G53_gl_actual_vs_budget_modules_flip.md`,
`G54_unposted_journals_outcome_flips.md`.

Consequence for the design: **any fix that depends on the model making the same choice twice is not a fix.** Whatever decision a table can make must be made by the table (§9.6).

---

## 7. Root cause

### 7.1 One capability is declared in seven places

| # | Representation | What is typed by hand | Path |
|---|---|---|---|
| R1 | Corpus | scraped Oracle books | `docs/fusion_applications/dossiers/financials/{tables,views,rest_resources}.json`; `pod_columns.csv` |
| R2 | Knowledge graph | entities, filters, fields, edges, patterns, vocabulary | `scripts/sql/kg_schema.sql`; `scripts/sql/modules/financials/payables*.sql` |
| R3 | Tools | 253 hand-written functions: `_PROJECTED_FIELDS`, `OVERFETCH_LIMIT`, pod quirks in docstrings, keyword maps | `src/spire/mcp_server/server.py`; `src/spire/mcp_server/tools/*.py` (114 files) |
| R4 | Parser | 143 prose `.sysprompt` files (1.1 MB) + 19 repairs + 76 regexes | `src/spire/nl_parser/context/**`; `src/spire/nl_parser/parser.py`; `repair_catalogue.py` |
| R5 | Planner | hardcoded registries | `src/spire/planner/registries.py` (`_AGGREGATION_TOOLS`, `_COMPARISON_TOOLS`, `_SCOPE_FILTER_TO_PARAM`, `_LIMIT_CAPABLE_TOOLS`…) |
| R6 | Synthesizer | 19,194 lines, 3,809 of them answer prompts | `src/spire/synthesizer/` |
| R7 | Test corpora | 410 prompts, `# Predict:` lines, SQL truth | `prompts/financials/` |

A prompt is answerable iff **all seven** carry its words. The word is dropped by whichever one is behind; the refusal then names *that* seam — which is why the fixes never converge. The tool docstring for invoices illustrates R3 exactly (`src/spire/mcp_server/tools/invoices.py`):

> *"Fusion REST's q= parameter on /invoices does not reliably AND-combine clauses on this pod… send the most selective single clause via q=, filter remaining clauses in Python."*

That is real, hard-won **pod knowledge**, and it lives in a docstring, in one file, in a form only a human can read.

### 7.2 The ten seam families (already recorded)

`docs/fusion_applications/gaps/HUNTING_PLAN.md` §12 lists PF-1 … PF-10: collision, off-keyword dimension, cross-entity, capped total, include/edge, date window, KG↔tool mismatch, false disclosure, crash/timeout, process/stability. Gaps G1–G68 distribute across them. The document's own sentence is the honest summary: *"A family that was never probed is not clean — it is unknown."*

### 7.3 The layer that is missing

| Layer | Exists? | Where |
|---|---|---|
| **Schema** — what exists | ✅ complete | corpus + KG |
| **Vocabulary** — words → identifiers | ⚠️ partial: `field_synonym` / `entity_synonym` exist in `kg_vocabulary` (`scripts/sql/kg_schema.sql`), but a 12-block alias like `by_supplier_name → supplier` was never mapped (§6.2) | R2, R4 |
| **Paths** — how two entities connect | ⚠️ partial: edges + 3 hand-written compose recipes (`payables_compose.sql`), not a general graph | R2 |
| **Operators** — sum, avg, count, group by, bucket, ratio, trend, compare | ❌ **a whitelist of aggregation tools, not an operator set** | R5 (`_AGGREGATION_TOOLS`) |
| **Metrics** — "outstanding", "overdue", "aging", "spend" | ❌ **none declared**; each query shape is its own tool | R3, R5 |

**Family A (14 refusals) is the missing operator + metric layer. Family B (10) is the missing path resolution. Together 77% of the failures.**

---

## 8. What is solvable and what is not

### 8.1 Solvable — family by family, with the closing declaration

| Family | Refusals | Closed by | Generated or curated | Est. closable | Confidence |
|---|---:|---|---|---:|---|
| **A. Operation not declared** | 14 | an **operator set** (`sum`, `avg`, `count`, `group_by`, `rank`, `ratio`, `period_over_period`, `derived_duration`, `bucket`) + a **metric catalogue** | operators curated **once, cross-module**; metrics curated per concept | **12–14** | high for sum/avg/count/group-by (9); medium for bucket / ratio / trend (5 — need declared business definitions) |
| **B. Filter owned by another entity** | 10 | a **generated path graph** (FKs + child paths + probe constraints) + rule "a filter declared on a reachable sibling is planned as a traversal"; and a **name-resolution table** for aliases (`by_supplier_name → supplier`) | **generated**; aliases curated (small); curated entirely for **negation/absence** ("suppliers *with no* invoices") | **9–10** | high — 12 blocks in §6.2 prove one alias alone fixes 12 |
| **D. Comparison / join** | 3 | a declared **comparison operator** (metric A vs metric B on join key) + the join graph | curated pair + generated key | **1–2** | medium — `invoice vs GL` needs the `invoiceLines` basis; `balances vs payment terms` needs a declared pairing; **payments vs bank: no join key found** (§8.2) |
| **C. Root / vocabulary** | 3 | record-type vocabulary (incl. cross-module types like `Delivery`) + root-choice repair | generated + curated aliases | **2–3** | medium — one of the three (`missing_identifier` guard) is a guard-policy change, not data |
| **E. Out of scope** | 1 | — | — | **0** | BI Publisher report layout; refusing is correct |
| **Error (synthesis length)** | 1 | **local deterministic synthesis** (no model output for the answer body) | code | **1** | high — the answer is already assembled from data |
| **F. Silent drop** — a condition stated and not applied | 4 **wrong answers** | the engine's **every-stated-condition-must-be-applied** check (§9.7) | code, once | **4** | measured: an outside prototype caught 11 such prompts (§8.5) |
| **Total** | **32** | | | **26–30 + 4** | |

**What the table actually adds up to — corrected 2026-12-31.** The arithmetic is
**22 correct + 26–30 closable + 4 wrong answers fixed = 52–56**. The 14
incomplete and no-data answers are **not** in this table, so they cannot be
claimed. My earlier "60–66" did not add up and is withdrawn. The honest
statement of the target:

| Figure | Value | Meaning |
|---|---:|---|
| **measured so far** | **43** | the independent prototype, on a full local copy |
| **arithmetic of this table** | **52–56** | 22 + 26–30 + 4 |
| **target** | **60** | a **target**, to be proven — not an estimate |

A more optimistic reading of the same table reaches **28–30 of 31** closable (it
assumes the include/edge case and the guard case close too); this document uses
the conservative band **26–30**. §13 says what would falsify the plan.

### 8.2 Not solvable — the boundary after two corrections and one new link

**Corrected 2026-12-31.** Two rows that revision 2 called "not solvable" are **not**: both columns are on the row and both are measurable.

| Limit | Proof | What the system must do instead |
|---|---|---|
| **No join key found**: AP payments ↔ bank statement transactions | no FK and no shared key between `payablesPayments` and `cashExternalTransactions` (measured twice: my probe and the independent report). *Note: the citation to G24 in revision 2 was wrong — G24 is payment-invoice → invoice and is fixed* | refuse, or offer a **declared heuristic** (amount ± N days) and label it a heuristic; the bank-transaction `ReconReference` is worth one test |
| **Per-invoice GL journal detail** is not in the Financials REST API | invoice-vs-GL comparison has only `invoiceLines.LineAmount` as the basis | state the basis in the answer |
| **A total over a capped scan** is a sample, not the population | G17, G28, G33, G49 | label it ("counted over the first 2,000 of 8,047") or scan fully and accept the time |
| **Some columns are returned but not filterable** | `receivablesInvoices.DueDate` → **HTTP 400 "not queriable"** (measured in the probe); likewise `InvoiceCurrencyCode`, PO-schedule `ReceivedQuantity` | fetch and filter client-side, and disclose the scan |
| **Business definitions** cannot be inferred — "aging", "overdue", "early payment" | no declaration exists; two reasonable definitions give two answers | **declare** them (an SME signs), or refuse |
| **Stability of a model-chosen decision** | 5 of 13 flipped at temperature 0 (spire); 9 of 72 returned different row counts across 3 runs (the prototype) | decisions must come from tables; the model resolves, it does not decide |
| **Report layouts** (BI Publisher, dunning letters) | by design a layout, not a record query | refuse and name it out of scope |

**Moved from "not solvable" to solvable — verified on dev37, 2026-12-31:**

| Revision 2 said | What is actually true | Evidence |
|---|---|---|
| *"AP liability balances by GL account are behind an opaque href"* | **`LiabilityDistribution` is on the invoice row** (e.g. `101.10.22100.000.000.000` on every sampled invoice, 200 OK). Grouping outstanding by it answers 100 #9 without any child path | `GET /invoices?fields=InvoiceNumber,LiabilityDistribution` (my own measurement, correcting my own probe's `blocked` verdict) |
| *"Bank reconciliation needs a bank link"* | **`ReconciledFlag` filters at Oracle**: `ReconciledFlag=false` → **1,849**, `true` → **6,638**. This answers 100 #12 and #13. **Corrected 2026-12-31:** 1,849 is *not* the SQL truth — it includes **70 voided** payments; `ReconciledFlag=false;PaymentStatus<>'Voided'` → **1,779** = the SQL figure. **And the two conditions are the same set on this pod** — `ReconciledFlag=false` and `PaymentStatus<>'Cleared'` select the same payments row-for-row (verified), so either alone gives 1,849. Spire already fetches the field (at `src/spire/mcp_server/tools/fin_reference.py:464` — **not** `nl_parser/`, correction F) but does not declare it | measured: `GET /payablesPayments?q=ReconciledFlag=false&totalResults=true` |

**This is the answer to "why do you think some are not possible".** A schema describes *what is*; it can never describe *what is not there*. Genericity does not create a foreign key, does not publish an API, and cannot choose a business definition. What revision 2 got wrong is the *size* of that boundary: it named seven limits, **two of which were not limits at all**. The corrected boundary is narrower, and every row in it is now backed by a measurement.

### 8.3 My judgement

1. The refusal rate is **structural**, not residual. It has stayed near half of unseen prompts through a 49-gap round; the missing layer is plainly visible in the failure taxonomy (A+B = 77%).
2. The cheapest high-confidence win is **B** — a generated path graph plus an alias table. The evidence is unusually good: 12 of 24 defect-shaped refusals in the 410-set and 10 of 31 here are the same mechanism.
3. The highest-value win is **A** — an operator + metric catalogue, because those questions ("total outstanding", "monthly trend", "average invoice value") are what a finance user actually asks.
4. The two designs already in this repo are **complementary**: spire has the architecture (deterministic planner, guard discipline); new-spire has the plumbing (4 generic tools, generated catalogue, declared fan-out). The plan below keeps spire's architecture and adopts the plumbing (§9).

### 8.4 The probe — the claim tested on the 24 family-A/B refusals

**Done 2026-12-31** — `docs/design/PROBE_HOLISTIC_QUERIES.md`, script
`scripts/probe_holistic_queries.py`, machine-readable result
`docs/design/probe_holistic_results.json`.

Each of the 24 family-A/B refusals was written as an ordinary predicate /
aggregation over the **generated** schema (no new code) and the predicate was
run against the live dev37 pod.

| Verdict | Probes | Meaning |
|---|---:|---|
| **expressible** | **14** | an operator over attributes the generated schema already holds |
| **curated** | 5 | needs one declared metric (definition + date field, signed once) |
| **path** | 4 | needs a join path generated from FKs / child collections |
| **blocked** | 1 | a data path the REST API does not expose (`invoiceDistributions`, opaque href) — **corrected: expressible, §8.4a/§4.5 of the probe** |

**24 of 24 *expressible* after the §4.5 correction; 13 predicates compiled
(HTTP 200) with 6–42,693 rows — but SQL differs on 10 of those 13 (§8.4a).**
`expressible` means the query can be written; it does not mean the answer is
right. The four findings that change the plan:

1. **`;` is a working AND** across different fields (verified 5×); `and`/`AND`
   returns 0 rows; `,` is ignored; a date in a compound must use `;`.
   **On the SAME field it silently returns the second condition alone** — which
   breaks *every* two-sided range ("due in the next 7 days", "this month").

   | Filter sent | Oracle returned | Right answer |
   |---|---:|---:|
   | `DueDate>='2026-12-31';DueDate<'2027-01-07'` | 49,157 | 2 |
   | `InvoiceDate>='2026-09-01';InvoiceDate<'2026-10-01'` | 49,078 | 38 |
   | `PaymentDate>='2026-02-01';PaymentDate<='2026-02-28'` | 8,369 | 6 |
   | `ApprovalStatus<>'Not required';ApprovalStatus<>'Required'` | 44,230 | 1,537 |

   Verified 2026-12-31: the returned count equals the **second** condition's
   standalone count (49,157 = `DueDate<'2027-01-07'` alone; 44,230 =
   `ApprovalStatus<>'Required'` alone). `BETWEEN` gives HTTP 400 and `IN (...)`
   returned 0 instead of 46. **The rule that follows:** Oracle filters only
   *narrow the read*; send **at most one condition per field**, using only
   operators tested to work, and the **engine re-applies every condition to the
   rows it received**. This is a declared pod behaviour fact — it is why the
   engine's re-check is not optional.
2. **The value vocabulary must be measured from the rows, not guessed.**
   My first list was wrong. **All 9 `ApprovalStatus` values, verified on
   dev37 2026-12-31 (all invoices / non-cancelled):**

   | Value | all | non-cancelled |
   |---|---:|---:|
   | `Not required` | 42,693 | **42,043** |
   | `Required` | 4,943 | 4,943 |
   | `Workflow approved` | 1,356 | 1,356 |
   | `Manually approved` | 122 | 122 |
   | `Initiated` | 40 | 40 |
   | `Resubmit for approval` | 8 | 8 |
   | `Rejected` | 6 | 6 |
   | `Stopped` | 4 | 4 |
   | `Held from approval` | 1 | 1 |

   `ValidationStatus` ≥ 4 measured (the reviewer counted **8**),
   `AccountingStatus` ≥ 3 (reviewer **4**). **So "approved" does have a value on
   this pod** — `Workflow approved` and `Manually approved`; the earlier claim
   that it did not was an artifact of testing only the literal string
   `Approved` (0 rows). Because the engine rejects a value that is not on its
   list, **a short list blocks valid questions.** Read the value set from the
   rows — and note the same values then **conflict in the meaning list**
   (§8.8): `Not required` is used for both *approved* and *not yet entered*.
3. **The generated schema must come from the pod's row shape, not only the
   OpenAPI spec**: `invoices` is 100 attributes on the pod vs 93 in the
   catalogue — `DueDate`, `InvoiceStatus`, `InvoiceStatusCode`, `Exception`,
   `ExceptionCode`, `DocumentName`, `StreamDefinitionCode` are missing, and
   `DueDate` is what an aging bucket needs. Six probes also touch a column the
   catalogue flags not queryable; on the pod `receivablesInvoices.DueDate`
   is *returned* but `q=` returns **HTTP 400 "not queriable"** — those must be
   fetched and filtered client-side (with the scan disclosed).
4. **`;` works, but a probe that runs is not a probe that is right.** The probe
   counted rows; the SQL truth differs on at least **10 of its 13 live queries**
   (§8.4a). "24 of 24 reachable" means they can be **written**, not that they
   are **answered correctly**.

### 8.4a The probe counted rows — the SQL truth differs on 10 of 13

The probe proved that a predicate compiles and returns rows. It did not prove
the rows were the right ones. Checked against the supplied SQL
(`docs/design/anthropic-report/09_REVIEW_OF_REVISION_3.md`, verified 2026-12-31):

| Prompts | Probe | SQL | Why they differ — and what it shows |
|---|---:|---:|---|
| 99 #1, #12, #15, #18, #22 | 10,339 | 9,618 | **includes cancelled invoices** — `PaidStatus<>'Paid'` alone = 10,339; adding `;CanceledFlag=false` = 9,689 (schedules = 9,618) |
| 99 #8 | 5,396 | 4,629 | counts `Initiated` etc. as "approved" — this is the meaning question |
| 99 #9 | 6 | 25 | current status, not the rejection **history** |
| 99 #14 | 4,925 | 40 | `Required` instead of `Initiated` — the meaning question |
| 99 #17 | 42,693 | 42,051 | includes cancelled, drops resubmitted |
| 100 #14 | 1,849 | 1,779 | includes **voided** payments (`PaymentStatus<>'Cleared'` = 1,849; less `Voided` 70 = 1,779) |
| 100 #8 | 294 | 294 | **matches** |

**This is the strongest argument for doing Phase 0a first.** The gap is not a
query-language gap — every one of these queries *runs*. The gap is the
**definition**: what counts as cancelled, voided, approved, submitted. No
engine can supply those. So the plan's claim is narrowed to what it can prove:

> **24 of 24 are *expressible*.** Correctness is a separate, measured question
> and lives in the meaning list (L5) — which is exactly why 0a is step one.

### 8.5 Cross-review — an independent report, and what I accepted from it

**Source:** `docs/design/anthropic-report/` in spire — an independent
investigation that **built a working prototype** (`prototype/engine.py` 353
lines, `ask.py` 86, `model.yaml` 129, `definitions.yaml` 22) and scored the
same 72 prompts against SQL. Start at
`docs/design/anthropic-report/08_DETAILED_REPORT_FOR_REVIEW.md` (§1–2, 8, 10).

**Its headline result** — the strongest evidence that exists for this plan:

| The 72 prompts | spire today | Prototype |
|---|---:|---:|
| correct | **22** | **43** |
| close (right question, slightly different figure / extra rows) | — | 12 |
| correctly says the data is not available | 0 | 2 |
| not right | 50 | 15 |
| tokens to understand one question | ~85,849 | **~5,900** |

And on **58 prompts it had never seen** (all of which fail in spire): **45
right, 3 close, 10 not right**. The engine has *no rule for any prompt* —
adding a record is 5–15 lines in `model.yaml`, no code.

#### Where revision 2 of this plan was wrong — accepted and corrected

| # | This plan said | The report showed | What I verified myself | Correction |
|---:|---|---|---|---|
| 1 | baseline **40 answered (56%)** | **22 correct (31%)** — answered ≠ correct: 11 incomplete, 4 wrong, 3 no data | read `03_SCORECARD_72.md`, per-prompt verdicts specific | **§5.1a added; §0 and §8.1 re-based** |
| 2 | "72 **unseen** prompts" | set 98's header says 20 of 21 repeat existing corpus questions; **6 correct of the 52 genuinely new (12%)** | `prompts/financials/98_…txt` line 7: *"20 of the 21 ask the same question as a prompt already in … different words"* | **§5.1a** |
| 3 | refusal families only | the worse failure is the **silent drop**: 99 #16/#21 "partially paid" widened to 9,689 (true: 10); #24 PO-matched dropped; #32 foreign-currency dropped | scorecard records 4 **wrong**; `clause_coverage.py` flagged **0 of 4** | **new family F, §5.1b + §8.1** |
| 4 | "the schema is complete" | half true — **spire declares 24 of Invoice's 100 fields**; two answers said a column "isn't available" for `Description` and `ConversionRate`, both in the saved row | I had measured 23 of 100 reachable — same facts, sharper framing ("declared vs documented") | **§7.3 re-worded** |
| 5 | §8.2: liability by GL account "behind an opaque href"; reconciliation "needs a bank link" | **both reachable**: `LiabilityDistribution` is on the invoice row; `ReconciledFlag` filters at Oracle | measured: `LiabilityDistribution` = `101.10.22100.000.000.000` on every sampled invoice; `ReconciledFlag=false` → **1,849** (1,779 excluding 70 voided = SQL) | **§8.2 rewritten; probe's 100.9 "blocked" → "expressible"** |
| 6 | "`approval_status` is mis-owned (AbsenceEntry)" | **not** — Invoice declares **no** approval filter; `ApprovalStatus` is a field with 4 pod values | KG: `approval_status` owner `['AbsenceEntry']`; Invoice has 0 approval filters, 1 field | **§5.4 corrected** |
| 7 | "aging bucket operator does not exist" | **aging tools exist** (commit `626d1c9`, G55–G57); 98 #11 is refused because the AR trigger needs "receivable"/"AR" | `git show 626d1c9` — `aggregate_ap_invoice_aging.py`, `aggregate_ar_invoice_aging.py` | **§5.4 corrected** |
| 8 | "generate an entity spec" as new work | **B1–B3 already exist** (49 entity specs generate the plumbing) — **none covers Payables/Payments/Procurement/Supplier** | `ls specs/entities/*.yaml` = 49, none for Invoice/Payment/PurchaseOrder/Supplier | **§10, §12** |
| 9 | cited **G24** for payments ↔ bank | G24 is payment-invoice → invoice and is **fixed** | read `G24_no_paymentinvoice_to_invoice_link.md` | **citation fixed in §8.2** |
| 10 | "estimated 66–70 of 72" | does not add up (assumed all 40 answers were right) | arithmetic re-done on the 22 baseline | **§8.1: 52–56 arithmetic, 60 target** |

#### Where the two documents already agreed

Same root cause (a closed list of named shapes); the planner must stay
deterministic; operations and business terms declared once with sign-off;
refusals name what is missing; build behind a flag and protect the 410-prompt
set; **five layers** — their `model.yaml` + measured values + links +
`engine.py` + `definitions.yaml` **are** L1/L2/L3/L4/L5.

#### Where I push back — three points, and why

| # | Their position | My position | Why |
|---:|---|---|---|
| 1 | **Data**: a local snapshot of the data was read (invoices: 99 pages, **6.4 minutes**) | **Filter at Oracle first; the snapshot only as a governed cache** for what REST cannot do (cross-record joins such as invoice lines ↔ schedules) | my probe: `;` is a working AND across fields (verified 5×), `and`/`AND` returns 0, **9,012 attributes are queryable** — so most predicates stay server-side. REST also **applies data security per user**; a shared copy must re-implement it (they list it as unsolved) and has a freshness lag nobody owns |
| 2 | Option B: *"used only where spire refuses today"* | **"where spire refuses **or** spire is wrong"** — run both, compare, and give the engine the decision on disagreement | the scorecard's 4 **wrong** answers are the worst failures and they *look normal*; Option B as written leaves them all in place |
| 3 | 9 of 72 prompts returned different row counts across 3 runs; the engine check is the safety net | the **decision** must also be tabled (resolved question → accepted query, reviewed) | the engine checks the query it is given; it cannot make the model write the same query twice. G50–G54 on spire: 5 of 13 flips at temperature 0 |

And one thing both documents leave **unmeasured**: **local deterministic
synthesis**. Their prototype stops at rows ("spire's answer-writing step was
not tested"); spire's is 19,194 lines, 3,809 of prompt text, and produced the
8,246-token error (100 #15). The merged plan must include it and measure it.

### 8.6 The merged position — adopted 2026-12-31

**There is no real choice between the two: they are the same five layers, one
executed, one specified.** The merged plan takes the prototype's structure and
the plan's deployment constraints.

| Layer | This plan (rev 2) | Independently built prototype | Merged |
|---|---|---|---|
| L1 schema | generate from corpus + pod row shape | `model.yaml` — 16 records, 129 lines | generate; **plus** the fields the pod has and OpenAPI lacks (`DueDate`, `InvoiceStatus`, `ConversionRate`…) |
| L2 values | measured status vocabularies | "a coded field accepts only values it really contains" | **both**: measured values + the check |
| L3 paths | generate from 283 FKs + children | declared links, **each tested for duplicates** | generate, **verify on the pod**: payment→invoice 40,097/40,097; hold→invoice 14,624/14,624; invoice→supplier 37,907/37,907; PO→supplier 15,997/15,997; approval→invoice 4,520/4,555 |
| L4 operators | ~15 operators | `engine.py` — checks + compiles to SQL | **keep the engine shape** (the only working one) |
| L5 metrics | "curated, signed" | **`definitions.yaml` — 22 lines, already written** | **adopt**: on the 18 SQL-backed prompts, exact match **4 → 10**, with-extra-rows **5 → 14** |

**Adopted from the prototype — as-is:**

| Adopted | Why |
|---|---|
| **`definitions.yaml`** — 22 business meanings (outstanding, awaiting approval, approved, partially paid, rejected during approval, approval date, due in the next N days, overdue, unusually long, foreign-currency, percentage paid early, check-N, supplier rows…) | it **is** L5, written and measured; raises exact match 4 → 10 of 18 |
| **The six engine checks** (§9.7) — stated condition must be applied, coded value must occur, type match, no currency mixing, no per-row figure as a group total, link tested for duplicates | they are the answer to the **silent-drop** family; **11 prompts were wrong before the check existed** |
| **The verdict taxonomy** — correct / close / right refusal / incomplete / wrong / no data / refused | replaces a binary "answered" |
| **Truth by SQL**, including its two corrections to the *source* SQL (status `COMPLETED` never occurs; `WFAPPROVED` 1,356 invoices omitted) and one to spire's register (supplier 1252: 85 vs 1,346) | a confidence level no earlier measurement had |
| **The link-integrity table** (above) | evidence for the generated path graph |
| **The measured data fact** that PO links are mostly on **invoice lines** (12,382 orders) not the header (567) | it changes what "PO vs invoice" means for 3 of the 15 remaining failures |
| **The phrasebook-vs-language table**, incl. "saying nothing vs reading the wrong sentence" | it names the two moves the model actually has (§7 of `ANALOGY_AND_ROOT_CAUSE.md`) |

**The holistic invariant — must not be lost in the merge** (the sponsor's
standing requirement):

> **The engine carries no rule for any prompt. Capability grows by
> declarations, never by code.** Adding a record is 5–15 lines in the record
> list; adding a field is a declaration; adding a meaning is one line in
> `definitions.yaml` with a signature. **The only hand-written text allowed to
> grow is the meaning list — and it is the one thing an SME signs.**
>
> If a prompt needs something not declared, the refusal names the declaration
> to add (a one-row work item). What would break the goal — and must be
> rejected in review — is any table of `prompt → query` examples compiled into
> the engine, or a per-prompt regex. Neither document proposes that.

**Sequenced plan after the merge** (replaces the order in §12) — **superseded by the reviewer's approved sequence in §8.7**: this revision-3 order assumed the engine wins disagreements (not viable) and retired the rule book before widening (unsafe).

| Step | Action | Why first |
|---|---|---|
| 0 | **Agree the 22 meanings**, one owner, signed | cheap; raises exact match 4 → 10/18; needed under every option |
| 1 | **Re-score the 72 with the verdict taxonomy** (baseline **22 correct**) and the 410-prompt set as the gate | an honest baseline before any build |
| 2 | ~~Engine inside spire in shadow mode — disagreement routed to the engine where it is right~~ → **§8.7: shadow mode is LOG-ONLY; a person or SQL settles each disagreement** | nothing at run time knows which side is right |
| 3 | ~~Retire the 1.1 MB prose rule book~~ → **§8.7: retire each record's old rules only after that record is turned on** | the engine covers 16 records, spire 203 |
| 4 | **Widen record by record**; settle freshness + access rights before replacing any existing path | per record, not a rewrite; the 410 set is the gate |

### 8.7 Review of revision 3 — six corrections accepted, and the approved sequence

**Source:** `docs/design/anthropic-report/09_REVIEW_OF_REVISION_3.md` (read-only
checks on dev37). The reviewer **agrees with the direction and with starting on
0a**, and asks six corrections before approval. **All six are accepted** — each
was re-verified on the pod, and two of them proved my own claims wrong.

#### Corrections A–F — accepted, verified

| # | Correction | My check on dev37 | Where fixed |
|---:|---|---|---|
| **A** | the **60–66 estimate does not add up** — the table gives 22 + 26–30 + 4 = **52–56**; the 14 incomplete/no-data answers are not covered; measured so far **43** | arithmetic re-done | **§8.1**: 52–56 arithmetic, **60 = target**, 43 = measured |
| **B** | **"0 wrong answers" is not reachable** with the six checks — they catch a condition *stated and not applied*, not one the model *never states*; measure wrong answers **given without a warning** | correct — the engine checks the query it is given | **§13, §12 DoD** |
| **C** | **the probe shows queries RUN, not that they are RIGHT** — 10 of 13 live queries differ from SQL | verified: `PaidStatus<>'Paid'` 10,339 → **+`CanceledFlag=false` = 9,689** (SQL 9,618); payments `PaymentStatus<>'Cleared'` 1,849 → **less `Voided` 70 = 1,779** (SQL 1,779) | **§8.4a** (new) |
| **D** | **the value lists are incomplete** — `ApprovalStatus` has 9 values, not 4; `ValidationStatus` 8; `AccountingStatus` 4; **"Workflow approved" (1,356) exists, so "approved" does have a value** | verified: `Workflow approved` **1,356**, `Initiated` **40**, `Not validated` **357**, `Partially accounted` **9** | **§8.4 item 2** |
| **E** | **the step order is unsafe** — retiring the 1.1 MB rule book before widening leaves 187 records uncovered | correct — engine covers 16, spire 203 | **§8.6 table, §12** |
| **F** | small: **`fin_reference.py` is in `src/spire/mcp_server/tools/`**, not `nl_parser/`; the 11 dropped conditions predate the check | verified: `src/spire/mcp_server/tools/fin_reference.py:464` | **§8.2, §9.7** |

#### My three push-backs — what the reviewer said back

| Push-back | The reviewer's response | Outcome |
|---|---|---|
| **1. Filter at Oracle first** | **Accepted, with a rule added**: `;` works across *different* fields (14 of 14 combinations matched exact counts) but **fails on the same field** — and it breaks **every two-sided date range**. Plus: spire has **one configured login** today (`personas.yaml` holds only `default_dev`), so Oracle filtering is not per-user security yet either | **accepted with the rule** — at most one condition per field; the engine re-applies **every** condition to the rows received (§8.4 item 1). And the access-rights claim is narrowed: TRUE for production, not yet true for spire's single login |
| **2. Use the engine where spire is wrong too** | **Criticism accepted, remedy not viable**: at run time nothing knows which side is right; if the engine always wins the score is 43, not 60 — and it gave 7–9 confident wrong answers per run with no warning. Instead: **shadow mode, log only**; a person or SQL settles each disagreement; turn on per record once it passes | **accepted** — shadow mode is log-only. My "route to the engine where it is right" assumed a judge that does not exist |
| **3. Save accepted decisions** | **Accepted, with a boundary**: only as a **cache** — outside the engine, filled only by queries the engine accepted, re-checked when the record list or meanings change, **never written by hand**, and **cached prompts do not count when measuring correctness** | **accepted** — the boundary prevents it becoming the `prompt → query` table this plan forbids |

#### The sequence the reviewer will approve (**adopted — replaces §12's order**)

| Step | Work | Pass when |
|---|---|---|
| **0a** | Agree the 22 meanings, one owner, signed | each line signed — and the **three contradictions in §8.8 settled by the sponsor** |
| **0b** | Repeatable scoring of the 72 and the 410 **(SQL for all 19 hand-checked prompts first — §8.9)** | **someone else gets the same result**; both baselines restated under the "matches SQL" tightening |
| **1** | Engine for **Payables behind a flag**, **filtering at Oracle**, applying **every condition again** to the rows returned | **≥ 43 of 72**; **no stored copy**; rows may be read but **not kept** (§8.11); reading time measured |
| **2** | **Shadow mode, log only** | every disagreement settled by SQL or a person |
| **3** | **Turn on per record; retire that record's old rules** | no correct answer lost **and no more unwarned wrong answers than spire gives on that record** (§8.10) |
| **4** | Next record; **access rights settled before real users** | same tests |

**Step 1 is the real test** — the 43 was measured on a full local copy, and
nobody has yet shown it with filtering at Oracle. That is the gate to aim at.

### 8.8 The 0a meaning conflicts — the sponsor decides, not the engine

**The reviewer found that the 22 meanings contradict each other**, because they
were derived from the supplied SQL. Verified on dev37, 2026-12-31:

| Conflict | What is true on the pod | What the meaning list says |
|---|---|---|
| **"Not required" is both "approved" and "not yet entered approval"** | `ApprovalStatus='Not required'` — 42,693 all, **42,043 non-cancelled** | the meaning list uses it for **both** `approved` AND `not yet entered the approval process` — the same invoices, two different answers |
| **"Required" means approval has not started, but "not yet entered" leaves it out** | `ApprovalStatus='Required'` — **4,943** | `awaiting approval` = `Initiated` only; `not yet entered` lists `Not required` and `Resubmit for approval` but **not** `Required` |
| **"Outstanding" ignores supplier credits** | unpaid invoices 9,689 = **9,618 with money owed + 28 credits + 27 zero remaining + 16 with no installment** | `outstanding` = unpaid. A credit and a zero-remaining invoice are not money owed |

**All 9 `ApprovalStatus` values on the pod (all invoices):** `Not required`
42,693 · `Required` 4,943 · `Workflow approved` 1,356 · `Manually approved` 122
· `Initiated` 40 · `Resubmit for approval` 8 · `Rejected` 6 · `Stopped` 4 ·
`Held from approval` 1. Non-cancelled: `Not required` **42,043**, the rest
unchanged. **This is the list the meaning table must be written against.**

**Who decides.** These are business definitions, not schema facts — **the
sponsor settles them and signs**. And the rule if the sponsor's decision
differs from the SQL: **change the SQL and rescore those prompts** — the SQL is a
reference, not the definition of the business. The engine must not pick.

### 8.9 The pass mark needs SQL for more prompts (0b) — both baselines restated

Section 12 says a prompt counts as correct only if it matches SQL. Measured
against that tightening (reviewer, 2026-12-31):

| Baseline | Total | Checked against SQL or a recorded count | Checked **by hand** | Passes the "matches SQL" rule? |
|---|---:|---:|---:|---|
| The prototype's 43 | 43 | **32** | **11** | **not yet** |
| spire's 22 | 22 | **19** | **3** | **not yet** |

Two of the prototype's hand-checked set have since matched a SQL count —
**99 #20 → 747**, **100 #8 → 294**. **SQL still needed for 9 prompts:**
**99 #19, #24, #25, #26, #27, #30, #33** and **100 #12, #15**. spire's 22 needs
the same treatment for its **3** hand-checked answers. So **0b includes writing
those SQL checks first**, and only then are the baselines restated under the
rule. Until then: **43 and 22 are the measured baselines, not the compliant
ones**.

### 8.10 "Today 4 wrong" is not comparable with the engine's 7–9

The "4" counts only answers the scorecard marked **wrong**. The engine's **7 to
9 per run** counts **every** not-right answer given **without a warning** —
including the *incomplete* ones. Different denominators, so the two cannot be
compared until spire is recounted by the same rule:

> **0b recounts spire with the same rule**: *wrong answers given without a
> warning* = every answer that is not-right and carries no note saying so
> (wrong + incomplete + no-data, as far as it is unwarned).

And the gate that follows for **step 3**:

> **A record is turned on only if it gives no more unwarned wrong answers than
> spire gives on that record.** If the engine is worse on that measure, turning
> it on would make things worse, and the record stays on spire's path.

### 8.11 "No full local copy" — defined (step 1)

The reviewer's objection is right: some questions must read most of a record.
99 #17 needs **42,051 of 49,173 invoices — about 85 pages — and Oracle filtering
cannot reduce it** (the criterion is a business definition, not a column). So:

| Rule | What it means |
|---|---|
| **No stored copy** | no full copy of any entity is kept between questions; no local snapshot as a system of record |
| **Reading is allowed** | a question may stream **all the rows it needs**, one question at a time, **without keeping them** |
| **A bounded slice is allowed — declared** | the invoice-lines ↔ schedules join reads a bounded slice; it must be declared and disclosed in the answer |
| **Time limit** | a read stops at a declared limit; **an answer that hits it says it is partial and gives NO total** — the capped-scan rule, now enforced by the limit rather than by asking |
| **Measure** | every step-1 prompt records its reading time; a prompt that hits the limit is not counted as correct |

**This is what "with no full local copy" means at step 1.** The tightening
agreed with the reviewer is kept, and the escape hatch for big single reads is
named — with a limit and an honest partial answer, never a total over a scan.

### 8.12 The drift control — a meaning is not a phrase (added 2026-12-31)

The invariant (§8.6) says **exactly one** hand-written text may grow: the
meaning list. That is also the one hole the reviews left open. Read line by
line against the prototype's `definitions.yaml` (**22 entries, 24 lines**), **3
of the 22 are prompt rules in disguise**:

| # | Meaning (verbatim) | Why it is a prompt rule, not a business meaning |
|---:|---|---|
| 21 | *"check, cheque or payment followed by a number: that number is PaymentNumber (or CheckId when it has 6 digits or more), whatever the payment method."* | maps a **wording pattern** to a column; it was written after a single miss ("check 8731") |
| 12 | *"monthly trend … **When it is about processing invoices**, the date is CreationDate, not InvoiceDate."* | conditions on **what the question is about**, not on a business rule |
| 8 | *"invoice totals, counts and averages leave out cancelled invoices **unless cancelled ones are asked for**."* | conditions on **what was asked**, not on a business rule |

One more carries an unsigned number: **#13** *"unusually long: more than 30
days"* — a threshold nobody has signed.

**The vector:** the meaning list is the allowed surface, so a phrasebook could
grow there instead of in the parser — and get an SME's signature because it is
in the file that is signed. Left alone, 0a would re-create the rule book with a
better filing cabinet. **The four rules that close it, applied in 0a before any
line is signed:**

| # | Rule | How it is checked |
|---:|---|---|
| 1 | **Split the file in two** — `definitions.yaml` = a formula or a value set over **named columns**; `wording.yaml` = synonyms and phrases | a line in `definitions.yaml` that names no column and no value is in the wrong file |
| 2 | **Acceptance test per line** — a definition must name **a column and a value or an operator**. A line that refers to *how the question is phrased* or to *what was asked* is rejected — unless the sponsor signs it as a wording rule and it lives in `wording.yaml` | read the line; if it contains "when … is asked", "unless … asked for", or a followed-by pattern, it fails |
| 3 | **A drift metric reported every step** — *meanings that depend on how the question is worded*: **3 of 22 today**; it may not increase | count the lines failing rule 2 |
| 4 | **A number the user gave is a value, not a phrase** — "check 8731" is a declared **identifier form** (`PaymentNumber \| CheckId`, six digits or more), not a sentence pattern | the declaration carries the form; no text matching on the word "check" |

**What it means for 0a and 0b.** 0a signs **19 business meanings** (22 less
the 3 that move to `wording.yaml`) plus the wording rules **listed
separately, with their own signature and their own regression test**. 0b
reports the metric. The invariant is unchanged in words and tighter in fact:
**the engine has no rule for any prompt; the meaning list has none either.**

---

## 9. Proposed design — five layers, two generated, two curated, one engine

### 9.1 The layers

| Layer | Contents | Size | Source | Maintenance |
|---|---|---:|---|---|
| **L1 Schema** | resources, attributes, types, child paths, FKs, filterable / sortable, page cap, **pod quirks** (**one condition per field** — a same-field `;` pair silently returns the second only, breaking every two-sided date range; `IN (...)` returns 0 and `BETWEEN` gives HTTP 400; client-side date bound; `ReceivedAmount` always 0; data-security zeros) | 519 resources, 11,547 attributes (Financials+Procurement OpenAPI); 203 Payables objects, 11,503 columns | **generated** from corpus + one probe per resource | script |
| **L2 Vocabulary** | per-resource **field synonyms** (`vendor` → `Supplier`), value vocabularies (`closed` → the inactive set), record-type resolution | a few hundred rows | generated (LOVs) + curated aliases | small |
| **L3 Path graph** | which entity reaches which, via which key; cross-entity filter traversal; declared join keys across module/application boundaries | from 283 Payables FKs + child paths + `pod_probe_constraints` | **generated** | script |
| **L4 Operators** | `filter`, `list`, `count`, `sum`, `avg`, `min/max`, `group_by`, `rank(top n)`, `ratio`, `period_over_period`, `derived_duration`, `bucket`, `compare(a,b,key)`, `having` | **~15 operators for all modules** | **curated once** | human, rarely |
| **L5 Metrics** | "outstanding", "overdue", "aging bucket", "spend", "early payment %" — each a definition on an entity and a date field. **Already written as 22 lines in the independent prototype's `definitions.yaml`** (outstanding, awaiting approval, approved, partially paid, rejected during approval, approval date, due in the next N days, overdue, unusually long, foreign-currency, percentage paid early, check-N, supplier rows …) | ~20–40 for Payables+AR | **curated once per concept** | human, SME-signed |

### 9.2 Generate vs curate — the rule

> **If it is in the corpus or measurable on the pod, generate it. If it is a business decision, declare it once and cite it.**

Everything mechanical (L1, L3) is too large for a human and too error-prone to hand-edit: 11,547 attributes will never be curated. Everything semantic (L4, L5) is small and must be owned: `aging bucket` is not derivable from `AP_INVOICES_ALL` — it is a policy, and it needs a definition, a date field and a signature.

**Three of the five layers are shared by every module and every Fusion application.** L1 and L3 are generated from the corpus; L4 is a fixed operator set; only L5 (metrics) and a few L2 aliases are added per module. **Neither the operator catalogue nor the path graph is 31 separate prompt fixes** — they are one generated graph plus one operator set plus a small metric set, serving every module.

### 9.3 The pipeline after the change

```
prompt
  │
  ▼  resolve          words → identifiers from L2 vocabulary + L5 metric names (tables decide;
  │                   the model only chooses among declared options, never invents one)
  ▼  compose          build a query tree from L4 operators:  filter → group_by → sum → rank
  │                   every identifier validated against L1 / L3 before anything runs
  ▼  plan             deterministic: query tree → ordered steps (reuse spire's planner + KG)
  ▼  execute          existing MCP surface (query_resource, finder, path, fan-out, adaptive chunk)
  ▼  compute          local arithmetic (never an LLM)
  ▼  answer           local template (never an LLM for numbers/lists)  ← removes the 8,246-token error
  │                   if the prompt needs an undeclared operator/metric → refusal naming the one row
```

### 9.4 Changes to spire's stages — surgical

| Stage | Change | Why |
|---|---|---|
| `nl_parser` | replace the 1.1 MB prose rule book with a **schema-constrained choice** over L1–L5 identifiers | §5.6 cost; G7 repair growth; G50–G54 instability |
| `repair_catalogue` | retire repairs into the **alias table** (L2); the catalogue already exists to do this (`G7` §Fix) | the 19 repairs shrink to data |
| `planner` | **keep** `generate_plan` deterministic; let it compile a query tree instead of matching a tool registry | keeps the §A5.2 guarantee |
| `mcp_server` | keep the 253 tools; add **one generic `query_resource`** as the default path; tools remain as curated overrides | new-spire proved the generic tool costs ~250 lines and handles 519 resources |
| `synthesizer` | move numbers and lists to **local templates**; keep prose only where a sentence is genuinely needed | the set-100 #15 error is impossible locally |
| `KG` | become a **build artefact** of L1–L3 + the curated L4/L5 rows | spire's own assessment §A3 item 3 |

### 9.5 A refusal becomes a named data gap

Today: `unsupported_operation` — *"no aggregation op covers AP outstanding totals"*.
After: **"No metric `outstanding` is declared on `Invoice`. Add: `outstanding = sum(InvoiceAmount − AmountPaid) where PaidStatus in (Unpaid, Partially paid)`. Nearest declared: `invoice_total`."**

Second example — set 98 #11 (*"customer balances across four aging buckets"*): **"No metric `aging_bucket` is declared on `Invoice`. Add: `aging_bucket = bucket(DueDate, [30, 60, 90, ∞])`. Sign-off needed: the date field (`DueDate` vs `InvoiceDate`) and the boundaries."**

The refusal is then a **one-row work item**, not a code investigation — which is exactly the sponsor's complaint 2 answered structurally rather than by effort. A refusal stops being *"the system can't do this"* and becomes *"this metric is not declared yet — here is the one row to add."*

### 9.6 The determinism boundary

| Decision | Who decides |
|---|---|
| Which resource, column, operator, metric, path | **the tables** (L1–L5) |
| Which of several declared synonyms applies | the tables (first match by declared priority); if still ambiguous → the answer **states which it chose** |
| Free-form phrase that matches no declared term | the model — and the **first decision is cached as a table row**, so the second run is identical |

This is the direct answer to G50–G54: a decision that can be tabled is tabled; the model is never asked the same question twice.

### 9.7 The engine's six checks — adopted from the independent prototype

The prototype's engine (`docs/design/anthropic-report/prototype/engine.py`) is
353 lines and holds **no rule for any prompt**. What it does hold is six
general checks, and they are the answer to the **silent-drop** family (§5.1b):

| Check | What it prevents | Measured effect |
|---|---|---|
| **A stated condition must be applied** | the model states a condition and leaves it out of the query | in the prototype's **first run — before the check existed —** this happened on **at least 11 prompts**; that is *why* the check was added. It rejects the query and the model retries (up to 2 more tries) |
| **A coded field accepts only values it really contains** | empty answers from an invented status | an invented value cannot be sent |
| **Types cannot be compared across** (text / number / date) | silently wrong filters | one harder question gave wrong quarters until this was added |
| **Money is split by currency** | meaningless cross-currency totals | the engine adds the currency split itself |
| **A per-row figure cannot pass as a group total** | wrong totals | requires `sum(...)` or starting from the record that holds the amount |
| **Links are tested for duplicates** | double counting | "payment ↔ invoice 40,097 of 40,097", "approval → invoice 4,520 of 4,555" |
| **If the subject is not in the record list, say so** | showing something else instead | a correct refusal beats a wrong answer |

What the check **cannot** catch, and this plan is honest about it: **a condition
the model never states at all**. The only defence there is the meaning list
(a phrase like "partially paid" is a declared meaning, so it cannot be silently
widened — §5.1b's 99 #16 disappears when the meaning is declared).

---

## 10. Alternatives considered and rejected

| Alternative | Why rejected | Evidence |
|---|---|---|
| **Keep fixing per-prompt** | 49 gaps closed → 5 new ones found in the same round's last measurement | §6 |
| **Skill per prompt** (the new-spire PoC) | same shape as spire, smaller: 9 hand-built skills; the real baseline is **22 correct of 72 (31%)**, not "9 of 9" | §5, §5.1a |
| **LLM writes the plan freely** | rejected in spire's own assessment §A5.2; measured flips 5/13 at temperature 0 | `docs/design/ARCHITECTURE.md` §A5 |
| **Rebuild everything in new-spire** | throws away 277 test files, the guard corpora, the hallucination guard, 361 guard tests | §4.1, §4.3 |
| **Hand-curate the whole schema** | 11,547 attributes cannot be curated; must be generated | §9.2 |
| **Route everything to SQL** | violates the standing no-SQL-at-runtime rule; SQL is investigation-only | `docs/design/ARCHITECTURE.md` §A2 |
| **Let the model write SQL directly** | nothing to validate it against — **the check is where the safety came from** (11 silent drops caught) | §8.5, §9.7 |
| **A semantic-layer product** | still needs the same 22 business meanings; no mapping exists to Fusion's 9,012 queryable attributes | §8.6 |
| **A local snapshot as the system of record** | 6.4 minutes to load invoices; access rights and freshness unsolved; REST applies per-user data security | §8.5 push-back 1 |

---

## 11. The 72-prompt mapping table

Legend — **Outcome**: `A` = answered, otherwise the refusal flavour. **Family**: as §5.3. **Closer**: the declaration that would close it (`OP` operator, `MET` metric, `PATH` join path, `ALIAS` vocabulary/alias, `NULL` data path, — none needed).

### Set 98 — Advanced Collections (21 prompts, 17 answered, 4 refused)

| # | Prompt | Outcome | Family | Closer |
|---:|---|---|---|---|
| 1 | can you provide an overview of all collection strategies? | A | — | — |
| 2 | Show me the details of collection strategy 100000549839182. | A | — | — |
| 3 | Can you summarize the collection strategies based on their current status? | A | — | — |
| 4 | Are there any collection strategies currently on hold? | A | — | — |
| 5 | Which collection strategies belong to the US1 Business Unit? | A | — | — |
| 6 | Can you identify collection strategies that have incomplete customer account information? | A | — | — |
| 7 | Which collection strategies are currently active? | A | — | — |
| 8 | Can you find collection strategies created during 2024? | A | — | — |
| 9 | Show me the collection strategies associated with customer account 59300. | A | — | — |
| 10 | Can you find the collection strategies assigned to Williams Gym? | A | — | — |
| 11 | Can you generate a report showing customer balances across four aging buckets? | `unsupported_operation` | A | MET `aging_bucket` + OP `bucket` |
| 12 | Can you provide the dunning letters report for customer collections? | `unknown_entity` | E | none — BI Publisher layout, out of scope |
| 13 | Can you show the delivery details for customer payment promise confirmations? | `unparseable` | C | ALIAS record-type (`Delivery` is a cross-module entity) |
| 14 | Can you provide an aging analysis using a common currency? | `unsupported_operation` | A | MET `aging_bucket` + OP `bucket` + currency conversion (declared) |
| 15 | Can you provide an overview of the available collections data points? | A | — | — |
| 16 | Show me the details of collections data point 20010. | A | — | — |
| 17 | Can you summarize collections data points by category? | A | — | — |
| 18 | Which collections data points can be used for scoring? | A | — | — |
| 19 | Can you identify collections data points with missing descriptions | A | — | — |
| 20 | Show me the data points categorized under Financial Data. | A | — | — |
| 21 | Which collections data points use the Number data type? | A | — | — |

### Set 99 — Payables (33 prompts, 18 answered, 15 refused)

| # | Prompt | Outcome | Family | Closer |
|---:|---|---|---|---|
| 1 | What is the total outstanding liability in Accounts Payable? | `unsupported_operation` | A | MET `outstanding` + OP `sum` |
| 2 | Which suppliers account for the largest share of outstanding payables? | A | — | — |
| 3 | What is the total value of invoices awaiting approval? | A | — | — |
| 4 | How much of the current AP liability is due in the next 7 days? | A | — | — |
| 5 | How much of the current AP liability is due in the next 60 days? | A | — | — |
| 6 | Which suppliers have the highest average invoice values? | `unsupported_operation` | A | OP `avg` + `rank` |
| 7 | What is the average time taken to process an invoice from creation to approval? | `unsupported_operation` | A | OP `derived_duration` + `avg` |
| 8 | Which invoices have been approved but are not yet paid? | `unsupported_filter` | B | ALIAS ownership (`approval_status` → Invoice) |
| 9 | What is the total value of invoices rejected during approval? | `unsupported_filter` | B + A | ALIAS ownership + OP `sum` |
| 10 | Which suppliers have experienced the highest increase in invoice value compared with the previous period? | `unsupported_operation` | A | OP `period_over_period` + `rank` |
| 11 | What percentage of invoices were paid before their due dates? | `unsupported_operation` | A | MET `paid_before_due_rate` + OP `ratio` |
| 12 | Which payment terms are associated with the highest outstanding liabilities? | `unsupported_operation` | A | MET `outstanding` + OP `group_by` + `rank` |
| 13 | What is the monthly trend in invoice processing volume? | `unsupported_operation` | A | OP `group_by` (period) |
| 14 | Which suppliers have invoices pending for an unusually long time? | `unsupported_filter` | B | PATH Supplier → Invoice (`pending`, `older_than_n_months`) |
| 15 | What is the distribution of AP liabilities across different currencies? | `unsupported_filter` | A | OP `group_by` (currency) — a group request was routed as a filter |
| 16 | Which invoices have been partially paid, and what balances remain? | A | — | — |
| 17 | What is the total value of invoices that have not yet entered the approval process? | `unsupported_filter` | B + A | ALIAS ownership + OP `sum` |
| 18 | Which suppliers have the highest number of invoices awaiting payment? | `unsupported_operation` | A | OP `count` + `group_by` + `rank` |
| 19 | Show invoice number, invoice date, invoice amount, currency code, and invoice description for all AP invoices. | A | — | — |
| 20 | Retrieve invoice number, supplier name, supplier number, business unit, and invoice date for invoices created during the current accounting year. | `unsupported_operation` | C | root choice (invoice-rooted, not supplier-rooted) |
| 21 | Show invoice number, invoice amount, amount paid, and remaining balance for partially paid invoices. | A | — | — |
| 22 | Display invoice number, supplier name, invoice date, due date, and days overdue for outstanding invoices. | `unsupported_filter` | B | PATH Supplier → Invoice (`unpaid`) |
| 23 | Show invoice number, approval status, approver name, approval date, and rejection reason for invoices processed through approval. | A | — | — |
| 24 | Retrieve invoice number, purchase order number, supplier name, invoice amount, and matched amount for PO-matched invoices. | A | — | — |
| 25 | Show invoice number, invoice line number, line description, quantity, unit price, and line amount. | A | — | — |
| 26 | Display invoice number, distribution line number, distribution amount, code combination ID, and accounting date. | A | — | — |
| 27 | Retrieve payment number, payment date, payment amount, currency, payment method, and supplier name. | A | — | — |
| 28 | Show invoice number, tax classification code, tax rate, taxable amount, and tax amount for AP invoices. | A | — | — |
| 29 | Display invoice number, business unit, ledger, accounting date, accounting status, and accounted amount. | A | — | — |
| 30 | Show supplier name, invoice number, invoice date, payment terms, due date, and payment status for supplier invoices. | A | — | — |
| 31 | Retrieve invoice number, hold name, hold reason, hold date, release date, and hold status for invoices with holds. | A | — | — |
| 32 | Show invoice number, supplier number, invoice currency, invoice amount, and exchange rate for foreign-currency invoices. | A | — | — |
| 33 | Display invoice number, invoice date, creation date, created by, last updated date, and last updated by for AP invoices. | A | — | — |

### Set 100 — cross-module AP (18 prompts, 5 answered, 12 refused, 1 error)

| # | Prompt | Outcome | Family | Closer |
|---:|---|---|---|---|
| 1 | Compare purchase order amounts with corresponding supplier invoice amounts and identify differences. | A | — | — |
| 2 | Which purchase orders have been invoiced but have not yet been fully billed? | `missing_identifier` | C | guard policy (a filtered list needs no identifier) |
| 3 | Show supplier invoices along with their associated purchase order numbers, PO amounts, and receipt amounts. | A | — | — |
| 4 | Identify invoices where the invoiced quantity exceeds the quantity received against the purchase order. | `unsupported_filter` | B | PATH Invoice → PurchaseOrder (`received_less_than_ordered`) |
| 5 | Which purchase orders have received goods or services but have no corresponding supplier invoice? | `unsupported_filter` | B | PATH PurchaseOrder → Invoice, with OP `absence` |
| 6 | Compare AP invoice amounts with their corresponding accounted amounts in General Ledger. | `unsupported_operation` | D | OP `compare` on `invoiceLines.LineAmount` (declare the basis) |
| 7 | Show supplier invoices with their accounting period, ledger name, account combination, and accounting status. | A | — | — |
| 8 | Identify AP invoices that have been validated but are not yet transferred to General Ledger. | `unsupported_filter` | B | ALIAS ownership (`status` → Invoice, declared correctly) |
| 9 | Summarize AP liability balances by General Ledger liability account. | `unsupported_operation` | A | MET `liability` + OP `group_by` on **`LiabilityDistribution`** — the column is **on the invoice row** (measured §8.2); no child path needed |
| 10 | Which accounting periods contain AP invoices that have not been fully accounted? | `unsupported_operation` | A | OP `group_by` (accounting period) |
| 11 | Compare AP payments with corresponding bank statement transactions and identify unmatched payments. | `unsupported_operation` | D | **NOT closable** — no join key found payments ↔ bank transactions (not G24 — see §8.2); heuristic only |
| 12 | Show supplier payments with payment dates, bank account details, reconciliation status, and payment amounts. | A | — | — |
| 13 | Which AP payments have been issued but are not yet reconciled with bank statements? | A | — | — |
| 14 | Summarize outstanding AP payments by payment bank account and currency. | `unsupported_operation` | A | OP `group_by` (two dimensions) + `sum` |
| 15 | Identify suppliers with outstanding invoices and show their supplier-site information and payment terms. | **ERROR** | — | local synthesis (no model output for the answer body) |
| 16 | Show AP invoices associated with suppliers whose payment sites are inactive. | `unsupported_filter` | B | PATH Supplier → `sites` child → Invoice, with a site-status predicate |
| 17 | Compare supplier-level outstanding balances with supplier payment terms. | `unsupported_operation` | D | OP `compare` + a declared metric pair (uncertain) |
| 18 | Which suppliers have multiple active payment sites associated with AP transactions? | `unsupported_filter` | B | PATH + OP `having` (count > 1) |

### Family totals

| Family | Count | Closable |
|---|---:|---|
| A — operation / metric not declared | 14 | 12–14 |
| B — filter owned by another entity | 10 | 9–10 |
| D — comparison / join | 3 | 1–2 |
| C — root / vocabulary | 3 | 2–3 |
| E — out of scope | 1 | 0 |
| **Refusals** | **31** | **26–30** |
| Error — synthesis length | 1 | 1 |
| **F — silent drop** (4 wrong *answers*, not refusals — §5.1b) | 4 | 4 |
| **Projected correctness** | **22/72 correct today (31%)** | **52–56 arithmetic · 60 target · 43 measured** |

---

## 12. Phased plan, effort, definition of done

**Re-sequenced 2026-12-31** — adopts the reviewer's approved order (§8.7) and the
corrected baseline (§5.1a).

| Phase | Work | Deliverable | Effort | Gate to next |
|---|---|---|---|---|
| **0a** | **Agree the 22 business meanings** (`definitions.yaml`), one owner, **signed** — and **settle the three contradictions** (§8.8: `Not required` as both *approved* and *not yet entered*; `Required` vs *not yet entered*; *outstanding* ignoring supplier credits) | one signed page; exact match on the 18 SQL prompts goes **4 → 10**; **all 9 `ApprovalStatus` values** written against (42,043 non-cancelled for `Not required`) | ~1 day | **each line signed by the sponsor**; where a decision differs from the SQL, **change the SQL and rescore** |
| **0b** | **Repeatable scoring** of the 72 (verdict taxonomy) and the 410-prompt set; **write the 9 missing SQL checks** (§8.9: 99 #19, #24, #25, #26, #27, #30, #33; 100 #12, #15) and the 3 for spire's hand-checked answers; **recount spire's "wrong" by the unwarned rule** (§8.10) | a reproducible baseline, **both baselines restated under "matches SQL"** | 2–3 days | **someone else gets the same result**; the 19 hand-checked prompts now have SQL |
| **1** | **Engine for Payables behind a flag**, **filtering at Oracle** (at most one condition per field ✓ §8.4), **applying every condition again to the rows returned**; **no stored copy**, a single question may read what it needs **without keeping it**, with a time limit (§8.11) | the engine running against Oracle, no stored copy | ~1–2 windows | **≥ 43 of 72**; **reading time measured**; a prompt hitting the time limit says it is partial and gives no total |
| **2** | **Shadow mode, log only** — both paths answer, disagreements logged, **nothing shown from the engine** | a disagreement log where **every entry is settled by SQL or a person** | 1 window | every disagreement settled; the settled set becomes the per-record test list |
| **3** | **Turn on per record; retire that record's old rules** (the 1.1 MB rule book goes per record, not in one step) | one record moved, its old rules removed | per record | **no correct answer lost on that record** **and no more unwarned wrong answers than spire gives on it** (§8.10) |
| **4** | **Next record**; **access rights settled before real users** | per-record adoption, the 410-set as gate | per record | same tests for every record |

**Definition of done, in numbers**

| Criterion | Target |
|---|---|
| The 72 prompts, **correct** (not merely answered) | **≥ 60 correct** — a **target**; arithmetic 52–56; measured so far **43** (today 22) — and only counts once the 19 hand-checked prompts have SQL (§8.9) |
| **Wrong answers *given without a warning*** | **measured, reported, falling** — spire **recounted by the same rule in 0b** (§8.10); the "4" was wrong-scored only and is **not comparable** with the engine's 7–9 |
| The 58-prompt unseen draws (all fail in spire today) | ≥ 45 right, as the prototype measured |
| Remaining refusals | each named: an out-of-scope layout, a missing join key, or a specific declaration to add |
| **Meanings settled by the sponsor** | the **three contradictions in §8.8** decided and signed; if the decision differs from the SQL, **change the SQL and rescore** |
| **Meanings that depend on how the question is worded** | **3 of 22 today — may not increase** (§8.12); wording rules live in `wording.yaml` with their own signature and test |
| The 410-prompt regression set | no answer that was correct becomes wrong |
| Stability contract (13 BIP × 3 cold parses; 9 of 72 prompts varied in the prototype) | **13/13 stable**; cached decisions counted **outside** correctness (§8.7) |
| Adding a capability | **one declaration**, not seven edits |
| Answer length error | **0** (local synthesis) |
| Run against the pod | **no stored copy** — Oracle filtering with one condition per field; a single question may read all the rows it needs **without keeping them**, with a time limit; **a partial answer says so and gives no total** (§8.11) |
| A prompt is marked correct only if | it matches **SQL truth** (the probe's row counts differed from SQL on 10 of 13 — §8.4a) |
| A record is turned on only if | no correct answer lost **and no more unwarned wrong answers than spire gives on that record** (§8.10) |

**How success is measured and who signs.** The 72-prompt scoreboard is the
headline; every refusal is classified with a named closer; every metric in L5
carries the definition and the date field it uses, signed by the sponsor (or an
SME). **Cached prompts never count towards correctness.**

---

## 13. Risks and falsification

| Risk | Likelihood | Mitigation / falsifier |
|---|---|---|
| **Metrics get the business definition wrong** — "aging", "overdue", "early" | **high** | every metric is a declared row with a definition and a date field; SME sign-off; the answer cites the definition it used |
| **The taxonomy is incomplete** — new families appear | high | step 3 re-runs the 410-set; the family register is part of the deliverable; a prompt that fits no family becomes a new family, not a code patch |
| **Non-determinism returns** | medium | decisions come from tables; ambiguous words state the chosen column; first free-form decision cached as a row |
| **Wrong schema joins** — a path that looks plausible but is not | medium | paths generated from FKs + verified against the pod (`pod_probe_constraints.sql`); unknown paths refused, not guessed |
| **Effort underestimated** (pack + catalogues bigger than expected) | medium | step 1's gate is measurable (≥ 43 of 72, no stored copy, reading time); if the generator needs >2 windows, stop and re-plan |
| **Regression in the existing 410 prompts** | medium | do not change the answer path without the flag; the 410-set is the gate |
| **A query runs but returns the wrong rows** — the probe's 10-of-13 lesson (§8.4a) | **high** | the scoreboard is **SQL-checked**, not row-counted; the meaning list is the only defence; a prompt correct only by row count is not counted |
| **Over-claiming "0 wrong answers"** | — | **withdrawn** — the six checks catch a condition *stated and not applied*, not one *never stated*. Measure **wrong answers given without a warning** (today 4) and report it at every step |
| **Over-claiming** ("any prompt works") | — | the honest claim: **any prompt whose words resolve into the declared vocabulary, and whose operator/metric is declared** |

**What would falsify this plan.** If step 1+2 show that the generated pack cannot express a family-B prompt without hand-work, or step 3 shows that the family-A prompts need a code path rather than a catalogue row, the premise ("generated + curated layers are sufficient") is wrong and we stop before touching spire.

---

## 14. Appendix A — evidence path inventory

### 14.0 Path roots — read this first

Every path in this document is **relative to one of these two roots**:

| Repo | Absolute root | What the relative paths refer to |
|---|---|---|
| spire (the subject system, **read-only**) | `/home/bhagavan/aura/spire/` | `src/spire/…`, `docs/…`, `evidence/…`, `prompts/…`, `scripts/…`, `tests/…`, `temp/…` |
| new-spire (the companion PoC, this document's repo) | `/home/bhagavan/aura/new-spire/` | `src/promptkit/…`, `data/…`, `docs/design/…`, `scripts/…` |

A path written without a leading directory is always a **spire** path. For example:

```
evidence/w28_set99_verbose.log
  = /home/bhagavan/aura/spire/evidence/w28_set99_verbose.log

docs/fusion_applications/gaps/G24_no_paymentinvoice_to_invoice_link.md
  = /home/bhagavan/aura/spire/docs/fusion_applications/gaps/G24_no_paymentinvoice_to_invoice_link.md

src/promptkit/mcp_server.py
  = /home/bhagavan/aura/new-spire/src/promptkit/mcp_server.py
```

**Gap-file naming convention.** A bare reference such as “G5”, “G7”, “G24”, “G47”, “G50” means the file `docs/fusion_applications/gaps/G<n>_<slug>.md`. The complete list of the gap files this document cites is in §14.2.

### 14.1 spire files cited (tree form)

**spire (read-only)**

| Path | What it holds |
|---|---|
| `src/spire/nl_parser/parser.py` | 5,571 lines; 76 `re.compile`; 19 `_apply_*` |
| `src/spire/nl_parser/repair_catalogue.py` | the repair register (G7) |
| `src/spire/nl_parser/stability.py` | the stability contract (G5) |
| `src/spire/nl_parser/context/**` | 143 `.sysprompt` files, 1.1 MB |
| `src/spire/planner/planner.py` | `generate_plan` (line 108), deterministic |
| `src/spire/planner/registries.py` | `_AGGREGATION_TOOLS`, `_COMPARISON_TOOLS`, … |
| `src/spire/mcp_server/server.py` | 253 `@mcp.tool()` functions |
| `src/spire/mcp_server/tools/invoices.py` | pod quirks in the docstring; `OVERFETCH_LIMIT`; `_PROJECTED_FIELDS` |
| `src/spire/synthesizer/synthesizer.py` (3,802), `prompts.py` (3,809), `response_validation.py` (955) | prose answer synthesis + hallucination guard |
| `src/spire/executor/executor.py` | 1,007 lines |
| `docs/design/ARCHITECTURE.md` | §A1–A5 assessment (2026-12-20), incl. the KG-as-planner ruling |
| `docs/fusion_applications/gaps/CLOSE-OUT_REPORT_2026-12-30.md` | the 49-gap round, 410 prompts |
| `docs/fusion_applications/gaps/HUNTING_PLAN.md` §12 | the 10 seam families PF-1…PF-10 |
| `docs/fusion_applications/gaps/G5_no_stability_contract.md`, `G7_repair_layer_grows.md` | stability contract + repair-layer register |
| `docs/fusion_applications/gaps/G50_ap_invoice_aging_outcome_flips.md`, `G51_bip_report_refusal_entity_flips.md`, `G52_gl_trial_balance_fields_flip.md`, `G53_gl_actual_vs_budget_modules_flip.md`, `G54_unposted_journals_outcome_flips.md` | the five stability defects (full list in §14.2) |
| `docs/fusion_applications/dossiers/financials/payables_DOSSIER.md` | 203 objects, 11,503 columns, 283 FKs, 29 REST roots |
| `docs/fusion_applications/dossiers/financials/*.json` | `tables.json` (3,204), `views.json` (909), `rest_resources.json` (548), `pod_columns.csv` (168,705) |
| `scripts/sql/kg_schema.sql` | `kg_vocabulary.vocab_kind` includes `entity_synonym`, `field_synonym` |
| `scripts/sql/modules/financials/payables.sql`, `payables_routes.sql` | the module dictionary + route map |
| `scripts/stability_check.py`, `scripts/sweep_gate.py` | the instruments |
| `prompts/financials/98_financials_advcollections_queries.txt`, `prompts/financials/99_financials_ap_queries.txt`, `prompts/financials/100_financials_cross_module_ap.txt` | the 72 unseen prompts |
| `temp/w28_run_new_sets.sh` | the driver that ran sets 98–100 |
| `evidence/w28_set98_verbose.log`, `evidence/w28_set99_verbose.log`, `evidence/w28_set100_verbose.log`, `evidence/w28_new_sets_progress.log` | the Window-28 run |
| `evidence/w27_all_44_92.log` | the 410-prompt run |

**new-spire (companion PoC)**

| Path | What it holds |
|---|---|
| `src/promptkit/mcp_server.py` | 4 generic MCP tools (vs 253) |
| `src/promptkit/catalog.py`, `data/catalogue.json` | generated catalogue: 519 resources, 11,547 attributes, `children_detail` |
| `src/promptkit/graph.py` | fan-out, adaptive chunking, condition matching |
| `src/promptkit/skills/` | 11 skills (the PoC's capability mechanism) |
| `docs/design/REST_AI_APP_DESIGN.md` | the REST-only design |
| `docs/design/FIX_PLAN_FRAMEWORK.md` | **this document** |

### 14.2 Complete manifest of the gap files cited (all under `/home/bhagavan/aura/spire/docs/fusion_applications/gaps/`)

| Referred to as | Full file name |
|---|---|
| G5 | `G5_no_stability_contract.md` |
| G7 | `G7_repair_layer_grows.md` |
| G21 | `G21_country_column_blank_after_projection.md` |
| G22 | `G22_phantom_enabled_column.md` |
| G23 | `G23_gl_journal_entities_have_no_edges.md` |
| G24 | `G24_no_paymentinvoice_to_invoice_link.md` |
| G47 | `G47_sweep_tail_slow_reads_over_the_paging_ceiling.md` |
| G50 | `G50_ap_invoice_aging_outcome_flips.md` |
| G51 | `G51_bip_report_refusal_entity_flips.md` |
| G52 | `G52_gl_trial_balance_fields_flip.md` |
| G53 | `G53_gl_actual_vs_budget_modules_flip.md` |
| G54 | `G54_unposted_journals_outcome_flips.md` |
| (the whole register) | `INDEX.md`, `BUG_REGISTER.md`, `FAILURES.md`, `FIX_GROUPS.md`, `COVERAGE.csv` |
| the round report | `CLOSE-OUT_REPORT_2026-12-30.md` |
| the pattern register | `HUNTING_PLAN.md` §12 |
| (the remaining 63) | every other `G<n>_<slug>.md` in the directory — 68 files in total |

**Other spire data files cited, with their absolute paths**

| Cited as | Absolute path |
|---|---|
| `tables.json`, `views.json`, `rest_resources.json`, `pod_columns.csv`, `pod_objects.csv`, `pod_probe_constraints.sql`, `business_objects.json`, `reports.json` | `/home/bhagavan/aura/spire/docs/fusion_applications/dossiers/financials/<name>` |
| `payables_DOSSIER.md` | `/home/bhagavan/aura/spire/docs/fusion_applications/dossiers/financials/payables_DOSSIER.md` |
| `kg_schema.sql`, `modules/financials/payables.sql`, `modules/financials/payables_routes.sql`, `modules/financials/payables_compose.sql` | `/home/bhagavan/aura/spire/scripts/sql/<…>` |
| `parser.py`, `repair_catalogue.py`, `stability.py`, `context_assembly.py`, `context/**` | `/home/bhagavan/aura/spire/src/spire/nl_parser/<…>` |
| `planner.py`, `registries.py`, `plan_builders.py`, `lookup.py` | `/home/bhagavan/aura/spire/src/spire/planner/<…>` |
| `server.py` | `/home/bhagavan/aura/spire/src/spire/mcp_server/server.py` |
| `tools/*.py` (114 files) | `/home/bhagavan/aura/spire/src/spire/mcp_server/tools/` |
| `synthesizer.py`, `prompts.py`, `response_validation.py`, `aggregation.py`, `p2p.py` | `/home/bhagavan/aura/spire/src/spire/synthesizer/<…>` |
| `executor.py` | `/home/bhagavan/aura/spire/src/spire/executor/executor.py` |
| `ARCHITECTURE.md` | `/home/bhagavan/aura/spire/docs/design/ARCHITECTURE.md` |
| `stability_check.py`, `sweep_gate.py`, `gen_wNN_kg.py`, `gen_module_dict_kg.py`, `gen_module_route_kg.py`, `gen_module_compose_kg.py` | `/home/bhagavan/aura/spire/scripts/<…>` |
| `prompts/financials/` (101 files) | `/home/bhagavan/aura/spire/prompts/financials/` |
| `tests/` (277 `test_*.py`) | `/home/bhagavan/aura/spire/tests/` |

---

## 15. Appendix B — how every number was measured, and corrections

```bash
cd /home/bhagavan/aura/spire

git log --oneline | wc -l                                  # 1,825 commits
git log --merges --oneline | wc -l                         # 361
find src/spire -name "*.py" | xargs wc -l | tail -1        # 124,103
grep -c "@mcp.tool" src/spire/mcp_server/server.py         # 253
ls src/spire/mcp_server/tools/*.py | wc -l                 # 114
ls tests/test_*.py | wc -l                                 # 277
ls docs/fusion_applications/gaps/G*.md | wc -l             # 68
find src/spire/nl_parser/context -name "*.sysprompt" | wc -l   # 143
du -sh src/spire/nl_parser/context                         # 1.1M
wc -l src/spire/nl_parser/parser.py                        # 5,571
grep -c "re.compile(" src/spire/nl_parser/parser.py        # 76
grep -c "def _apply_" src/spire/nl_parser/parser.py        # 19
grep -c "(refusal:" evidence/w28_set98_verbose.log         # 4
grep -c "(refusal:" evidence/w28_set99_verbose.log         # 15
grep -c "(refusal:" evidence/w28_set100_verbose.log        # 12
grep "stage=parse in=" evidence/w28_set*_verbose.log | awk '…'  # avg 85,849 in-tokens, 72 calls, 6,181,103 total
```

**Corrections to statements made earlier in this engagement (recorded for honesty)**

| Earlier statement | Corrected |
|---|---|
| "190 MCP tools" | **253** — my count matched only `async def search_*`; the decorated surface is 253 |
| "`parser.py` is 4,712 lines / 67 regexes" | **5,571 lines / 76 `re.compile`** today (4,712 / 67 was the G7 measurement of 2026-12-25) |
| "9 of 9 prompts work" (new-spire) | those 9 were hand-built to match; the real baseline is **22 correct of 72 (31%)** — §5.1a |
| baseline "40 answered (56%)" | **22 correct (31%)** — answered ≠ correct: 11 incomplete, 4 wrong, 3 no data — §5.1a |
| "72 unseen prompts" | set 98 repeats 20 of 21; on the **52 new** prompts **6 are correct (12%)** — §5.1a |
| "refusals are the failure" | the **4 wrong answers** (silent drops) are worse — §5.1b, family F |
| "liability by GL account is behind an opaque href" | **`LiabilityDistribution` is on the invoice row** (measured) — §8.2 |
| "reconciliation needs a bank link" | **`ReconciledFlag` filters at Oracle** (1,849, or **1,779** excluding voided = SQL) — §8.2 |
| "`approval_status` is mis-owned (AbsenceEntry)" | Invoice declares **no** approval filter; `ApprovalStatus` is a field with **9 values** — §5.4 |
| "aging bucket operator does not exist" | **aging tools exist** (`626d1c9`, G55–G57); 98 #11 is a trigger-word defect — §5.4 |
| G24 cited for payments ↔ bank | G24 is payment-invoice → invoice (fixed); payments ↔ bank is still **no join key** — §8.2 |
| estimated "66–70 of 72" | re-based on the 22-correct baseline: **52–56 arithmetic; 60 is a target** — §8.1 |
| "generate an entity spec" as new work | **49 entity specs already exist** (`specs/entities/*.yaml`), none for Payables — §10, §12 |
| "reconciliation: 1,849 = SQL truth" | **1,849 includes 70 voided**; `ReconciledFlag=false;PaymentStatus<>'Voided'` = **1,779** = SQL (**and `ReconciledFlag=false` and `PaymentStatus<>'Cleared'` select the same payments on this pod — either condition alone gives 1,849**; verified row-for-row) — §8.2 |
| "estimated 60–66 correct" | **withdrawn**: the arithmetic is **52–56**; **60 is a target**; measured so far **43** — §8.1 |
| "ApprovalStatus has 4 values" | **at least 6 measured, 9 counted by the reviewer** (`Workflow approved` 1,356 · `Initiated` 40 added); `ValidationStatus` ≥ 4 (8), `AccountingStatus` ≥ 3 (4) — §8.4 |
| "Approved is not a value on this pod" | **wrong** — `Workflow approved` **1,356** and `Manually approved` **122** exist; the earlier claim tested only the literal string `Approved` (0) — §8.4 |
| "24 of 24 reachable" | **expressible, not correct**: SQL differs on **10 of 13** live queries (cancelled invoices, voided payments, `Required` vs `Initiated`) — §8.4a |
| "0 wrong answers / 0 silent drops" as a target | **not reachable** with the six checks — measure **wrong answers given without a warning** — §12 DoD, §8.7 |
| "`;` only fails on a status field" | **fails on every same-field pair**, incl. every two-sided date range; at most **one condition per field**; the engine re-applies every condition — §8.4 item 1 |
| "`fin_reference.py` in `nl_parser/`" | **`src/spire/mcp_server/tools/fin_reference.py:464`** — §8.2 |
| "the engine wins a disagreement" / "retire the rule book early" | **withdrawn** — shadow mode is **log-only**; retire a record's rules **after** that record is on — §8.7 |

---

## 16. Glossary

| Term | Meaning |
|---|---|
| **resource** | a Fusion REST collection, e.g. `invoices`, `payablesPayments` |
| **attribute / column** | a field on a resource, e.g. `InvoiceAmount` |
| **path (join path)** | how entity A reaches entity B: an FK, a child collection, or a declared key |
| **operator** | a query verb: `sum`, `avg`, `count`, `group_by`, `rank`, `bucket`, `compare` |
| **metric** | a named business definition, e.g. `outstanding = sum(InvoiceAmount − AmountPaid) where PaidStatus in (…)` |
| **seam** | the layer at which a word is dropped (the seven representations, §7.1) |
| **family** | a trigger pattern of failures (PF-1…PF-10) |
| **defect-shaped refusal** | a refusal where the entity already declares the capability under another name |
| **capped scan** | a read limited by a page/scan cap; its total is a sample, not the population |
| **stability contract** | same prompt, three cold parses → same decision |
| **silent drop** | a condition the prompt stated that was not applied — the answer looks normal and is wrong (family F) |
| **business meaning** | a line in `definitions.yaml`: what "outstanding", "awaiting approval", "partially paid" mean — signed by an SME, not a prompt rule |
| **shadow mode** | both paths answer, **disagreements are logged and settled by SQL or a person** — nothing from the engine is shown until a record passes its tests (§8.7) |

---

## 17. Merge sheet — two independent solutions, one design

**Source:** `docs/design/anthropic-report/05_MERGE_SHEET.md` (in spire) proposed
this structure; the table is completed here with the settled decisions.

| Decision | FIX_PLAN (this document, rev 3) | Independent report | **Merged choice (adopted 2026-12-31)** |
|---|---|---|---|
| Starting score | 40 answered (rev 2) → **22 correct (31%)** | 22 correct, from logs | **22 correct / 72** — the verdict taxonomy, not "answered" |
| Main cause | missing operators + paths | those **plus** few declared fields (24 of 100) and dropped conditions | **both** — closed list of named shapes **+** declared-field gap **+** silent drops |
| First build step | generate schema + vocabulary | **agree the meanings first**; then stop silent wrong answers | **agree the 22 meanings (Phase 0a)**; re-score (0b); engine in shadow mode (4) |
| Where field definitions come from | generated from the corpus | extend spire's entity specs from Oracle's description | **generated from the corpus + the pod row shape** (100 invoice attrs, not 93); B1's 49 specs as the base — add Payables |
| How filters work | aliases + links | any declared field, operator and value | **any declared field × operator × measured value**; `;` = AND (verified) |
| Totals and groups | ~15 operators + metrics | one engine + business terms | **one engine (`engine.py`, 353 lines) + the 22 meanings** |
| Links | generated from FKs | declared and **verified on the pod** | **generate, then verify** (payment→invoice 40,097/40,097 …) |
| Model's role | chooses from declared options; first choice saved | chooses from declared options; lists every condition | **both**: declared options **+** the six checks **+** a tabled/resolved decision for repeatability |
| Offline testing | not covered (rev 2) | existing logs + replay (B3) | **adopt**: replay + the 410 set + new unseen draws |
| Main target | ≥ 66 of 72 also 0 wrong | 0 silent wrong answers; set the number after Phase 0 | **60 correct as a target; unwarned wrong answers measured, not promised zero** (today 22 correct / 4 wrong-scored) |
| Guard against over-fitting | re-run the 410 set | 410 set **plus** new unseen prompts | **both** |
| Data source | not stated (rev 2) | local snapshot (6.4 min for invoices) | **Oracle filter first**; snapshot only as a governed cache — and settle access rights + freshness before any replacement |

**The scoring of the two solutions, filled in honestly.** The
`05_MERGE_SHEET.md` leaves this blank for someone other than the authors; this
is my reading of it, from the evidence on file (0 = not covered, 1 = partly,
2 = covered with evidence):

| Question | FIX_PLAN (rev 3) | Independent report |
|---|---:|---:|
| Claims backed by code, logs or data? | 2 | 2 |
| Prevents silent wrong answers? | 1 (check added from the report) | 2 |
| Says what each of the 72 prompts needs? | 2 (§11, all 72) | 2 (§04_CAUSE_MAP_50) |
| Adding a capability takes one declaration? | 2 | 2 |
| Reuses what spire already has? | 2 (rev 2 scored low here — corrected §10) | 1 |
| Can each phase be tested and stopped? | 2 | 1 (phases not laid out) |
| Says what cannot be solved, with proof? | 2 (rev 3: boundary narrowed, every row measured) | 2 |

---

## 18. Source documents and their paths

**This plan's own family (new-spire):**

| File | What it is |
|---|---|
| `/home/bhagavan/aura/new-spire/docs/design/FIX_PLAN_FRAMEWORK.md` | **this document** |
| `/home/bhagavan/aura/new-spire/docs/design/ANALOGY_AND_ROOT_CAUSE.md` | the root cause in plain language (the dictionary/phrasebook, the seven hands, the photocopier) |
| `/home/bhagavan/aura/new-spire/docs/design/PROBE_HOLISTIC_QUERIES.md` | the probe: 24 family-A/B refusals as predicates over the generated schema |
| `/home/bhagavan/aura/new-spire/docs/design/probe_holistic_results.json` | the probe's machine-readable result (24 rows) |
| `/home/bhagavan/aura/new-spire/scripts/probe_holistic_queries.py` | the probe itself (re-runnable) |
| `/home/bhagavan/aura/new-spire/docs/design/REST_AI_APP_DESIGN.md` | the earlier REST-only design (background) |

**The independent review (spire, read-only):**

| File | What it is |
|---|---|
| `docs/design/anthropic-report/08_DETAILED_REPORT_FOR_REVIEW.md` | full report — **start here**, §1–2, 8, 10 |
| `docs/design/anthropic-report/07_ROOT_CAUSE_AND_PROTOTYPE.md` | the short version |
| `docs/design/anthropic-report/03_SCORECARD_72.md` | how spire's 72 answers were scored (**22 correct**) |
| `docs/design/anthropic-report/04_CAUSE_MAP_50.md` | what each failed prompt needs |
| `docs/design/anthropic-report/01_REVIEW_OF_FIX_PLAN.md` | its review of this plan (8 corrections — all accepted, §8.5) |
| `docs/design/anthropic-report/09_REVIEW_OF_REVISION_3.md` | **the review of revision 3** — six corrections A–F, all accepted (§8.7) |
| `docs/design/anthropic-report/02_PROPOSED_PLAN.md` | its proposal |
| `docs/design/anthropic-report/05_MERGE_SHEET.md` | the merge structure (§17 completes it) |
| `docs/design/anthropic-report/06_EVIDENCE_ALREADY_RECORDED.md` | which fields already hold values in saved rows |
| `docs/design/anthropic-report/prototype/engine.py` | the engine, 353 lines, **no prompt rules** |
| `docs/design/anthropic-report/prototype/ask.py` | question → query, 86 lines |
| `docs/design/anthropic-report/prototype/model.yaml` | the record list — 16 records, 129 lines |
| `docs/design/anthropic-report/prototype/definitions.yaml` | **the 22 business meanings** |
| `docs/design/anthropic-report/prototype/results_72.csv`, `results_unseen.csv` | per-prompt prototype results |
| `docs/design/anthropic-report/prototype/fetch.py`, `build.py`, `judge.py` | the data copy, the builder, the SQL scorer |

All spire paths above are relative to `/home/bhagavan/aura/spire/` (§14.0).
Copies of this document's family also sit in
`/home/bhagavan/aura/spire/docs/fusion_applications/gaps/`.

---

*End of proposal (revision 5, 2026-12-31 — merged with the independent report,
the reviewer's six corrections to revision 3 (§8.7) and its four points before
step 1 (§8.8–§8.11)). No code has been written for this plan. **The reviewer has
approved starting 0a and 0b and has no objection to step 1** once the four
points in §8.8–§8.11 are settled.*
