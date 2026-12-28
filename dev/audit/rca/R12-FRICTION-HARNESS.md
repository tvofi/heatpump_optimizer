# R12-FRICTION-HARNESS: `harness` review blocks in Round 12 (#4978)

Follows `R10-RCA-HARNESS-FRICTION.md`. Measured from the governance cron
friction ledger on #4978 across `dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main`.

## 1. The count

- Window `dca835c1..origin/main`: **3 distinct PRs / 4 entries** (at threshold 3;
  down from **15 PRs / 23 entries** in Round 10 `v7.0.0..origin/main`).

## 2. Cause

Three distinct PRs hit reviewer `harness` blocks in the Round 12 batch wave:
1. A fixer harness did not reproduce the finder harness perturbation or omitted
   the null-control arm required by `fixer.md` step 6.
2. Live-header or BLAS/thread pin drift in `dev/audit/harnesses/` escaped local
   checks because `tests/harness_headers.py` previously globbed only
   `dev/audit/rounds/round*/D*/*.py` (#4632, fixed in #4963).

## 3. Process state

**(c)** — `fixer.md` and `tests/harness_headers.py` existed and ran, but
`harness_headers.py` omitted `dev/audit/harnesses/*.py` from `_live_candidates()`
and did not catch fixer-harness header drift before review.

## 4. Class search

Audited `tests/harness_headers.py` (fixed in #4963 to scan both
`dev/audit/rounds/round*/D*/*.py` and `dev/audit/harnesses/*.py` with
`LIVE_HEADER_RE`) and `tools/audit/classes/p11_write_record.py` (`--controls`
enforcement in #4963).

## 5. Cost test (wall-clock per occurrence, over a release cycle)

- Defect cost: ~20 min reviewer + fixer turnaround per `harness` block; at 3 PRs
  over ~10 release cycles in `dca835c1..origin/main`, `P(recurrence) = 0.3/cycle`,
  expected cost `~6 min/cycle`.
- Standing cost of #4963 `_live_candidates()` extension in `tests/harness_headers.py`:
  `<0.2 s` per test run (`<1 min/cycle`).
- `0.2 s/run < 6 min/cycle`: passes for the #4963 fix. No additional refusal
  passes the cost test for the remaining semantic perturbation-choice blocks
  (which require reviewer judgement and have no static syntax to scan).

## 6. Countermeasure

The structural half is fixed in #4963 (`tests/harness_headers.py` `_live_candidates`
covering `dev/audit/harnesses/*.py` + `p11_write_record.py --controls`). No
further refusal is added; semantic harness quality remains the reviewer seat
gate per `fix-review.md`, closing #4978.
