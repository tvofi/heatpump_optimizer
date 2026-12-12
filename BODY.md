# R11-RCA-CLASS-OPEN-AXIS-D12: a D12 matrix written in prose is never joined to the set it claims

Seat: round-11 root-cause, beside the fixes, no production code. Measured 2026-12-12 at
`origin/main` b6d33394, 16:50Z. Trigger: the 16:28Z bottleneck alarm, three `class-open: axis …
unenumerated` blocks on #4222, #4251 and #4252. Probes: `dev/audit/rca/r11-class-open-axis/`.

## The instances

| PR | blocked head | verdict | axis, example | the set the body used | the set the tree holds |
|---|---|---|---|---|---|
| #4222 | 2e068d4f, then 89f1a265 | `verdict/4222` 7509a49e, af53ae46 | shipped-language, `da.json:comfort_band_contradiction` | claim: "every shipped language (en, sv, de, da, fi, nb)"; predicate `_sp_bare_templates`: `n in ("sv.json", "de.json")` | `translations/*.json`, six since e55c16a2c7 (2026-12-09) |
| #4251 | 38c1f10d | `verdict/4251` 98e3c0b1 | d12, row 11 two zones with the lower-floor sensor absent | body row 11: "two zones with a lower-floor thermometer" | carried `dev/audit/intake/4239/TRIAGE.md` row 11: "not mapped, two zones (lower-floor sensor absent)" |
| #4252 | bbcb35e0 | `verdict/4252` 284c168a | d12, two zones, no lower sensor, heat energy counter span | zones x lower sensor x indoor x floor return x house heat meter x interval | the carry writes `_last_house_sample`; `_async_learn_heat_span` reads it as the span's anchor |

Each blocked row is already a cell of a rule in the tree:
`python3 -I tools/audit/enumerate.py d12-cells --pairs --repo .` prints `level language=da`,
`pair CONF_LOWER_FLOOR_TEMP_ENTITY=absent & two_zone_mode=on` and `level
CONF_HEAT_ENERGY_ENTITY=present` (22343 lines, 0.86 s). The #4222 body cites that command as its
matrix's rule (body line 108), and its rows are still chosen by hand.

## Cause

**The matrix's row set is prose, and no step joins it to the set the claim quantifies over.**
Three shapes, one per instance:

