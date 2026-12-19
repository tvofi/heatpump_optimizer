# R11-FRICTION-CLASS-OPEN: fix reviews blocked `class-open` (#3313)

This is the round-11 round-end friction analysis (card L8), written by the root-cause seat, measured
at `origin/main` `82fd691f54` on 2026-12-19. The method, the windows (A: `v10.0.0..v10.4.10^1`,
B: `v10.4.10..82fd691f54`, 54 release cycles at a mean of 15.2 h) and the kill-criterion read (not met)
are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. The evidence is under
`dev/audit/rca/r11-friction-families/`. The instruments are frozen, so every countermeasure here is
a proposal for triage.

The family is the single key `class-open`. It covers two mechanisms that the
mid-round records analysed separately: `R11-RCA-CLASS-OPEN.md` (a site or a
domain that the fixer's enumeration rule missed) and `R11-RCA-CLASS-OPEN-AXIS-D12.md`
(`class-open: axis <set> unenumerated`).

## 1. The count

- `class-open` is 56 PRs / 70 entries in window A and 8 / 8 in window B
  (`stats-A.txt`, `stats-B.txt`). That is 78 blocks over the round, or 1.44 per release cycle.
- From each block to the next verdict on the same PR, the median is 371.5 min and the mean
  769 min (n 71, `agg.txt`).

The verdict first lines, split by the reason's shape at 2026-12-05 (the day
`fixer.md`/`fix-review.md` began requiring the D12 matrix, `2823e7b802`):

| | to 12-05 (19.8 d) | from 12-05 (14.5 d) |
|---|---|---|
| site or domain (no `axis` word) | 33 (1.67 a day) | 10 (0.69 a day) |
| `axis d12` | 0 | 22 |
| other `axis <set>` (language, readers, buffer, slow lane ...) | 3 | 10 |
| all | 36 | 42 |

Per 100 `merge` verdicts, `class-open` rose from 8.2 (before 12-03) to 16.3 (after).
Over the same period the site-or-domain share fell, and the axis blocks went from
3 to 32.

## 2. Cause

- **Site or domain: unchanged from `R11-RCA-CLASS-OPEN.md`.** `fixer.md` step 8
  requires that an enumeration rule is run. It does not require that the rule's
  universe contain the instances the finding demonstrated. So the rule inherits
  its universe from the shape of what the fixer was handed. The fall from 1.67 to
  0.69 a day came with no change to step 8: `git log -- dev/governance/roles/fixer.md`
  shows no recall clause, and `grep -n -i recall` prints nothing. The likeliest
  source is the 12-05 matrix requirement, which now catches some of the same seams
  under `axis d12`. This is not established, because a seam blocked under the
  axis word cannot be told apart from one the old rule would have missed.
- **Axis: unchanged from `R11-RCA-CLASS-OPEN-AXIS-D12.md`.** Each body carries a
  D12 matrix, which is prose and is never joined to `enumerate.py d12-cells`. A
  predicate's language set is never compared with the claim's set, and reach is
  traced through inputs only. 22 of the 32 axis blocks are `axis d12`. Each one
  is the 12-05 barrier finding a missing row at review instead of at the fixer.

## 3. Process state

- **Site or domain: (c).** Step 8 and `fix-review.md` step 6 exist, and both were
  followed: every blocked body names and runs a rule. The unit is "a rule was
  run", and that does not produce closure.
- **Axis: (c).** The matrix is present in every body, and the reviewer's rule is
  applied. The fixer's matrix is never compared with the set the reviewer reads.
- **Not (d).** No precondition moved. The rise is a new barrier (12-05) that
  reports at review.

## 4. How far the class reaches

The same shape, where a rule is run but its universe is never tested against a
known member, also covers `mutation-vacuous`: there the operator set is the
universe (`R11-FRICTION-MUTATION.md`). `bus.sh`'s `axis_repeat` already refuses a
second block on one axis. `fixer.md` calls such a repeat "a signal about the fix".

## 5. Cost test

The defect's cost per block is at least one more reviewer turn. Its median is
51.0 min, measured on this round's 114 red-family dispatches
(`R11-FRICTION-RED-AT-REVIEW.md` section 2). That is the basis used here, since no
class-open turn was timed. The fixer's repair round is owed in any case and is not
priced. The whole key costs 1.44 × 51.0 = **73 min per release cycle**.

- **A, the recall clause in step 8 (`R11-RCA-CLASS-OPEN.md` A), re-priced on the
  round.**
  - That record expected it to catch 2 of 15 site blocks. Over the round that is
    43 site blocks × 2/15 = 5.7 blocks, × 51 min = 4.9 h, or **5.4 min per cycle**.
  - Its standing cost was estimated, not measured, at 2 min per class-closing head.
    At 11.5 merged PRs per cycle (619 / 54) and an assumed half of them closing a
    class, that is 11.5 min per cycle.
  - **Refused at round-end numbers.** The site rate it targets fell by 59% without
    it, and its estimated cost now exceeds its benefit.
- **The D12 proposals (`R11-RCA-CLASS-OPEN-AXIS-D12.md`: P-R11-D12-CELL-LEDGER,
  P-R11-LANG-SUBSET-LINE, P-R11-WRITER-READERS).**
  - Round-end measure: 32 axis blocks in 14.5 days is 2.2 a day. 22 are `axis d12`.
    The language-subset line reaches the `language`/`shipped-lang` ones (3 here).
  - That record already priced these proposals. Their benefit scales with the
    measured rate (2.2 against its 2.2 axis blocks a day), so its verdicts stand
    unchanged.
- **Refused: a generic class-closure probe.** At 1/19 precision it fails the test
  (`R11-RCA-CLASS-OPEN.md` B). No finding format has gained a per-group handover
  since then.

## 6. Countermeasure

- **No new countermeasure.** A is withdrawn by the cost test above, as a recorded
  refusal.
- **The D12 proposals go to the round-end triage as already filed.** Their
  measured shadow baseline is this record's 2.2 axis blocks a day, with 22 of 32
  on `d12`.
- **Withdrawal test for the triage.** If round 12's axis rate does not fall after
  the cell ledger lands, the ledger is withdrawn under L6.

## 7. Not established

- Whether the fall in site blocks is the D12 barrier catching the same seams
  earlier or under another word.
- The share of merged heads that close a class, which A's standing cost needs.
