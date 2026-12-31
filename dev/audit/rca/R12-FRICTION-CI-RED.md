# R12-FRICTION-CI-RED: `ci-red` review blocks across the Round 12 window (#3656)

Follows `R11-FRICTION-RED-AT-REVIEW.md`. Measured from the governance cron
friction ledger on #3656 across `dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main`
and the two trailing release windows (`v11.0.7..origin/main`, `v11.0.9..origin/main`).

## 1. The count

- Full rolling window (`dca835c1..origin/main`): **5 distinct PRs / 6 entries**
  (threshold 3).
- Trailing windows (`v11.0.7..origin/main` and `v11.0.9..origin/main`):
  **0 distinct PRs / 0 entries** in both windows (nested, not consecutive) (below threshold 3).

## 2. Cause

Two mechanisms drove the 5 early-round `ci-red` blocks:
1. Dispatching a reviewer before required CI checks completed or without checking
   whether an owed red already existed on the head (`dev/audit/rca/r12-early-red/`).
2. Stale `claims-for:` or `tests/closures.json` drift introduced by concurrent
   merges to `main` between handoff and review.

## 3. Process state

**(c)**: the dispatch check existed and ran. An early return on an owed red was
replayed over past dispatches and is not enabled.

## 4. Class search

Checked `dev/audit/rca/r12-early-red/reading.txt` and trailing friction comments
on #3656. Two readings of 24 and 25 December on nested windows,
`v11.0.7..origin/main` and `v11.0.9..origin/main`, read `0` PRs (`0` entries).
Both read 0; what lowered the count is not established.

## 5. Cost test (wall-clock per occurrence, over a release cycle)

- Observed recurrence: none in the longer of the two nested windows, which is one
  observation (`5 / 10 = 0.5` across the earlier 10 cycles).
- Standing cost of an additional gating refusal beyond the existing
  required-check check in `merge_pr.sh`: ~5–15 s per PR run (~10–25 min
  per release cycle across ~100 PRs) plus induced false-block rework.
- The replayed early return was wrong in 11 of 14 returns
  (`dev/programme/triage/r12-friction-status.md`), so its cost is not repaid.

## 6. Countermeasure

**Recorded refusal.** The early return stays disabled. Proposed: close #3656,
which is open.
