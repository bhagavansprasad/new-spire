# Delivery plan — how the framework is applied to spire

**Revision 1 · 2026-12-31 · companion to `FIX_PLAN_FRAMEWORK.md`**

`FIX_PLAN_FRAMEWORK.md` says **what** changes and **why**. This document says
**how it is delivered, how each step is checked, and how we know it worked**.
Every step in the approved sequence (0a → 4) is written the same way, and a step
that cannot produce its **exit number** does not move on.

**One rule for this whole document:** a criterion is a **number, a named command
or a signed page**. "Looks good", "works now", "the code is cleaner" are not
criteria.

---

## 1. The seven checkpoints — where each is answered

| # | Your checkpoint | Where | Short answer |
|---:|---|---|---|
| 1 | Are there steps for each change? | §3–§9 | six steps; each is a numbered change with one owner |
| 2 | Entry and exit criteria for every step? | §3–§9 | every step has **entry** (what must be true to start) and **exit** (what must be true to move on) |
| 3 | How do you measure them? | §3–§9, §12 | each criterion names the command or artefact, the pod, and the day |
| 4 | Before/after impact on spire? | §2, §10 | a **frozen baseline** taken before anything changes, then the same measurement after every step — the ledger in §10 |
| 5 | How many prompts will it fix? | §13 | an estimate **per step**, graded **measured / arithmetic / target** — never a figure without a grade |
| 6 | How do you measure the quality of the fix? | §12 | seven fixed measures; the headline is **correct**, the alarm is **unwarned wrong** |
| 7 | How do you compare expected with actual? | §11 | the expected answer is **written before the run**; actual is recorded beside it; a difference gets a cause and a class |

---

## 2. P0 — the frozen baseline (do this first, before any change)

The baseline is taken **before** a single file is edited, on **dev37**, on **one
day**, by **one command set**. It is the "before" column of every table that
follows. It is stored as one file, never edited afterwards — a later run writes a
new dated file beside it.

**File:** `docs/design/baselines/baseline_2026-12-31_pod-dev37.json`
**Scorer:** `docs/design/anthropic-report/prototype/judge.py` (SQL truth) — after
0b it is the only scorer, because before 0b two answers are scored by hand.

**What is recorded, per prompt (all 72):**

| Field | Example | Why it is here |
|---|---|---|
| prompt id | `99 #17` | joins every table |
| prompt text | verbatim | so a re-run asks the same thing |
| spire response | the answer or refusal text | the thing being judged |
| verdict | correct / close / right refusal / incomplete / wrong / no data / refused | the taxonomy (binary "answered" is not enough) |
| SQL truth | the count or the value — or the word **needs-SQL** | a prompt with no truth cannot be called correct |
| **unwarned wrong** | yes / no | *not right and no note saying so* — the alarm measure (§8.10) |
| tokens, reading time | measured per prompt | the cost of the answer |
| stable across 3 runs | yes / no | a number that changes between runs is not a number |

**The baseline as measured on 2026-12-31**

| Measure | spire today | Source |
|---|---:|---|
| Prompts answered | **40 of 72** | §5.1 |
| **Prompts correct** | **22 of 72 (31%)** | §5.1a |
| Refused | 31 (families A 14 · B 10 · C 3 · D 3 · E 1) | §5.2 |
| **Wrong, given without a warning** | **4** (family F) — closed-score only; the unwarned recount is **0b** | §5.1b, §8.10 |
| Error | 1 (`100 #15`, 8,246 tokens) | §5.5 |
| Tokens per prompt | **85,849** (prototype: 5,900) | §5.6 |
| By set | 98: 17 answered / 4 refused · 99: 18 / 15 · 100: 5 / 12 + 1 error | §11 |
| Truth coverage | **19 of 22 correct have SQL; 3 are hand-checked** | §8.9 |
| Same measure, the prototype | 43 correct: 32 SQL-backed, 11 hand-checked | §8.9 |
| Stability | 9 of 72 varied across 3 runs (prototype); spire 5 of 13 flips at temp 0 | §6.3 |
| 410-prompt regression set | 24 defect-shaped refusals (12 from one alias) | §6.2 |
| Drift | 3 of 22 meanings are wording-conditioned · `engine.py` 353 lines · 16 records / 15 links | §8.12 |

