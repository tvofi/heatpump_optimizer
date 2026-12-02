Fix review: merge 909299b612adf9f952d08214bdfc8059e2be335a

bus-nonce: b8854b1242f429a5918911fef0bd9336

## Scope

This is round 8 on #3907. It is a delta review under fix-review.md step 12 (tvofi 2026-11-09), covering 38a556747c..909299b612. The prior verdict blocked at 38a556747c (`tests-lost`). The branch-only commits since then are:
- `ad641aa488`: restores the two commit-stage checks.
- `c98ff8977a`, `23ce001bc9`, `e77db4edd7`: a hand merge of main #3933's power-response sweep into `draw_range.fold`, with a refactor and a docstring split.
- `07f08d33b5`: drops 5 stale `fold` ledger pins.
- `f20b87f84b`: `ci: pin killed mutants`.
- Merges of main.

The production delta from the prior head is only the `draw_range.fold`/`_fold_window` resolution (`ev/prod_interdiff.txt`). The review widens to exactly that code.

## Prior block: resolved

The two checks "a solve that prices a stop commits both descents and ships the lower" and "and the choice is live" are back in `tests/features_plan.py`. The prior mutant `ev/mutant_first_descent.diff` (`_commit_runs` ships the first descent) was run against head `tests/features_plan.py`:
- Unmutated: `ALL 118 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/run_head_null.log`).
- Mutated: `2 of 118 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1. The 2 failures are exactly the restored checks (`ev/run_head_mut.log`).

## The fold resolution

At the head, `fold` calls `map.commit_runs` (which reads and clears the sweep flag) before the `span.charged` return. Main never folded a charged dwell at all, so it left the flag to the next interval. The prior branch side never committed on a charged interval. The head's order ends a sweep's mark with its own interval, and a sweep's interval is no approach sample (`sample=not sweep and ...`). Both choices are pinned. Run against head `tests/features_surface.py`:
- Unmutated: `ALL 127 FEATURE CHECKS (surface) PASSED`, rc 0 (`ev/surface_head_null.log`).
- Mutant `ev/mutant_commit_after_charge.diff` (commit moved below the charged return): 1 of 127 FAILED. The failing check is "a sweep's mark ends with its interval". KILLED.
- Mutant `ev/mutant_sweep_samples_approach.diff` (`not sweep` dropped from the approach sample gate): 1 of 127 FAILED. The failing check is "a sweep's interval is no approach sample". KILLED.

RESULT mutants=3 killed=3 survived=0. The driver was an exact-match replacement in a detached worktree at the head, followed by the whole script, then restored.

## Evidence

- `ev/HEAD.txt` names 909299b612adf9f952d08214bdfc8059e2be335a. That is the PR's live head (`gh api pulls/3907`).
- `git merge-tree --write-tree origin/main(4a08b5f060) HEAD` exits 0. Its stderr reads `LEDGER-MERGE: resolved tests/closures.json`.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files have no three-dot diff from merge base 42d4b33cf3.
- Budgets against main move only down. `class_excess_loc` goes 17074 -> 17069 and `in_function_copies` 11 -> 10. `features_frozen_budgets.json` `lines` equals `wc -l tests/features.py` (107058). It adds main's R11-OWNER-FAULT-HOLD span.
- `07f08d33b5` drops 5 `fold` pins whose lines moved into `_fold_window`. That is the mechanical stale-pin case, and mutation-autofix re-pins the sites.

## CI

- `merge_train.py classify` prints `WAIT ... gate red: none`, rc 3 (`ev/classify.txt`).
- `tests / mutation` is red: `MUTATION TABLE REFUSED -- 1192 unpinned ... 76 of them added by this diff` (`ev/mutation_job.log`). That is the killed-unpinned red, answered by naming it: mutation-autofix's `tests / mutation-pins` shards are in flight (ci-autofix.md).
- `tests / nightly-status` is red, but it is outside the owed-reds set.
- Every other check is success or skipped (`ev/check_runs.txt`).