1. **The claim's set and the predicate's set are two texts** (#4222). The body names six
   languages; the check filters a two-name literal written before da, fi and nb shipped. Nothing
   compares them. Both blocks are this one literal, and the head moved between them only by main
   merges and closure re-records (`review_carry.py 2e068d4f 89f1a265`: FRESH-REVIEW on a
   hand-resolved merge, 383bde3af). So round 4 re-measured an unrepaired block.
2. **A carried row is restated, not copied** (#4251). The fixer received row 11 as a cell and
   wrote a different cell under the same number. A row compared by number passes; compared by
   cell, it fails.
3. **Reach is traced on the inputs only** (#4252). `designer.md` step 5 traces a reused function
   "to its tail (every state it reads)"; nothing traces the readers of the state the diff writes.
   `git grep -n "_last_house_sample\b" bbcb35e0 -- custom_components` prints 6 lines, one of them
   the heat span (coordinator.py:1222).

### What the brief's candidate would have caught

The brief proposes a prepr check that lists the D12 axes and translation files a diff reaches and
refuses a body that does not name each. Prototyped as `d12_reach.py`, run at each blocked head
against the body its reviewer read:

| reach rule | #4222 | #4251 | #4252 | axes reached |
|---|---|---|---|---|
| token in the enclosing def, or the whole module for a non-def hunk | `language` named: pass | lower-floor axis named: pass | heat-energy axis reached, `UNNAMED` among 23 | 29 / 27 / 26 of 81 |
| token in the enclosing def, or the hunk line itself | `language` named: pass | named: pass | heat-energy axis not reached | 2 / 14 / 14 of 81 |

**It catches 0 of 3** under the tight rule. Under the coarse rule it flags #4252's axis
beside 22 others. The axis was named in #4222 and #4251; the defect is a level (da) and a pair
(lower absent x two zones), which a naming check does not read.

## Process state: (c)

The process existed and was followed. Every body carries a D12 matrix (`fixer.md` step 17's
bullet). #4222 and #4252 each name a rule (`fixer.md` step 8, the R11-RCA-3729-OPEN-AXIS clause).
Each reviewer blocked the axis once (`fix-review.md` step 6). Their **unit** is wrong:

- Step 17 asks for a matrix "over the axes it reaches". No rule defines reach, and the matrix is
  checked as text, not joined to `d12-cells`. The join exists: `enumerate.py d12-cells --ledger`
  prints each cell beside its asserting test or `not run`. Only `D12.md` (the finder) names it;
  `fixer.md`, `designer.md`, `fix-review.md` and `prepr.sh` do not. Run with #4251's row 11 as
  the body wrote it, as cell `pair CONF_LOWER_FLOOR_TEMP_ENTITY=present & two_zone_mode=on`,
  it prints:
  `pair CONF_LOWER_FLOOR_TEMP_ENTITY=absent & two_zone_mode=on	not run`.
- Step 8 asks that each quantified set be a rule's output. #4222's body met that for the claim and
  not for the predicate. No step requires the predicate to read the claim's set.
- Reach is traced on inputs only (`designer.md` step 5).

Not the cause: P797 (`dev/programme/triage/r11-fold-in.md`, ACCEPT on 2026-12-10). Its policy
half landed in d701547919; `fixer.md` step 5 now tells fixers to answer "each line [prepr] prints
from the D12 matrix check". The instrument half did not land:

- `git grep -n -i d12 origin/main -- tools/pr/prepr.sh` prints nothing.
- The group `R11-INSTR-PREHANDOFF-CHECKS` is absent from `handoff/audit-r11-roster` 0441798b.
- None of the 3 commits of `proto/round-notes` names the interim prototype.

Seven axis blocks have landed since that ACCEPT. The measurement above prices this gap: an
axis-naming check would not have stopped these three.

## How far the class reaches

- **Axis blocks.** `blocks.py --since 2026-12-05 --now 2026-12-12T16:50:21+00:00` (current
  `verdict/*` refs only, a lower bound) prints 294 verdicts, 114 blocked heads, 26 `class-open`,
  **17 axis** (d12 or language), on 15 PRs. Two PRs were blocked twice on one axis: #4222 and
  #4226. Null control: the same command for 2026-11-01..2026-12-04, before the owner's D12
  order, prints 0 axis blocks of 36 `class-open`.
- **Language literals.** `lang_subsets.py .` (bracketed literals of two or more shipped codes,
  missing one; tests, tools, package, www) prints **15** on `origin/main`:
  - **10 test literals** iterating the pre-2026-12-09 list: `tests/card.mjs` 6, `tests/features.py`
    3, `tests/card_browser.mjs` 1. The three card checks read name their set ("every fold string
    has its twin in en, sv and de"), so none read is false as named. They are test-gap residue
    for da, fi and nb, not defects.
  - **5 legitimate**: a superset precondition (`tests/features_model.py:1932`), a per-language map
    (`tests/entities.py` 10947, 11007, 11029) and an unrelated family list
    (`tools/audit/archscore/metrics/family_splits.py:101`).
- **Output-side reach.** It is not enumerable by a syntactic rule. One instance (#4252) in this
  window was read; the other 14 axis blocks were not classified by shape.

## Cost test

Unit: hours of pull-request lead time per programme day. Seat time is excluded, which favours
building nothing.

- **The class:** 17 blocks in 7.70 days. Closed waits sum 169.4 h (13 blocks, median 13.3 h); 4
  open blocks have accrued 33.8 h. That is 203.3 h, **26.4 h/day**. P(recurrence) is the measured
  rate, 2.2 blocks/day, while the D12 order stands.
- **Candidate 0, the brief's naming check:** 0 of 3 caught under the tight rule. It is refused:
  its benefit is 0 h/day on the measured instances, and its standing cost is positive (about
  6 s a prepr and a line per reached axis).
- **Candidate 1, a diff-scoped language-subset line** (`lang_subsets.py --diff
  <base>...<head>`):
  - Detects: at 2e068d4f and 89f1a265 it prints `SUBSET tests/features_surface.py:3220
    missing=da,en,fi,nb`. At the repaired control 61505848 (local, arm 2 reading `n !=
    "en.json"`) it prints 0.
  - Shadow run on the 20 latest merge-verdict heads, each diffed from its own main fork point:
    18 read, 2 merge-of-main heads with no own fork point skipped. **1 line on 18**: #4219's
    superset precondition, a legitimate literal. So it is advisory, not a refusal.
  - Cost: 0.34 s a run, plus about 5 min per line answered at 1 in 18 heads, about 0.3 min a
    head. At the window's 38 reviewed heads a day (294 verdicts in 7.70 days), 0.19 h/day.
  - Benefit: #4222's two blocks, 31.3 h closed plus accrual, **4.1 h/day** over the window.
  - Passes about 20-fold.
- **Candidate 2, the matrix as a cell ledger joined by the existing `--ledger`:**
  - Detects #4251's row as `not run` (above). Control: the ledger row naming the absent cell with
    its test turns that line into the test.
  - Cost: a TSV the fixer already writes in prose, plus 0.86 s a run. A carried or designed matrix
    must name cells by `d12-cells` id, so the intake triage and designer templates change once.
  - Benefit: 1 of the 3 instances read. The share among the other 14 is unmeasured. At 1 in 3 of
    26.4 h/day it is about 8.8 h/day; at 1 in 17, 1.6 h/day. It passes at either bound.
- **Candidate 3, writer-reader tracing** (one clause in `designer.md` step 5 and `fixer.md` step
  17: trace each attribute the diff writes to every reader by `git grep`):
  - Detects #4252's span in a 6-line grep.
  - Cost: about 5 min a D12 PR, at about 2 a day (basis: 15 PRs axis-blocked in 7.70 days, a
    lower bound), 0.17 h/day.
  - Benefit: 1 of 3 read, the same bounds as candidate 2.
  - It passes, but it is a text clause, whose class (`R11-RCA-3729-OPEN-AXIS`) has the shadow
    measure still running. It is proposed, not built.

## Countermeasure (proposed, not built: instruments are frozen mid-round)

Rungs in order:

- **Delete** is not possible: the matrix is the owner's order of 2026-12-04, carried by the round
  note at `proto/round-notes` 5fde75d4.
- **Self-repair** is candidate 2. The join exists, so the change is in where it runs.
- **Narrow** covers candidates 1 and 3: one advisory prepr line and one clause.
- **New refusal:** none. Candidate 1's 1-in-18 shadow line is legitimate, so it prints and does
  not gate.

All three are a round-end proposal. A policy change needs the owner's approving review.

1. **P-R11-D12-CELL-LEDGER** (self-repair, (c): the unit becomes the cell).
   - `fixer.md` step 17's D12 bullet and `designer.md` step 5: the matrix is a `d12-cells` cell
     ledger (cell, source, test).
   - The intake triage and designer notes name carried rows by cell id.
   - `prepr.sh` runs `enumerate.py d12-cells --pairs --ledger <ledger>` and prints each carried
     cell that reads `not run`; the body answers each line.
   - This builds P797's instrument half with a join in place of a naming list.
2. **P-R11-LANG-SUBSET-LINE** (narrow, (c): the predicate's set against the shipped set).
   - `lang_subsets.py --diff` becomes a prepr advisory step.
   - Each `SUBSET` line is answered as a precondition or widened.
3. **P-R11-WRITER-READERS** (narrow, (c): reach traced on the output side).
   - One clause each in `designer.md` step 5 and `fixer.md` step 17.
   - It is proposed for the round-12 shadow, beside R11-RCA-3729-OPEN-AXIS's.

**Shadow measure for all three:** over round 12, run `blocks.py` per day. If axis blocks per day
do not fall below this window's 2.2, withdraw them.

## For the open PRs

These are inputs for the orchestrator's dispatch, not repairs this seat makes:

- **#4222.** Arm 2 reads `n != "en.json"` (verified to print 0 subset lines). The repair is owed
  by the fixer seat. A further review of a head without it re-blocks: `fixer.md`'s "second block
  on one axis" rule routes it to the orchestrator.
- **#4251.** The reviewer states the repair: a test row and a body row; no production change.
- **#4252.** The repair is a heat-counter span row that fails under M10.

## Head

`517ed00b2486724dd411ca797432f8afac842abe`: grammar fix on `ac21fcb4e84c5a162c207cbe9fc7519cde308090` -- `dev/audit/rca/r11-class-open-axis/hunks.py` is now the one reader of the `git diff -U0` hunk-header grammar `\+(\d+)(?:,(\d+))?`, imported by `d12_reach.py` and `lang_subsets.py`. Not merged with main: `git merge-tree --write-tree origin/main HEAD` exits 0 against `origin/main` a794834e32ad205bc95611cf3a17ce553baccaa5 (2026-12-12T20:28Z). The earlier heads: `ac21fcb4` added only this PR's delivery row; the authored record head was `52e65c9b0b426b1d1c228e3c767458fcb8357edf`, cut from b6d3339453a3f6c1506da57cf74d2e717871498e.

Choice: option (a), one shared module, over (b) a `SHARED_GRAMMARS` entry. The two loops parsed the same thing (the head-side start and count of each hunk, keyed by the `+++` path); they differed only in whether a zero-count hunk (a pure deletion) marks the head line beside it, which `d12_reach.py` needs (a deleted line still reaches its enclosing def) and `lang_subsets.py` must not (it reports only written literals). That difference is now `added_lines(diff, mark_deletions)`'s argument, so one reader remains and nothing is registered; `agreement.mjs` is unchanged.

## Mutation proof

n/a: a record and four out-of-lane probes (the fourth, `hunks.py`, the shared hunk reader) under `dev/audit/rca/` (INERT); no production, test or gated instrument code changes. Each probe's detector property is shown in the record: `lang_subsets.py --diff` prints 1 line at #4222's blocked heads and 0 at the repaired control 61505848; `enumerate.py d12-cells --ledger` prints `not run` for #4251's carried cell and the test once the cell is the ledger row; `d12_reach.py --self-test` passes, with its scope arm's null control. `hunks.py`'s self-test plants added, pure-deletion and deleted-file hunks and passes in both `mark_deletions` modes.

## Null control

`blocks.py --since 2026-11-01 --now 2026-12-04T00:00:00+00:00` prints `axis 0` of 36 class-open blocks, before the owner's D12 order; the shadow run of `lang_subsets.py --diff` on the 20 latest merge-verdict heads prints 1 line on 18 read (a legitimate superset precondition). The tree's behaviour is unchanged: `closure.py select` prints `MODE: SCOPED -- 0 script(s) run`; `tests/structure.py` passes; `fold_ledger.py check` prints 0 violations over 188 rca entries.

Grammar fix: the two scripts' outputs are byte-identical before and after the move (`d12_reach.py --self-test`, `d12_reach.py --base <s>~5 --head <s>` and `lang_subsets.py --diff <s>~20...<s> .` on every 40th of the last 400 `origin/main` commits touching `custom_components/` or `www/`, plus `lang_subsets.py .`; `diff before.txt after.txt && echo IDENTICAL` printed IDENTICAL). The comparison can fail: with `d12_reach.py` calling `added_lines(..., mark_deletions=False)` it differs (`REACH CONF_OUTDOOR_TEMP_ENTITY ... via coordinator.py:_update_current_state` becomes `..._run_system_identification`). `origin/main` a794834e alone reads `ci_predict self-test: 0 failed` and `AGREEMENT ok` (unregistered=0), as it did at the measured mains named in the brief.

## Figures

All in the merge tree `git merge-tree --write-tree origin/main HEAD` (head 517ed00b onto `origin/main` a794834e), 2026-12-12T20:28Z, against the same tree at `ac21fcb4`:

- `node tools/policy/agreement.mjs --only discovery`: at `ac21fcb4` `UNREGISTERED "\\+(\\d+)(?:,(\\d+))?"` in the two scripts, `RESULT ... unregistered=1`; at 517ed00b `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok` (grammars shared by two or more files: 37 -> 36).
- CI's step, `python3 -I tools/policy/agreement_py.py --out A.json && node tools/policy/agreement.mjs --py-json A.json`: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`.
- `python3 -I tools/pr/ci_predict.py --self-test`: `5 failed` at `ac21fcb4`, `0 failed` at 517ed00b.
- `python3 -I tools/audit/fold_ledger.py check`: `0 violation(s)`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `closure.py select`: `MODE: SCOPED -- 0 script(s) run, 41 scoped out`. `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

## Red checks

- `governance / wave-script` (run 49001561187, merge sha ba1314c3, head `ac21fcb4`): its agreement step refused the hunk-header grammar written in two files and unregistered. Repaired at 517ed00b (Figures: `AGREEMENT ok` in the merge tree; CI is the authority). Cheaper detector: it exists already, `prepr.sh`'s unconditional agreement lane, `node tools/policy/agreement.mjs` at 0.2 s for the discovery arm; no further detector is owed.
- `INHERITED CLAIMS` (predicted, local only): `python3 tests/env_drift.py --claims-only origin/main` at the branch tree prints `RECORD PR CLAIMS: three-dot touches neither card nor solver fixtures, so both claim lists must be empty`, because the branch tree still holds the claims b6d33394 carried and `origin/main` has since dropped; this PR touches neither claim file three-dot, and in `git merge-tree --write-tree origin/main HEAD` both claim files equal `origin/main`'s blob. Named, not repaired here: `claims-autofix` owns it (`ci-autofix.md`).
- `governance / instrument-self-tests` (same run, `ci_predict self-test: 5 failed`; not in `merge_train.py owed-reds`): the self-test's wave-script plant clones this tree and so read the same extra UNREGISTERED line; it reads `0 failed` at 517ed00b with `ci_predict.py`, its self-test and the five cases unchanged.

## Forward-carry

- The three proposals (P-R11-D12-CELL-LEDGER, P-R11-LANG-SUBSET-LINE, P-R11-WRITER-READERS) are round-end triage input, recorded in `dev/audit/rca/R11-RCA-CLASS-OPEN-AXIS-D12.md` and `bugclasses.json` `_rca`. Carry: dismissed: a proposal under the tooling freeze, landed by round-end triage, not a stage brief
- The 10 pre-2026-12-09 language test literals (`tests/card.mjs` 6, `tests/features.py` 3, `tests/card_browser.mjs` 1) leave da, fi and nb unasserted in those checks. Carry: dismissed: test-gap residue recorded in the RCA's class search for round-end triage; no open group owns those checks

## Friction

- brief: contradiction: the brief asks for a prototype under `r11/proto/`; that path is on no `tests/closure.py` INERT prefix, and an unclassified file fails `tests/entities.py`, so the probes sit under `dev/audit/rca/r11-class-open-axis/` (INERT by `dev/audit/`). Carry: dismissed: placement only, the probes are identical
- brief: contradiction: the brief names git identity `tvofi`; the routine's setup pins `hpo-fixer`, which these commits carry. Carry: dismissed: pending owner confirmation, no effect on content

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

