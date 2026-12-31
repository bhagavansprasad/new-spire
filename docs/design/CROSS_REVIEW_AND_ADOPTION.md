# Cross-review and adoption — two independent solutions, one design

**Date:** 2026-12-31 · **Status:** adopted, **revision 5** — 0a and 0b approved by the reviewer; four points before step 1 accepted (§2a, §2b) · **Scope:** the spire fix plan

**Read this first.** It is the one-page record of: what the independent report
found, where my plan was wrong and how it is corrected, what the reviewer corrected
in revisions 3 and 4, what I push back on, the holistic invariant, the approved
sequence, and the file list. The full argument is in `FIX_PLAN_FRAMEWORK.md` (§8.5,
§8.7, §8.8–§8.11, §17); the plain-language version is in
`ANALOGY_AND_ROOT_CAUSE.md`.

---

## 1. What the independent report is

**Path:** `/home/bhagavan/aura/spire/docs/design/anthropic-report/` (spire,
read-only). Start at `08_DETAILED_REPORT_FOR_REVIEW.md` (§1–2, 8, 10), or the
short version `07_ROOT_CAUSE_AND_PROTOTYPE.md`.

It reached the **same root cause** as the fix plan, and did what the plan had
only argued: **built a working prototype** — a 353-line query engine with **no
rule for any prompt**, a 16-record model (129 lines), and a **22-line list of
business meanings** — then scored the same 72 prompts against SQL.

| The 72 prompts | spire today | Prototype |
|---|---:|---:|
| correct | **22** | **43** |
| close (right question, slightly different figure / extra rows) | — | 12 |
| correctly says the data is not available | 0 | 2 |
| not right | 50 | 15 |
| tokens to understand one question | ~85,849 | **~5,900** |

And on **58 prompts it had never seen** (all fail in spire): **45 right, 3
close, 10 not right**. Adding a record costs 5–15 lines in the record list —
**no code**.

---

## 2. Where my plan was wrong — accepted and corrected (10 items)

| # | My plan said | The report showed | What I verified myself | Fixed in |
|---:|---|---|---|---|
| 1 | baseline **40 answered (56%)** | **22 correct (31%)** — answered ≠ correct (11 incomplete, 4 wrong, 3 no data) | read `03_SCORECARD_72.md` — per-prompt verdicts are specific | §0, §5.1a, §8.1 |
| 2 | "72 **unseen** prompts" | set 98 repeats **20 of 21**; on the **52 new** prompts **6 correct (12%)** | set 98's own header, line 7 | §5.1a |
| 3 | studied the **refusals** | the worse failure is the **silent drop** — 99 #16/#21 "partially paid" widened to 9,689 (true 10); #24 PO-matched dropped; #32 foreign-currency dropped | scorecard marks all four **wrong**; `clause_coverage.py` flagged **none** | §5.1b, family F |
| 4 | "the schema is complete" | half true — **spire declares 24 of Invoice's 100 fields** | I had measured 23 of 100 reachable — same facts, better framing ("declared vs documented") | §7.3 |
| 5 | "liability by GL account is behind an opaque href" | **`LiabilityDistribution` is on the invoice row** | measured: `101.10.22100.000.000.000` on every sampled invoice (200 OK) | §8.2, probe §4.5 |
| 6 | "reconciliation needs a bank link" | **`ReconciledFlag` filters at Oracle** | measured: `ReconciledFlag=false` → **1,849** (includes 70 voided; excluding them = **1,779** = SQL); `true` → 6,638 | §8.2, probe §4.5 |
| 7 | "`approval_status` is mis-owned (AbsenceEntry)" | Invoice declares **no** approval filter; `ApprovalStatus` is a field (9 values) | KG: owner `['AbsenceEntry']`; Invoice has 0 approval filters | §5.4 |
| 8 | "no aging bucket **operator**" | **aging tools exist** (`626d1c9`, G55–G57); 98 #11 is a **trigger-word** defect | `git show 626d1c9` — `aggregate_ap_invoice_aging.py` etc. | §5.4 |
| 9 | cited **G24** for payments ↔ bank | G24 is payment-invoice → invoice and is **fixed** | read `G24_…md` | §8.2 |
| 10 | "generate an entity spec" as new work | **49 entity specs already exist** (`specs/entities/*.yaml`), **none for Payables** | `ls specs/entities/` = 49 | §10, §12 |