**Honest label: this is the measured baseline, not the compliant one.** 19
prompts of one baseline and 3 of the other are hand-checked, and a prompt does
not count as correct under the rule until it is checked against SQL (§8.9).
0b closes that, and **the number is expected to move — down or up — and both are
recorded**.

---

## 3. How every step is written

Each step carries the same seven lines:

| Line | Meaning |
|---|---|
| **Change** | what is done — file, size |
| **Entry** | what must be true before it starts (and who confirms it) |
| **Exit** | what must be true to move on (a number, a page, or a command) |
| **Measured by** | the command or artefact that produces that number |
| **Prompts expected to fix** | a count with its grade: **measured** / **arithmetic** / **target** |
| **Rollback** | how the change is undone, and what proves it is undone |
| **Budget** | the effort agreed in `FIX_PLAN_FRAMEWORK.md` §12 |

---

## 4. Step 0a — the meanings are agreed and signed

| Line | Content |
|---|---|
| **Change** | `definitions.yaml` split into **`definitions.yaml`** (a column + a value or operator) and **`wording.yaml`** (phrases), per §8.12. **19 business meanings** are signed; the **3 wording rules** are signed separately; the **3 contradictions** of §8.8 are settled; the unsigned threshold in #13 is given a value or removed. One owner for the file. |
| **Entry** | (i) P0 baseline file written; (ii) the sponsor and one SME available; (iii) the intent is closed on dev37 (§8.8). Confirmed by: the owner. |
| **Exit** | (i) **19 lines signed, plus 3 wording rules signed separately**; (ii) **0 of 19 lines** contain "when … is asked" / "unless … asked for" / a followed-by pattern; (iii) each of the 3 contradictions has a **written decision + a signature**; (iv) where a decision differs from the SQL, the SQL is changed and the affected prompts are **rescored**; (v) **meanings with a wording condition = 3 of 22, held in `wording.yaml`** |
| **Measured by** | count the signed lines in the two files; run the acceptance test of §8.12 rule 2 over `definitions.yaml` (a grep for the three phrases, expected **0**); the signed decision page |
| **Prompts expected to fix** | **0 of 72 by itself** — spire does not read this file until step 1. *Grade: measured* (that is what the code does today). What it does change: on the 18 SQL-backed prompts of the prototype the signed list moved **exact match 4 → 10** and *with-extra-rows* **5 → 14**; and it removes three wrong counts (9,689 → 9,618; 42,693 → 42,043 for non-cancelled; `Initiated` 40 vs `Required` 4,943) |
| **Rollback** | the files are `git revert`-able; the baseline file is untouched, so "undone" = the signed page withdrawn and the two files back to their previous commit |
| **Budget** | ~1 day |
| **Gate to 0b** | each line signed; 0 wording lines in `definitions.yaml`; the three decisions signed |

**Why this is a step and not paperwork:** three of the 22 meanings currently
give **two different answers for the same invoices** (§8.8). Any count built on
them is wrong in a way no engine can catch.

---

## 5. Step 0b — the measurement becomes repeatable and honest

