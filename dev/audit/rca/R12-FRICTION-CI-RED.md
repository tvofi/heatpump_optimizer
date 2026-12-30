# R12-FRICTION-CI-RED: `ci-red` review blocks across the Round 12 window (#3656)

Follows `R11-FRICTION-RED-AT-REVIEW.md`. Measured from the governance cron
friction ledger on #3656 across `dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main`
and the two trailing release windows (`v11.0.7..origin/main`, `v11.0.9..origin/main`).

## 1. The count

- Full rolling window (`dca835c1..origin/main`): **5 distinct PRs / 6 entries**
  (threshold 3).
- Trailing windows (`v11.0.7..origin/main` and `v11.0.9..origin/main`):
  **0 distinct PRs / 0 entries** in both consecutive windows (below threshold 3).

## 2. Cause

Two mechanisms drove the 5 early-round `ci-red` blocks:
1. Dispatching a reviewer before required CI checks completed or without checking
   whether an owed red already existed on the head (`dev/audit/rca/r12-early-red/`).
2. Stale `claims-for:` or `tests/closures.json` drift introduced by concurrent
   merges to `main` between handoff and review.

## 3. Process state

**(c)** — `fix-review.md` and `standing-dispatch.md` existed and were followed,
but pre-dispatch checks did not short-circuit on already-red required checks until
the early-red guard landed mid-round.

## 4. Class search

Checked `dev/audit/rca/r12-early-red/reading.txt` and trailing friction comments
on #3656. Both `v11.0.7..origin/main` and `v11.0.9..origin/main` read `0` PRs
(`0` entries), confirming the mid-round dispatch/CI-receipt workflow eliminated
the recurrence.

## 5. Cost test (wall-clock per occurrence, over a release cycle)

- Observed recurrence in the last two release windows: `P(recurrence) = 0 / 2 = 0.0`
  per release cycle (down from `5 / 10 = 0.5` across the earlier 10 cycles).
- Standing cost of an additional gating refusal beyond the existing early-red
  guard and required-check check in `merge_pr.sh`: ~5–15 s per PR run (~10–25 min
  per release cycle across ~100 PRs) plus induced false-block rework.
- `cost(countermeasure, recurring) > cost(defect) x P(recurrence) (= 0)`.

## 6. Countermeasure

**Recorded refusal (no additional countermeasure).** The existing early-red
dispatch check and pre-merge required-check gate reduced `ci-red` to `0` across
two consecutive release windows (`v11.0.7`, `v11.0.9`), satisfying the closeout
criterion for #3656.