Also re-based: my "66–70 of 72" estimate did not add up (it assumed all 40
answers were right) → **52–56 arithmetic; 60 is a target; measured so far 43**.

---

## 2a. After revision 3 — the reviewer's six corrections, all accepted

Source: `docs/design/anthropic-report/09_REVIEW_OF_REVISION_3.md` (agrees with the
direction and with starting on 0a; six corrections before approval). **All six
accepted, each re-verified on dev37**:

| # | Correction | What I verified | Where fixed |
|---:|---|---|---|
| **A** | **60–66 did not add up** — the table gives 22 + 26–30 + 4 = **52–56**; measured so far **43** | arithmetic re-done | §8.1 — **60 is a target** |
| **B** | **"0 wrong / 0 silent drops" is not reachable** — the six checks catch a condition *stated and not applied*, not one *never stated* | correct | §12 DoD — measure **wrong answers given without a warning** |
| **C** | **the probe counted rows, not correct answers** — 10 of 13 differ from SQL | `PaidStatus<>'Paid'` 10,339 → `+CanceledFlag=false` **9,689** (SQL 9,618); payments 1,849 → less `Voided` 70 = **1,779** (SQL 1,779) | §8.4a — "**expressible**, not correct" |
| **D** | **value lists incomplete** — `ApprovalStatus` 9 (not 4), `ValidationStatus` 8, `AccountingStatus` 4; **"Workflow approved" 1,356 exists, so "approved" DOES have a value** | `Workflow approved` **1,356**, `Initiated` **40**, `Not validated` **357**, `Partially accounted` **9** | §8.4 item 2; probe §4.2 |
| **E** | **step order unsafe** — retiring the 1.1 MB rule book before widening leaves 187 records uncovered | engine 16 records, spire 203 | §12 — retire **per record** |
| **F** | `fin_reference.py` is in **`src/spire/mcp_server/tools/`**; the 11 dropped conditions **predate** the check | verified line 464 | §8.2, §9.7 |

**My three push-backs — the reviewer's answers:**

| Push-back | Answer | Outcome |
|---|---|---|
| **1. Filter at Oracle first** | **Accepted, one rule added**: `;` works across *different* fields (14/14 matched), but **fails on the SAME field** — which breaks **every two-sided date range**; `BETWEEN` 400, `IN (...)` 0 | **Accepted with the rule** — at most **one condition per field**; the engine **re-applies every condition** to the rows. Also spire has **one login** today (`personas.yaml` = `default_dev`), so Oracle filtering is not per-user security yet |
| **2. Use the engine where spire is wrong** | **Criticism accepted, remedy not viable**: nothing at run time knows which side is right; if the engine always wins the score is 43, not 60 — and it gave 7–9 confident wrong answers per run | **Accepted** — shadow mode is **log-only**; a person or SQL settles each; turn on per record |
| **3. Save accepted decisions** | **Accepted, with a boundary**: only as a **cache** — outside the engine, only engine-accepted queries, re-checked when the record list/meanings change, never hand-written, **not counted in correctness** | **Accepted** — prevents becoming the `prompt → query` table the plan forbids |

---

## 2b. After revision 4 — approved for 0a/0b, four points before step 1 (revision 5)

The reviewer's reply to revision 4: **"Revision 4 addresses all six corrections,
and I agree with the sequence. Please go ahead with 0a and 0b."** Four points to
settle before step 1 — all accepted:

