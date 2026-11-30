Fix review: merge 6909d2f1e6588d4fbea65655c1658b08c8a348bf

bus-nonce: 195eace34eaba2028576990287ba3edb
pending-ci: gate

## Scope

This is a delta round. The previous verdict was `Fix review: merge 91beabcecc22c2e8fb55c46e1f112bfe8ab19dc0` (`verdict/3897`). `review_carry.py 91beabcecc 6909d2f1e6` prints FRESH-REVIEW, because `7918f4f468` is not the automatic merge of its parents (`ev/review_carry.txt`). So this round reviews the delta (fix-review.md step 12). It ran in a detached worktree at 6909d2f1e6. The merge base is 958c1df78f. `git diff 958c1df78f...origin/main -- dev/governance/roles/` is empty (`ev/roles-drift.txt`).

The delta has three commits:
- `6030139484`, by the CI autofix job (`ci: re-record closures`), only touches `tests/closures.json`. It adds `fabric_learning.py` to one closure and re-times some scripts.
- `7918f4f468` merges origin/main 958c1df78f, which brings #3805, #3976 and #3960. Two conflicts were resolved by hand (`ev/remerge-7918f4f46.txt`):
  - `tests/features_plan.py` takes the union. Main moved its R11-OUTSIDE-HONEST-DHW-RUNS span into this file. This branch's supply-switch plant and its 'R11 seam actuation writes' span sit between main's mode-legs span and that span. The docstring names all three spans.
  - `tests/features_frozen_budgets.json` `lines` is re-recorded to 106894.
- `6909d2f1e6` is a merge whose tree is byte-identical to `7918f4f468` (`ev/outer-merge-vs-codehead.txt`).

Neither resolution touches `custom_components/`. The branch's own production diff is the same at both heads: the three-dot diff over `custom_components/` at 91beabcecc (against 908956ba3c) is byte-identical to the one at 6909d2f1e6 (against 958c1df78f) (`ev/prod-three-dot-diff-P-vs-H.txt`, empty). Main's production change (`dhw_charges.py`, `dhw_planner.py`, `optimizer.py`, `runs.py`) touches no file this PR touches and merged without a conflict. So there is no production delta to widen the review to.

## Evidence

- Merge: `git merge-tree --write-tree origin/main 6909d2f1e6` exits 0, with main at 4ef8f59891 (`ev/merge-tree.txt`).
- Untouched: VERSION, the manifest, RELEASE_NOTES.md and `tests/golden/` (the three-dot stat is empty, `ev/untouched.txt`).
- Body head: the first `## Head` entry names 6909d2f1e6588d4fbea65655c1658b08c8a348bf, the head measured here.
- `tests/features_plan.py`:
  - At the head: `ALL 82 FEATURE CHECKS (PLAN SEAM) PASSED` (`ev/features_plan-head.txt`).
  - At main 958c1df78f: `ALL 76 ... PASSED` (`ev/features_plan-main.txt`).
  - At the branch parent 6030139484: `ALL 40 ... PASSED`, which is main's earlier mode-legs span plus this branch's 6 checks (`ev/features_plan-6030139484.txt`).
  - Control on the union: I deleted the branch's plant and span from the head's file (its lines 684-855) and re-ran the script. It printed `ALL 76 ... PASSED` (`ev/features_plan-span-removed.txt`). So all 6 of the branch's checks run at the head, beside all 76 of main's. The file was restored, and `git status` is clean.
- Freeze: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/features_freeze-check.txt`).
  - `wc -l tests/features.py` reads 106894 at the head and 105871 on main, which equals the re-recorded `lines`.
  - The growth is +1023, the same growth judged at 91beabcecc (105813 -> 106836).
- Structure: `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`ev/structure-head.txt`).
- Architecture score: `tools/audit/archscore/score.py --diff 958c1df78f` reads `Architecture score: dS +0.0012 IMPROVES` (`coord_footprint 2486 -> 2484`) (`ev/archscore-head.txt`).
- Budgets, three-dot against 958c1df78f (`ev/budgets-three-dot.txt`):
  - `class_excess_loc` 17091 -> 17105 (+14) and `max_class_loc` 7658 -> 7671 (+13). These are the same raises judged under mandate 6893738184 at 1d64b7fbfd and carried at 91beabcecc.
  - `module_excess_loc` 21468 -> 21454 and `seam_cut_total` 413 -> 412 fall.
  - The delta adds no new raise, so no new payment hunt is owed.
- Red checks: the owed set is `merge_train.py owed-reds` (`ev/owed-reds.txt`). At packet render, the reds were `budget-raise-gate` (the raise's approval, which follows this verdict) and `tests / nightly-status`. Neither is in the owed set. The CI state is under `## CI`.
- Packet refusal `introduced-red: unreadable` named `governance / instrument-self-tests` as still in progress at render time. Classify decides it (`## CI`).

## CI

- I ran `merge_train.py classify 6909d2f1e6 --pr 3897` every ~77 s from 13:38 to 14:07 UTC. Every run printed `WAIT 6909d2f1e6588d4fbea65655c1658b08c8a348bf pending: gate red: none` (`ev/poll.log`).
- The live check-runs at 14:08 UTC (`ev/check-runs.txt`):
  - `governance / instrument-self-tests` concluded success, which settles the packet's `introduced-red: unreadable` refusal.
  - The reds are `budget-raise-gate` (the raise's approval) and `tests / nightly-status`. Neither is in the owed set.
  - `tests / mutation`, `tests / fast (3.14, 3/4)`, `tests / coverage`, `tests / closures`, `tests / replay` and `tests / arch-instrument` were still in progress.
- So this verdict is returned with `pending-ci: gate`, for the relay to post once the head is green.

## Findings

These are the previous verdict's residuals. The delta touches neither line, so they stand as carried.
- Residual: M20 survives. It removes the cycle's `async with pump_arbiter.state_for(self).tail_lock:` around `_async_step_tail()` in `_actuate_plan`. Design invariant 7 is pinned only on the tick's side. Control: the M20 mutant of the 1d64b7fbfd verdict's `ev/mutants.py`. Carry: #3755
- Residual: M21 survives. It removes `not inp.entry_released and` from `_step_writes`' `run = ...`. Whether the mutant is equivalent has not been measured. Control: the M21 mutant of that verdict. Carry: #3755

## Notes

- Note: stale-body: the `## Head` entry for 6909d2f1e6 says any resolution inside the code head "is described below". The hand resolution in `7918f4f468` (the `tests/features_plan.py` union and `features_frozen_budgets.json` `lines` 106894) is described nowhere in the body. I re-derived it here: the check counts, the span-removal control and the freeze check above. Carry: dismissed: paperwork for the orchestrator at merge (card C5); the resolution is verified in this verdict's evidence