| Line | Content |
|---|---|
| **Change** | (i) the verdict taxonomy is written down and applied by a script, not by eye; (ii) the **9 missing SQL checks** are written — `99 #19, #24, #25, #26, #27, #30, #33` and `100 #12, #15` — plus the **3** for spire's hand-checked answers; (iii) **spire is recounted** by the unwarned rule (§8.10); (iv) the drift metric of §8.12 rule 3 is added to the scorer's output |
| **Entry** | 0a exit met (the meanings are signed, so the SQL is written against a settled definition) |
| **Exit** | (i) **a second person gets the same result** on the same day — same counts, per prompt; (ii) **12 of 12** hand-checked prompts now have a SQL truth (0 left "by hand"); (iii) **both baselines restated** under the rule *"correct only if it matches SQL truth"*; (iv) spire's **unwarned wrong** count exists as a number; (v) the drift metric is in the output: **wording-conditioned meanings = 3 of 22** |
| **Measured by** | run the scorer twice, in two sessions, and diff the two outputs (`diff` of two JSON files); count the rows whose `truth` field is not SQL; read the recount |
| **Prompts expected to fix** | **0 of 72** — this step changes the **measurement**, not the answer. *Grade: measured.* Expected visible effect: the correct count **may go down** — 2 of the 11 hand-checked in the prototype's 43 already moved to SQL counts (`99 #20 → 747`, `100 #8 → 294`) and a hand-checked answer that was wrong is a wrong answer. **Both outcomes are written down.** |
| **Rollback** | the scorer is a new file beside the old one; the old scorecard is not overwritten |
| **Budget** | 2–3 days |
| **Gate to step 1** | the 19+3 prompts have SQL; → the baselines are stated as **compliant** (whatever the number is) |

---

## 6. Step 1 — the engine runs for Payables, behind a flag, against Oracle

