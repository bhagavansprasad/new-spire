# HANDOFF — Window `29_Meanings-BaselineAndDecisions`

**Window name:** `29_Meanings-BaselineAndDecisions` (D-10: two digits, underscore,
Cap-Hyphen-Descriptive).
**For:** the next window, resuming the holistic fix of spire.
**From:** the window that merged revision 5, added the drift control (§8.12) and
wrote the delivery plan (2026-12-31).
**Master at window open:** new-spire `29bb860` (PR #8) · spire `0584937` (PR #465).
**Branches to create off `master`:** spire `Holistic-Step0aMeanings` · new-spire
`Docs-Step0aMeanings` (D-10: `{Area}-{Descriptive}`, capitalised, hyphenated).
**Read first, in this order:**

1. `docs/design/FIX_PLAN_FRAMEWORK.md` — **§0** (one paragraph), **§8.12** (the
   drift control, new), **§12** (the phases and the definition of done)
2. `docs/design/DELIVERY_PLAN.md` — **§2** (the frozen baseline), **§4** (step
   0a), **§10** (the impact ledger), **§11** (expected vs actual)
3. `docs/design/CROSS_REVIEW_AND_ADOPTION.md` — **§5.1** (the drift control)

---

## Scope — the four questions every window answers

**What are we going to do from the next window onwards?**
Deliver the holistic fix over **seven windows, 29 to 35 — one step each**: 0a
meanings signed → 0b repeatable scoring + the 12 missing SQL checks → 1 the
engine behind a flag, filtered at Oracle → 2 shadow mode, log only → 3 one record
switched on → 4 the next record. **One window = one branch per repo = one PR per
repo, merged by the window that raises it.** Nothing is carried across the merge
as an open PR.

**What have we already finished?**
The design and its review are **merged**. new-spire `master` `29bb860` (PR #8),
spire `master` `0584937` (PR #465): `FIX_PLAN_FRAMEWORK.md` revision 5 + **§8.12
the drift control**; `CROSS_REVIEW_AND_ADOPTION.md` §5.1; `DELIVERY_PLAN.md` (the
seven checkpoints); this handoff; and in spire the independent report and
prototype under `docs/design/anthropic-report/`.

**What are we going to do?**
**Step 0a only** — (1) write the P0 frozen baseline file; (2) split the meaning
file into `definitions.yaml` (19 business meanings) and `wording.yaml` (3 wording
rules) per §8.12; (3) prepare the sponsor's one-page decision sheet for the three
contradictions (§8.8); (4) apply the acceptance test of §8.12 rule 2 to every
line.

**What is our focus?**
**The meanings, signed** — not a refusal fixed, not a rule for a prompt, not a
parser pattern. **Nothing under `src/` of spire changes in this window.**

---

## 0. How to use this file

This is the resume point. It is not a replacement for the documents above. It
records:

- what this window changed and where it is merged;
- what the next window is supposed to do **first** (0a), and its entry/exit;
- the numbers that must not be re-derived or quietly changed;
- the traps that have already cost a review round.

---

## 1. What this window did

| Change | Where | State |
|---|---|---|
| **§8.12 — the drift control**: the meaning list was found to contain **3 prompt rules in disguise** (of 22). Rules: split `definitions.yaml` (column + value/operator) from `wording.yaml` (phrases); reject any line about *how the question is phrased* or *what was asked*; report **wording-conditioned meanings = 3 of 22, may not increase**; a number the user gave is an **identifier form**, not a phrase | `FIX_PLAN_FRAMEWORK.md` §8.12, §12 DoD row | merged |
| **The delivery plan** — the seven checkpoints answered: steps, entry/exit, how measured, before/after ledger, prompt estimates graded measured/arithmetic/target, seven quality measures, expected-vs-actual | `DELIVERY_PLAN.md` (new, 16 sections) | merged |
| **The drift control carried into the cross-review** | `CROSS_REVIEW_AND_ADOPTION.md` §5.1 | merged |
| **Spire copies synced** (gaps folder) and the **independent report committed** | `/home/bhagavan/aura/spire/docs/fusion_applications/gaps/` and `docs/design/anthropic-report/` | merged (spire PR) |

---

## 2. The next action: **step 0a** — the meanings are signed

**Entry (all four must be true):**

- the P0 baseline is written to `docs/design/baselines/baseline_2026-12-31_pod-dev37.json`
  (**not written yet** — that is the first task of the next window);
- the sponsor and one SME are available;
- the three contradictions of §8.8 are on one page for a decision.

**The work, in order:**

1. **Write the frozen baseline (P0).** One file, per prompt: id, text, spire's
   answer, verdict, SQL truth or `needs-SQL`, **unwarned wrong** yes/no, tokens,
   reading time, stable-across-3-runs. Values already measured are in
   `DELIVERY_PLAN.md` §2 — copy them in and **do not recompute**.
2. **Split the meaning file in two.** `definitions.yaml` (19 lines: a column and
   a value or operator) and `wording.yaml` (the 3: #21 check/cheque pattern, #12
   monthly trend, #8 cancelled-unless-asked-for). #13's *"more than 30 days"*
   gets a signed value or is removed.
3. **Prepare the sponsor's decision sheet** for the three contradictions
   (§8.8) — one page, plain language, no jargon:
   - **"Not required"** is used as both *approved* and *not yet entered
     approval* — the same invoices, two answers. (`Not required` 42,693;
     **42,043 non-cancelled**.)
   - **"Required"** (4,943) is left out of *not yet entered*; *awaiting
     approval* names `Initiated` only (**40**, against 4,943).
   - **"Outstanding"** counts supplier credits and zero-remaining invoices as
     money owed: 9,689 = **9,618 owed** + 28 credits + 27 zero + 16 no
     installment.
4. **Apply the acceptance test** to every signed line (§8.12 rule 2). A line
   containing *"when … is asked"*, *"unless … asked for"* or a *followed-by
   pattern* fails `definitions.yaml`.
5. **If a decision differs from the SQL: change the SQL and rescore** — the SQL
   is a reference, not the definition of the business.

**Exit (the gate to 0b):** 19 lines signed · 3 wording rules signed separately ·
**0** wording-conditioned lines in `definitions.yaml` · 3 decisions signed with
names · affected prompts rescored where a decision differed from the SQL.

**Do not do in 0a:** fix a refusal, add a rule for a prompt, or write a parser
pattern. The meaning list is the only hand-written text allowed to grow, and
§8.12 now says how it may grow.

---

## 3. Numbers that must not move without a measurement

| Fact | Value | Where |
|---|---:|---|
| Prompts correct today | **22 of 72 (31%)** | §5.1a |
| Prompts answered | 40 of 72 | §5.1 |
| Refusals by family | A 14 · B 10 · C 3 · D 3 · E 1 | §5.2 |
| Wrong, no warning | **4** (closed-score only — **not** comparable) | §5.1b, §8.10 |
| Tokens per prompt | 85,849 (prototype 5,900) | §5.6 |
| Invoices on the pod | **49,173** | §8.8 |
| All 9 `ApprovalStatus` values | sum to **49,173** ✓ (verified this window) | §8.8 |
| `Not required` non-cancelled | **42,043** | §8.8 |
| Prototype: 43 correct | 32 SQL-backed, 11 hand-checked | §8.9 |
| SQL still missing | **9** prompts + **3** of spire's hand-checked | §8.9 |
| Meanings | 22 total · **3 wording-conditioned** | §8.12 |
| Prototype engine | **353 lines**, no prompt text | §8.6 |
| Prototype records | **16 records, 15 links** | §17 |
| Step 1 bar / arithmetic / target | **≥ 43** / 52–56 / **60** | §12 |

---

## 4. Traps already paid for — do not repeat

| Trap | What it cost |
|---|---|
| Counting **answered** as correct | 40 answered was reported as progress; the true number was 22 |
| Counting **rows** from the probe and calling them answers | 10 of 13 differed from SQL (§8.4a) |
| Quoting `ApprovalStatus` as "4 values" | a wrong list blocks valid questions; there are **9** |
| Saying "60–66" | the arithmetic gives **52–56**; 60 is a target |
| Believing `;` composes on the **same field** | every two-sided date range returns the second condition alone |
| `1,849` for `ReconciledFlag=false` | it includes 70 voided; non-cancelled is **1,779** |
| Treating **cached** answers as correct | they are counted outside correctness |
| Letting a phrase into the meaning list | the drift vector; §8.12 rule 2 is the test |
| "The reviewer agrees" as evidence | every claim is re-measured on dev37 |

---

## 5. The invariants that must survive the next window too

> **The engine carries no rule for any prompt. Capability grows by
> declarations, never by code.** … **The only hand-written text allowed to grow
> is the meaning list — and it is the one thing an SME signs.** — §8.6
>
> **A meaning is not a phrase.** — §8.12

**Reject in review:** any `prompt → query` table compiled into the engine, any
per-prompt regex, any wording condition inside `definitions.yaml`.

---

## 6. Open items this window did not do

| Item | Owner | Blocked by |
|---|---|---|
| **P0 baseline file written** | next window, first task | nothing |
| **9 missing SQL checks** (`99 #19, #24, #25, #26, #27, #30, #33`; `100 #12, #15`) + **3** for spire's hand-checked answers | next window (0b) | 0a's signed meanings |
| **Spire recounted by the unwarned rule** (§8.10) | next window (0b) | 0a |
| **Dry run of the catalogue → L1/L3 generator** for the Payables records | step 1 | 0b |
| Access-rights decision for real users | step 4 | step 3 |
| **Unrelated dirty files left untouched in spire** | not committed | `pyproject.toml` (`# show_all = true` commented out) and `docs/fusion_applications/metrics/prompt_telemetry.jsonl` (1,064 added lines) — **not part of this work** |

---

## 7. The window plan — one step, one branch, one PR (2026-12-31)

**Rule (WORKING_STYLE, Branching and merging):** the window that raises a PR
**merges** it. No open PR is handed over. After a merge the next window starts a
**new branch off `master`** — never a continuation of the merged branch. Each PR
is raised with `gh pr create --base master --head <branch>` and merged with
`gh pr merge <num> --merge`, then `git checkout master && git pull --ff-only`.

| Window | Step | spire branch | new-spire branch | Exit gate (the number that allows the next window) |
|---|---|---|---|---|
| **29** | **0a** | `Holistic-Step0aMeanings` | `Docs-Step0aMeanings` | 19 + 3 lines signed · **0** wording lines in `definitions.yaml` · 3 decisions signed with names · P0 baseline file written |
| **30** | **0b** | `Holistic-Step0bScoring` | `Docs-Step0bScoring` | a **second person gets the same result** · **12** SQL checks written (9 + 3) · both baselines restated under *matches SQL* · spire recounted by the unwarned rule · drift metric reported (3 of 22) |
| **31** (32 if it needs two) | **1** | `Holistic-EngineAtOracle` | `Docs-Step1Engine` | **≥ 43 of 72** under *matches SQL* · reading time per prompt · flag **off** reproduces P0 · **0** prompt-shaped rules in the engine |
| **33** | **2** | `Holistic-ShadowMode` | `Docs-Step2Shadow` | every disagreement settled by SQL or a person · **0** rows with an empty `settled_by` · the settled set is the step-3 test list |
| **34** | **3** | `Holistic-TurnOnOneRecord` | `Docs-Step3OneRecord` | no correct answer lost on that record · **unwarned wrong ≤ spire on that record** · old rules deleted (`git grep` = 0) · 410-set no answer correct→wrong |
| **35** | **4** | `Holistic-NextRecord` | `Docs-Step4NextRecord` | the same five tests on the next record · access-rights decision written **before** the first real-user run |

**If a step needs two windows** (step 1 is the likely one): each window is still
its own branch and its own PR off `master`; the second window continues the
**same step**, not a new one, and the exit gate is the step's gate.

**The two repos move together in every window.** The declarations and the engine
are **spire**; the plan, the ledger and the handoff are **new-spire**, with a byte
copy in spire `docs/fusion_applications/gaps/`. A window is not closed until both
PRs are merged and the copies are `cmp`-identical.

**Where step 0a writes** (decided now, so the next window does not guess):

| Artefact | Path |
|---|---|
| The P0 frozen baseline | `/home/bhagavan/aura/new-spire/docs/design/baselines/baseline_2026-12-31_pod-dev37.json` |
| `definitions.yaml` — **19** business meanings | `/home/bhagavan/aura/spire/docs/design/holistic/definitions.yaml` |
| `wording.yaml` — **3** wording rules | `/home/bhagavan/aura/spire/docs/design/holistic/wording.yaml` |
| The sponsor's decision sheet (3 contradictions) | `/home/bhagavan/aura/spire/docs/design/holistic/MEANING_DECISIONS.md` |

The prototype's files under `docs/design/anthropic-report/prototype/` are the
**reference** — read them, do not edit them.

---

## 8. The text to paste into the next window

```
Resume the holistic fix — step 0a. Window 29_Meanings-BaselineAndDecisions.
Master is new-spire 29bb860 and spire 0584937. New branches off master:
spire Holistic-Step0aMeanings, new-spire Docs-Step0aMeanings.

## Step 0 — play back this brief, then STOP
Before running any command, creating any branch, or editing any file, print a
short brief to chat covering: (a) the window name and the two branch names;
(b) what this window will produce — the P0 baseline file, definitions.yaml,
wording.yaml, MEANING_DECISIONS.md; (c) the route — branch → push → PR → merge,
in BOTH repos, merged by this window; (d) the open items it inherits and will
not fix; (e) anything in this brief it cannot verify or disagrees with.
Then STOP and wait for my go-ahead.

## Read in this order
1. docs/design/HANDOFF_2026-12-31_window29.md   (new-spire)
2. docs/design/DELIVERY_PLAN.md  — §2 P0 baseline, §4 step 0a, §10 ledger, §11 expected vs actual
3. docs/design/FIX_PLAN_FRAMEWORK.md — §8.8 the 3 contradictions, §8.12 the drift control
4. docs/design/CROSS_REVIEW_AND_ADOPTION.md — §5.1

## What this window does — 0a only
1. Write the P0 frozen baseline to docs/design/baselines/baseline_2026-12-31_pod-dev37.json.
   Copy the values from DELIVERY_PLAN.md §2 — do NOT recompute them.
2. Split the meaning list, per §8.12: docs/design/holistic/definitions.yaml
   (19 business meanings: a column + a value or operator) and
   docs/design/holistic/wording.yaml (3 wording rules: #21 check/cheque,
   #12 monthly trend, #8 cancelled-unless-asked-for). #13's "more than 30 days"
   gets a signed value or is removed.
3. Write docs/design/holistic/MEANING_DECISIONS.md — the sponsor's one-page
   decision sheet for the three contradictions (§8.8), plain language, with a
   signature line each: (i) "Not required" is both approved and not-yet-entered
   (42,693; 42,043 non-cancelled); (ii) "Required" 4,943 is left out of
   not-yet-entered, while awaiting-approval names Initiated only (40);
   (iii) "outstanding" counts credits and zero-remaining rows as owed
   (9,689 = 9,618 owed + 28 credits + 27 zero + 16 no installment).
4. Run the acceptance test of §8.12 rule 2 over definitions.yaml — the count of
   lines that mention how the question is phrased MUST be 0.

## Focus — and what is NOT this window
No refusal fixed. No rule for a prompt. No parser pattern. Nothing under src/ of
spire changes. The meaning list is the only hand-written text that may grow, and
§8.12 says how.

## Environment facts, already measured — do not re-litigate
invoices total 49,173; the 9 ApprovalStatus values sum to 49,173; Not required
42,693 (42,043 non-cancelled), Required 4,943, Workflow approved 1,356,
Manually approved 122, Initiated 40, Resubmit 8, Rejected 6, Stopped 4, Held 1.

## Save
Orchestrate *two* PRs (spire + new-spire), merge both, sync the gaps copies
(cmp identical), update this handoff for window 30 with the Scope block and a
paste-able text, and report in D-6 table shape.
```

---

## 9. The one-line resume (if the block above is lost)

> Read `docs/design/HANDOFF_2026-12-31_window29.md` in new-spire. Window 29:
> step 0a — the P0 baseline, the split meaning file, the sponsor's decision
> sheet. Stop when the decision sheet is ready for my signature.