| # | Point | What I verified on dev37 | Where fixed |
|---:|---|---|---|
| **1** | **the meanings contradict each other** — `Not required` (42,043 non-cancelled) counts as *approved* **and** as *not yet entered*; `Required` (4,943) means approval not started but *not yet entered* leaves it out; *outstanding* ignores supplier credits (9,689 = 9,618 + 28 credits + 27 zero + 16 no installment) | `ApprovalStatus='Not required';CanceledFlag=false` = **42,043** ✓; all **9** values confirmed | **§8.8** — the sponsor decides; if a decision differs from the SQL, **change the SQL and rescore** |
| **2** | **the pass mark needs SQL for more prompts** — 43 has 32 SQL-checked + 11 by hand; 22 has 3 by hand; 2 since matched (99 #20: 747, 100 #8: 294); SQL still needed for **99 #19, #24, #25, #26, #27, #30, #33** and **100 #12, #15** | counts agree with the report's Appendix | **§8.9** — 0b writes those 9 SQL checks first; **both baselines restated** under "matches SQL" |
| **3** | **"today 4" is not comparable with the engine's 7–9** — the 4 is wrong-scored only; 7–9 is every not-right answer **without a warning**, incomplete included | the two denominators differ | **§8.10** — 0b recounts spire by the unwarned rule; **step 3 gains the unwarned gate** |
| **4** | **define "no full local copy"** — 99 #17 needs 42,051 of 49,173 invoices (~85 pages) and Oracle filtering cannot reduce it | accept: the criterion is a definition, not a column | **§8.11** — **no stored copy**; a question **may read all the rows it needs without keeping them**; a bounded slice is declared; a **time limit**, and **a partial answer says so and gives NO total** |

**Small note accepted:** on 1,849 — `ReconciledFlag=false` and
`PaymentStatus<>'Cleared'` **select the same payments** on this pod (verified
row-for-row), so either condition alone gives 1,849.

**All 9 `ApprovalStatus` values, for the list:** `Not required` 42,693 · `Required`
4,943 · `Workflow approved` 1,356 · `Manually approved` 122 · `Initiated` 40 ·
`Resubmit for approval` 8 · `Rejected` 6 · `Stopped` 4 · `Held from approval` 1.

**Leftovers fixed in `FIX_PLAN_FRAMEWORK.md`:** the "60–66" at the merge-table
row; "single `q=` clause" → the **one-condition-per-field** rule (+ `IN (...)`
0 rows, `BETWEEN` HTTP 400); "Phase 5" → step 3; `ApprovalStatus` "4 values" →
**9**; the corrections-log "60–66" and "0 wrong" entries;
`CROSS_REVIEW_AND_ADOPTION.md` "revision 3" → **revision 5**.

---

## 3. What I adopted from the report — as-is

| Adopted | Why |
|---|---|
| **`definitions.yaml` — 22 business meanings** | it **is** the missing metric layer, written and measured: on the 18 SQL-backed prompts **exact match 4 → 10**, with-extra-rows 5 → 14 |
| **The six engine checks** | they are the answer to the silent-drop family: (a) a stated condition must be applied — **caught on 11 prompts**; (b) a coded value must really occur; (c) types cannot be compared; (d) no currency mixing; (e) a per-row figure is not a group total; (f) links are duplicate-tested |
| **The verdict taxonomy** | correct / close / right refusal / incomplete / wrong / no data / refused — replaces a binary "answered" |
| **Truth by SQL** — incl. two errors it found in the *source* SQL (status `COMPLETED` never occurs; `WFAPPROVED` 1,356 invoices omitted) and one in spire's register (supplier 1252: 85 vs 1,346) | confidence nothing earlier had |
| **The link-integrity table** | payment→invoice 40,097/40,097 · hold→invoice 14,624/14,624 · invoice→supplier 37,907/37,907 · PO→supplier 15,997/15,997 · approval→invoice 4,520/4,555 |
| **PO links are mostly on invoice lines** — 12,382 orders vs **567** on the header | changes what "PO vs invoice" means for 3 of the 15 remaining failures |
| **Cost + stability measurements** | 5,900 vs 85,849 tokens; 9 of 72 varied across 3 runs |

---

## 4. Where I push back — three points

| # | Their position | Mine | Why |
|---:|---|---|---|
| 1 | **data**: a local snapshot (invoices **6.4 minutes**, 99 pages) | **filter at Oracle first**; the snapshot only as a governed cache for what REST cannot do (invoice lines ↔ schedules) | `;` is a working AND across fields (verified 5×); `and` returns 0; **9,012 attributes are queryable**. REST also applies **per-user data security** — a shared copy must re-implement it (they list it unsolved) and has a freshness lag nobody owns |
| 2 | Option B: *"use the engine only where spire refuses"* | **where spire refuses **or** is wrong** — run both, compare, let the engine decide on disagreement | the 4 **wrong** answers look normal; Option B leaves all 4 in place |
| 3 | 9 of 72 varied across 3 runs; the engine check is the safety net | the **decision** must also be tabled (resolved question → accepted query, reviewed) | the engine checks the query it is given; it cannot make the model write the same query twice (spire: 5 of 13 flips at temp 0) |

Both documents also leave **local deterministic synthesis** unmeasured: their
prototype stops at rows; spire's synthesis is 19,194 lines and produced the
8,246-token error (100 #15). The merged plan must include and measure it.

---

## 5. The holistic invariant — the thing the merge must not lose

> **The engine carries no rule for any prompt. Capability grows by
> declarations, never by code.** Adding a record is 5–15 lines in the record
> list; adding a field is a declaration; adding a meaning is one line in
> `definitions.yaml` with a signature.
>
> **The only hand-written text allowed to grow is the meaning list — and it is
> the one thing an SME signs.** A prompt that needs something undeclared gets a
> refusal naming the declaration to add (a **one-row work item**).
>
> What would break the goal — and must be **rejected in review** — is any table
> of `prompt → query` examples compiled into the engine, or a per-prompt regex.
> Neither document proposes that.

Evidence it holds: the prototype's `engine.py` (353 lines) says *"no prompt
text, no rule for a prompt"*; adding Tax lines and collections data points
during the work took **a few lines in the record list and no code**; correct
answers went **22 → 43** on the same 72 prompts.

**The reviewer's approved sequence** (replaces the earlier one):

| Step | Work | Pass when |
|---|---|---|
| **0a** | Agree the 22 meanings, one owner, signed | each line signed |
| **0b** | Repeatable scoring of the 72 and the 410 | someone else gets the same result |
| **1** | Engine for Payables **behind a flag**, **filtering at Oracle**, **applying every condition again** | **≥ 43 of 72 with no full local copy**; reading time measured |
| **2** | **Shadow mode, log only** | every disagreement settled by SQL or a person |
| **3** | Turn on per record; **retire that record's old rules** | no correct answer lost **and no more unwarned wrong answers than spire gives on that record** |
| **4** | Next record; **access rights settled before real users** | same tests |

**Step 1 is the real test** — the 43 was measured on a full local copy, and
nobody has yet shown it with filtering at Oracle.

**Definition of done:** **60 correct of 72 as a target** (arithmetic 52–56,
today 22, measured 43) — and only counts once the **19 hand-checked prompts have
SQL** (§8.9); **wrong answers *given without a warning* measured and falling** —
spire to be **recounted by the same rule in 0b** (§8.10; the "4" was
wrong-scored only); the **three meaning contradictions settled by the sponsor**
(§8.8); the 410-set unchanged; stability 13/13; adding a capability = **one
declaration**; **no stored copy**, a question may read all it needs without
keeping it, with a time limit and **partial answers giving no total** (§8.11); a
prompt counts as correct only if it matches **SQL truth**.

**A cached decision never counts towards correctness.**

### 5.1 The drift control — one hole found after the reviews (2026-12-31)

The invariant allows **one** hand-written text to grow: the meaning list. Read
against the prototype's `definitions.yaml` (22 entries), **3 of the 22 are
prompt rules in disguise** — #21 *"check, cheque or payment followed by a
number …"*, #12 *"monthly trend … when it is about processing invoices …"*, #8
*"leave out cancelled invoices unless cancelled ones are asked for"* — and #13
carries an unsigned threshold (*"more than 30 days"*). Neither document caught
this, and neither did the review.

**The four rules now in `FIX_PLAN_FRAMEWORK.md` §8.12:** split
`definitions.yaml` (column + value/operator) from `wording.yaml` (phrases);
reject any line that refers to *how the question is phrased* or *what was
asked*; report **meanings with a wording condition — 3 of 22, may not increase**
as a 0b metric; treat a number the user gave as a declared **identifier form**,
not a sentence pattern. So 0a signs **19 business meanings** and the wording
rules separately, each with its own signature and regression test.

---

## 6. Files — every path

**This family (new-spire, `master`, PR #4):**

| File | What it is |
|---|---|
| `/home/bhagavan/aura/new-spire/docs/design/FIX_PLAN_FRAMEWORK.md` | the plan (**revision 5**, merged) — §8.5/§8.7 cross-reviews, **§8.8–§8.11 the four points before step 1**, §17 merge sheet, §5.1a/5.1b the corrected baseline and silent drops, §9.7 the six checks, §18 sources |
| `/home/bhagavan/aura/new-spire/docs/design/CROSS_REVIEW_AND_ADOPTION.md` | **this document** |
| `/home/bhagavan/aura/new-spire/docs/design/ANALOGY_AND_ROOT_CAUSE.md` | the root cause in plain language |
| `/home/bhagavan/aura/new-spire/docs/design/PROBE_HOLISTIC_QUERIES.md` | the probe of the 24 family-A/B refusals (+ §4.5 correction) |
| `/home/bhagavan/aura/new-spire/docs/design/probe_holistic_results.json` | probe result, 24 rows |
| `/home/bhagavan/aura/new-spire/scripts/probe_holistic_queries.py` | the probe (re-runnable) |
| `/home/bhagavan/aura/new-spire/docs/design/DELIVERY_PLAN.md` | **how the plan is delivered** — the seven checkpoints, per-step entry/exit criteria, the frozen baseline, the impact ledger, expected vs actual |
| `/home/bhagavan/aura/new-spire/docs/design/HANDOFF_2026-12-31_window29.md` | handoff to **Window `29_Meanings-BaselineAndDecisions`** — Scope block, the window/branch/PR plan, the paste text |
| `/home/bhagavan/aura/new-spire/docs/design/REST_AI_APP_DESIGN.md` | the earlier REST-only design (background) |

**The independent report (spire, read-only; all relative to
`/home/bhagavan/aura/spire/`):**

| File | What it is |
|---|---|
| `docs/design/anthropic-report/08_DETAILED_REPORT_FOR_REVIEW.md` | full report — start here (§1–2, 8, 10) |
| `docs/design/anthropic-report/07_ROOT_CAUSE_AND_PROTOTYPE.md` | short version |
| `docs/design/anthropic-report/03_SCORECARD_72.md` | how spire's 72 answers were scored (22 correct) |
| `docs/design/anthropic-report/04_CAUSE_MAP_50.md` | what each failed prompt needs |
| `docs/design/anthropic-report/01_REVIEW_OF_FIX_PLAN.md` | its review of this plan (the 8 corrections) |
| `docs/design/anthropic-report/09_REVIEW_OF_REVISION_3.md` | **the review of revision 3** — corrections A–F, all accepted |
| `docs/design/anthropic-report/02_PROPOSED_PLAN.md` | its proposal |
| `docs/design/anthropic-report/05_MERGE_SHEET.md` | the merge structure (§17 completes it) |
| `docs/design/anthropic-report/06_EVIDENCE_ALREADY_RECORDED.md` | fields that already hold values |
| `docs/design/anthropic-report/prototype/engine.py` | the engine, 353 lines |
| `docs/design/anthropic-report/prototype/ask.py` | question → query, 86 lines |
| `docs/design/anthropic-report/prototype/model.yaml` | 16 records, 129 lines |
| `docs/design/anthropic-report/prototype/definitions.yaml` | the 22 business meanings |
| `docs/design/anthropic-report/prototype/results_72.csv`, `results_unseen.csv` | per-prompt results |
| `docs/design/anthropic-report/prototype/fetch.py`, `build.py`, `judge.py` | data copy, builder, SQL scorer |

**Copies in spire:** `/home/bhagavan/aura/spire/docs/fusion_applications/gaps/`
(this family's five files).

**Evidence on spire (cited by both):**

| File | What it holds |
|---|---|
| `evidence/w28_set98_verbose.log`, `evidence/w28_set99_verbose.log`, `evidence/w28_set100_verbose.log` | the 72-prompt run (Window 28) |
| `prompts/financials/98_financials_advcollections_queries.txt`, `99_financials_ap_queries.txt`, `100_financials_cross_module_ap.txt` | the 72 prompts |
| `evidence/w27_all_44_92.log` | the 410-prompt run |
| `docs/fusion_applications/gaps/CLOSE-OUT_REPORT_2026-12-30.md`, `HUNTING_PLAN.md` §12 | the 49-gap round, 10 seam families |
| `docs/fusion_applications/gaps/G5_…`, `G7_…`, `G50_…`–`G54_…`, `G55_…`–`G57_…`, `G24_…` | stability, repair layer, the five flips, aging tools, the fixed link |
| `src/spire/nl_parser/parser.py` (5,571 lines), `nl_parser/context/**` (143 files), `planner/registries.py`, `mcp_server/server.py` (253 tools) | the code under discussion |
| `src/spire/nl_parser/clause_coverage.py` | the existing silent-drop guard — flags 0 of the 4 wrong answers |
| `src/spire/mcp_server/tools/fin_reference.py:464` | fetches `ReconciledFlag`, never declared (corrected path: it is in `mcp_server/tools/`, not `nl_parser/`) |
| `specs/entities/*.yaml` (49) | the existing entity specs — **none for Payables** |
| `docs/design/ARCHITECTURE.md` §A2–A5 | the KG-as-planner ruling and the assessment |

---

*End of cross-review. Adopted 2026-12-31. No code has been written for this
plan; the prototype in the report is read-only evidence.*