| Line | Content |
|---|---|
| **Change** | the five layers (§9.1): L1 schema generated from the catalogue, L2 vocabulary (the signed meanings), L3 the path graph, L4 operators, L5 metrics — and `engine.py` **unchanged** in shape (353 lines, no prompt text). Oracle filtering, **at most one condition per field** (§8.4), **every condition re-applied to the rows returned** (§9.7). **No stored copy**; a question may read all the rows it needs without keeping them, under a time limit; a partial answer **gives no total** (§8.11). Behind a flag — spire's own path still answers by default |
| **Entry** | 0b exit met; the 19+3 prompts have SQL; the catalogue and path graph are generated for the Payables records; the flag exists and defaults **off** |
| **Exit** | (i) **≥ 43 of 72 correct** under the *matches SQL* rule (0b's restated baseline); (ii) **reading time measured for every prompt**; (iii) any prompt that hits the time limit returns *partial, no total* — verified **0 totals over a capped read**; (iv) the flag is off in the default run — verified by a run with the flag off giving the P0 numbers unchanged; (v) **0 prompt-shaped rules in the engine**: `engine.py` has no prompt text and **0** `prompt → query` entries (§8.6) |
| **Measured by** | the scorer from 0b, run on the same 72 on dev37; the per-prompt reading-time field; `grep` of the engine for prompt text and a diff of its line count against 353; a flag-off run compared to P0 |
| **Prompts expected to fix** | **≥ 43 of 72** — *grade: measured* on the prototype (which answered from a full local copy). The risk that pulls it down: **Oracle filtering**. One prompt is already known to need 42,051 of 49,173 invoices — 85 pages — and cannot be reduced by a filter (§8.11). If it comes in at 43 the step passes; if it comes in lower, the shortfall is a named prompt with a named cause, not an average |
| **Rollback** | the flag — off restores spire's own path exactly; verified by the flag-off run matching P0 |
| **Budget** | ~1–2 windows |
| **Notes** | **The 43 is the bar, not the ceiling.** Arithmetic on the refusals gives **52–56** (§8.1); the target is **60**. But the 43 is the only number anybody has actually produced. |

---

## 7. Step 2 — shadow mode, log only

| Line | Content |
|---|---|
| **Change** | both paths answer every question; **only spire's answer is shown**; every disagreement is written to a log with both answers and the SQL truth where one exists |
| **Entry** | step 1 exit met; the flag can run both paths in one process |
| **Exit** | (i) the log has an entry for every prompt where the two differ; (ii) **every entry is settled** — by a SQL count, or by a named person's decision written beside it; (iii) **0 entries left as "unclear"**; (iv) the settled set is written out as the **per-record test list** for step 3 |
| **Measured by** | count the log rows; count the rows whose `settled_by` field is empty (must be **0**); the settled list is a file that step 3 reads |
| **Prompts expected to fix** | **0 of 72** — nothing is shown from the engine. *Grade: measured.* What is gained: the disagreements become decisions instead of opinions, and the per-record test list exists |
| **Rollback** | the mode is a flag; shadow writes only to the log |
| **Budget** | 1 window |

---

## 8. Step 3 — one record is turned on; that record's old rules are retired

| Line | Content |
|---|---|
| **Change** | **one record** — the Payables invoice record — moves to the engine. That record's old hand-written rules **are removed** (the 1.1 MB rule book goes **per record**, never in one step) |
| **Entry** | step 2 exit met; the settled list covers that record; the 410-prompt regression set is runnable against both paths |
| **Exit** | (i) **no correct answer lost** on that record — the settled list is the test; (ii) **unwarned wrong ≤ spire's count on that record** (§8.10) — the gate that stops a worse answer from shipping; (iii) the record's old rules are **deleted, not commented out**; (iv) the 410-set gives **no answer that was correct now wrong**; (v) a prompt the engine refuses **names the declaration to add** (§8.6) |
| **Measured by** | the settled list, run both ways; the unwarned count before and after on that record; `git grep` for the retired rule files (expected **0 hits**); the 410-set run |
| **Prompts expected to fix** | **per record** — on the Payables set (Set 99, 33 prompts: 18 answered, 15 refused today) the expectation is the **family A/B refusals on that record** turning into answers — *grade: arithmetic* on §8.1, to be replaced by the measured number when the run exists. **No target number is claimed for this step** |
| **Rollback** | the flag is turned back on for that record — but **only if** the old rules were restored from git, so the rollback is **two** commands and is rehearsed before the switch |
| **Budget** | per record |

---

## 9. Step 4 — the next record; access rights before real users

| Line | Content |
|---|---|
| **Change** | the next record takes the same route; **access rights are settled before any real user is served** |
| **Entry** | step 3 exit met, and the step-3 rollback was rehearsed at least once |
| **Exit** | the same five tests as step 3, on the new record; a written access-rights decision (who may see which rows) exists **before** the first real-user run |
| **Measured by** | the same commands as step 3 |
| **Prompts expected to fix** | **the same profile as step 3** — *grade: arithmetic* |
| **Budget** | per record |

---

## 10. The impact ledger — before and after, one row per step (checkpoint 4)

Every row is **the same measurement, the same pod, the same day**, taken before
the step and again after it. Nothing in this table is an estimate.

| Step | Correct (of 72) before → after | Unwarned wrong before → after | Refusals before → after | Tokens/prompt before → after | Reading time | Drift: wording-conditioned meanings |
|---|---|---|---|---|---|---|
| **P0 baseline** | 22 → — | *needs 0b* | 31 → — | 85,849 → — | — | 3 of 22 |
| **0a** | 22 → **22** | — | 31 → 31 | — | — | **3 of 22 in `wording.yaml`, 0 in `definitions.yaml`** |
| **0b** | 22 → *restated* | *measured for the first time* | 31 → 31 | — | — | 0 in `definitions.yaml` |
| **1** | *restated* → **≥ 43** | *restated* → *measured* | 31 → **falling** | 85,849 → **to be recorded** | **recorded per prompt** | 0 in the meaning list |
| **2** | unchanged | unchanged | unchanged | — | — | unchanged |
| **3** (Payables) | *measured on the record* | **≤ spire on that record** | on that record | — | — | unchanged |
| **4** | same tests | same tests | — | — | — | unchanged |

**What "impact on spire" means in one sentence:** a question that goes to spire
today gets **22 right out of 72**; after step 1 the same 72 must give **43 or
more**, and after step 3 the record that is switched on must give **no fewer
right answers and no more unwarned wrong answers than it gives today**.

---

## 11. Expected vs actual — the comparison (checkpoint 7)

**The rule: the expected answer is written down before the run, not after.** A
supporting file per run: `docs/design/runs/<step>_<date>/expected.md` and
`actual.json`.

**The sheet has five columns:**

| Column | Written | Contents |
|---|---|---|
| **Expected** | **before** the run | the SQL truth (a count, a value, or `needs-SQL`) and the verdict we expect, e.g. `99 #17 → 42,051 rows, correct` |
| **Actual** | after the run | the verdict the scorer gives and the number it returns |
| **Match** | after | yes / no |
| **Cause** | only when it does not match | one of: missing declaration · wrong meaning · wording not recognised · engine defect · Oracle refused the filter · time limit hit |
| **Class** | after | engine / declaration / meaning / wording — which one owns the fix |

**The comparison rules**

| Rule | Why |
|---|---|
| a prompt with **no SQL truth** cannot be scored and is not counted | §8.9 |
| a **cached** answer never counts as correct | §8.7 |
| an answer that **hits the time limit** is not correct, even if it looks right | §8.11 |
| **every difference has a cause and a class** — no row is left as "different" | a difference without a cause is a defect not yet found |
| **the pre-written expectation is never edited after the run** | otherwise the test proves nothing |
| a difference whose class is **wording** is a finding against §8.12 | it means a phrase got into the meaning list |

**Today's worked example (already measured):** `99 #17` — expected on the pod:
**42,051** invoices (measured). `99 #20` — expected **747** (SQL). `100 #8` —
expected **294** (SQL). Those three must match, or the run fails on that prompt
whatever the total says.

---

## 12. The quality measures — seven, fixed (checkpoint 6)

These do not change between steps. Every run reports **all seven**, with the
number and the date.

| # | Measure | How it is computed | Target |
|---:|---|---|---|
| 1 | **Correct** | verdict = correct **and** matches SQL truth | **≥ 43** (step 1), **60 target** |
| 2 | **Unwarned wrong** | not right **and** carries no notice | **measured, reported, falling**; ≤ spire per record at step 3 |
| 3 | **Right refusal** | refused, and the refusal names the declaration to add | every remaining refusal classified |
| 4 | **Honest partial** | hits the limit / reads a bounded slice **and says so**, with **no total** | **0 totals over a capped read** |
| 5 | **Stable** | the same question, 3 cold runs, the same answer | **13 BIP × 3 = 13/13** |
| 6 | **Cheap** | tokens per prompt, reading time per prompt | recorded each run; no target until step 1 gives the first real number |
| 7 | **Explainable** | a correct answer can show the declaration path that produced it | every correct answer |

**Why these seven.** #1 alone is not enough — it was "40 answered" that hid 22.
#2 is the measure that says the system is **quietly wrong**, and it is the one
spire has never reported. #3 keeps the refusals honest instead of counted as
failures. #4 is the rule against a total over a capped read. #5 says the answer
is not luck. #6 and #7 are the cost and the how.

**The comparable-measure rule:** spire's "today 4 wrong" and the engine's "7–9
unwarned wrong" are **not** the same measure (§8.10). Until 0b recounts spire by
the unwarned rule, only #1 is comparable between the two paths.

---

## 13. How many prompts are fixed — the estimate and its basis (checkpoint 5)

Never a number without its grade. Three grades exist and they are not mixed:

| Grade | Meaning |
|---|---|
| **measured** | a run on dev37 produced this number |
| **arithmetic** | added up from the refusal families in §8.1 — a bound, not a result |
| **target** | what we are aiming at; not evidence |

| Step | Prompts fixed | Grade | Basis |
|---|---:|---|---|
| 0a | **0** | measured | spire does not read the meanings until step 1 |
| 0b | **0** | measured | it changes the measurement; the count may move **down**, and that is recorded |
| **1** | **≥ 43 of 72** | **measured** on the prototype | the prototype's own 43 (32 SQL-backed, 11 hand); **the risk is Oracle filtering** — one prompt needs 42,051 rows and cannot be filtered |
| 1 | **52–56** | arithmetic | 22 correct today + 26–30 family A/B/C/D + 4 silent drops (§8.1) |
| 1 | **60** | **target** | the sponsor's bar; not a prediction |
| **2** | **0** | measured | logs only |
| **3** | **per record** — the family A/B refusals on that record | arithmetic | Set 99 (Payables): 33 prompts, 18 answered / 15 refused today. No total is claimed before the run |
| **4** | same profile as step 3 | arithmetic | same tests |

**What would make the fix *not* a fix** (stated in advance, so it cannot be
argued later): a prompt that moves from *refused* to *answered wrongly* is
**worse than refused** — that is the family-F failure, and the unwarned-wrong
measure in §12 #2 is the guard.

---

## 14. The drift monitor — does the goal hold after each step

The invariant (§8.6): **the engine carries no rule for any prompt; capability
grows by declarations, never by code.**

| Metric | Today | Rule |
|---|---:|---|
| Wording-conditioned meanings | **3 of 22** | **may not increase**; they live in `wording.yaml` (§8.12) |
| Prompt-shaped rules in the engine | **0** | **must stay 0** |
| `engine.py` line count | **353** | growth must be explained in review — a new operator is 5–15 lines; a prompt rule is rejected |
| Declarations per new capability | **1** (a record, a field, a meaning) | **must stay 1** — a capability that needs 7 edits is the old problem back |
| Records from declarations | **16 records / 15 links** | grows |
| Hand-written rule-book size in spire | **1.1 MB, 143 files** | **falls, per record retired** (step 3) |
| Meanings per record | 22 / 16 = **1.4** | watch the rate: it should follow **concepts**, not prompts |
| `prompt → query` examples in the engine | **0** | **must stay 0** — this is the thing the invariant rejects |

**The one to watch is the first row.** The meaning list is the only hand-written
text allowed to grow, so it is the only place drift can hide. Reported at every
step, by counting the lines that fail the acceptance test.

---

## 15. Sign-off and stop rules

| Who | Signs |
|---|---|
| **Sponsor / SME** | the 19 meanings, the 3 wording rules, the 3 contradiction decisions (§8.8), the metric definitions, the access-rights decision |
| **Owner of the step** | the exit number, and that the measurement was taken on the stated pod and day |
| **Second person** | in 0b, that they get **the same result** |

**Stop rules — a step does not proceed when:**

1. its **exit number is missing** or taken on a different pod or day;
2. a difference in §11 has **no cause and no class**;
3. the **unwarned wrong count goes up**;
4. a **wording-conditioned meaning** appears in `definitions.yaml`;
5. a **prompt-shaped rule** appears in the engine;
6. the **flag-off run** does not reproduce the P0 numbers.

**What this plan does not promise.** It does not promise **60 of 72**: that is a
target. It does not promise the prototype's **43** will survive Oracle filtering
unchanged: that is the thing step 1 is testing. And it does not promise the
count goes up in 0b — 0b makes the count **honest**; if it falls, the fall is
the result.

---

## 16. Where the files are

| File | Role |
|---|---|
| `/home/bhagavan/aura/new-spire/docs/design/FIX_PLAN_FRAMEWORK.md` | what and why; §8.12 the drift control; §12 the phases |
| **`/home/bhagavan/aura/new-spire/docs/design/DELIVERY_PLAN.md`** | **this document** |
| `/home/bhagavan/aura/new-spire/docs/design/CROSS_REVIEW_AND_ADOPTION.md` | what the review changed |
| `/home/bhagavan/aura/new-spire/docs/design/ANALOGY_AND_ROOT_CAUSE.md` | the root cause in plain language |
| `/home/bhagavan/aura/new-spire/docs/design/PROBE_HOLISTIC_QUERIES.md` | the 24-prompt probe |
| `/home/bhagavan/aura/new-spire/scripts/probe_holistic_queries.py` | re-runnable probe |
| `/home/bhagavan/aura/new-spire/runsql.sh` | SQL on the pod (BI Publisher SQL_Runner) |
| `/home/bhagavan/aura/spire/docs/fusion_applications/gaps/` | the copies in spire |
| `/home/bhagavan/aura/spire/docs/design/anthropic-report/prototype/` | the prototype: `engine.py`, `ask.py`, `model.yaml`, `definitions.yaml`, `judge.py` |
