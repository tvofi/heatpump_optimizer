# R12-FRICTION-FIXER-MD: `dev/governance/roles/fixer.md` friction in Round 12 (#4979)

Follows `R11-FRICTION-FIXER-MD.md`. Measured from the governance cron friction
ledger on #4979 across `dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main`.

## 1. The count

- Window `dca835c1..origin/main`: **3 distinct PRs / 4 entries** (at threshold 3;
  down from **46 PRs / 87 entries** in Round 11, a 93% reduction).

## 2. Cause

As established in `R11-FRICTION-FIXER-MD.md` §2, `dev/governance/roles/fixer.md`
is a bucket key covering the entire fixer contract. The remaining 3 PRs in
Round 12 logged friction against two specific steps:
1. Local `--pin-killed` runs timing out or running slow drivers (`tests/entities.py`,
   `tests/features.py`) before the targeted changed-scope driver.
2. Stale `tests/closures.json` / `PREPR_SKIP_CLOSURES` disclosures during
   high-concurrency batch rebases.

## 3. Process state

**(d)** — `fixer.md` and `ci-autofix.md` were sound on smaller closures, but
multi-group Round 12 batches expanded the closure driver set faster than a single
seat timeout could baseline all drivers sequentially.

## 4. Class search

Checked `tools/pr/ci_predict.py`, `tools/pr/prepr.sh`, and `tools/audit/seat/`
on `origin/main` and #4961 (P849). #4961 updates `ci_predict.py` and `prepr.sh`
so lease-exceeding scripts route to `closures-autofix` instead of instructing a
seat to run an unfinishable local `--single` command, and `mutation_table.py
--scope changed --scripts <targeted>` bounds local pinning to the changed driver.

## 5. Cost test (wall-clock per occurrence, over a release cycle)

- Defect cost: ~30–60 min wasted seat runtime when a seat runs a full-closure
  baseline that exceeds its timeout; at 3 PRs over ~10 cycles (`0.3/cycle`),
  expected cost `~9–18 min/cycle`.
- Standing cost of #4961 P849 (`ci_predict.py` / `prepr.sh` lease-cap routing):
  `<0.01 s` per invocation (one comparison against already-read `closures_recorded`
  seconds).
- `<0.01 s/run < 9–18 min/cycle`: passes. Adding a prose-lint refusal on the
  bucket key itself fails the cost test (0 defect prevented, false-positive risk).

## 6. Countermeasure

Addressed by #4961 (P849: lease-cap routing in `ci_predict.py` / `prepr.sh`) and
targeted `--scripts` pinning. No new refusal on the bucket key is added; proposed: close
#4979 (open).
