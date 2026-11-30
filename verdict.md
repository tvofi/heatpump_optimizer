Fix review: merge 91beabcecc22c2e8fb55c46e1f112bfe8ab19dc0

bus-nonce: 83762c672f3d66149bb26c055f6ff09d
pending-ci: gate

## Scope

This is a delta round. The previous verdict was `Fix review: merge 1d64b7fbfd4e596e8408f60dd902849c3da48ec7`. `review_carry.py 1d64b7fbfd 91beabcecc` prints FRESH-REVIEW, because `77af897d15` is not the automatic merge of its parents (`ev/review_carry.txt`). So this round reviews the delta (fix-review.md step 12), with the packet rendered with `--reviewed-head 1d64b7fbfd`. The review ran in a detached worktree at 91beabcecc. The merge base is 908956ba3c, which is origin/main. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.

The delta has two branch commits:
- `b094e2873f` adds `arbiter_record.py` to `tests/features_surface.py`'s closure.
- `de56f3997f` sets `module_excess_loc` 21576 -> 21575, a lowering.

The delta also has eight merges of main. Four of them carry a hand resolution (`git show --remerge-diff`):
- `d992f5d0a` resolves production code. Main's #3970 added `swaps: flow_anchor.SwapLog` to `ArbiterState` in `pump_arbiter.py`. This branch moved the class to `arbiter_record.py`, so the resolution drops main's copy of the class and adds the field to `arbiter_record.ArbiterState` (`ev/remerge-d992f5d0a-production.txt`).
- `c185c864a` and `77af897d1` take the union in `docs/architecture.md`'s module list and `tests/features_plan.py`, and re-record `features_frozen_budgets.json` `lines`.
- The remaining merges are ledger-driver resolutions.

The branch's own production diff at 1d64b7fbfd and at this head differs only by that field and its comment line (`ev/prod-three-dot-diff-P-vs-H.txt`). So the widening the role allows on a production delta is exactly `ArbiterState`'s field set, and it is checked below.

## Evidence

- Merge: `git merge-tree --write-tree origin/main 91beabcecc` exits 0 (`ev/merge-tree.txt`).
- Untouched: VERSION, the manifest, RELEASE_NOTES.md and `tests/golden/` (three-dot stat empty, `ev/untouched.txt`).
- Body head: `## Head` names 91beabcecc22c2e8fb55c46e1f112bfe8ab19dc0, the head measured here.
- The production resolution, checked by `ast` (`ev/fields.py`, `ev/arbiterstate-fields.txt`):
  - Every `ArbiterState` and `FeedbackRun` field on origin/main is present at the head with the same annotation and default.
  - The fields only the head has are this branch's own, the set already reviewed at 1d64b7fbfd: `night_before`, `step_cut`, `step_pending`, `tail_lock`, `wiring` and `FeedbackRun.stopped`.
- Main's swap-log checks at the head:
  - The R11-OWNER-STEP-KICK block of `tests/features.py`, run by `tools/audit/seat/features_block.py` with an emitted prelude: `ALL 13 FEATURES BLOCK PASSED` (`ev/stepkick-block-head.txt`).
  - Main's harness `dev/audit/harnesses/r11_owner_step_kick.py`: rc 0 (`ev/r11_owner_step_kick-head.txt`).
- Mutant on the resolution: `swaps` was changed to `Any = None` in `arbiter_record.py`, then the same block was run. It fails with `AttributeError: 'NoneType' object has no attribute 'take'` at `pump_arbiter.py`'s `held.swaps.take(...)`, rc 1 (`ev/stepkick-block-swaps-mutant.txt`). The file was restored, and `git status` is clean.
- Seam scripts at the head:
  - `tests/features_plan.py`: `ALL 40 FEATURE CHECKS (PLAN SEAM) PASSED`.
  - `tests/features_surface.py`, whose closure `b094e2873f` grows: `ALL 38 FEATURE CHECKS (surface) PASSED`.
- Structure: `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`ev/structure-head.txt`).
- Architecture score: `tools/audit/archscore/score.py --diff 908956ba3c` reads `Architecture score: dS +0.0012 IMPROVES` (`coord_footprint 2486 -> 2484`) (`ev/archscore-head.txt`).
- Raises against the merge base (`tests/structure_budgets.json`, three-dot):
  - `class_excess_loc` 17091 -> 17105 (+14) and `max_class_loc` 7658 -> 7671 (+13). These are the same +14 and +13 judged at 1d64b7fbfd under mandate 6893738184.
  - `module_excess_loc` 21419 -> 21405 and `seam_cut_total` 413 -> 412 fall.
  - `features_frozen_budgets.json` `lines` 105813 -> 106836. `wc -l tests/features.py` reads 106836 at the head and 105813 on main, so +1023, the same growth judged before (`ev/frozen-lines.txt`).
  - The delta adds no new raise, so no new payment hunt is owed.
- Red checks: the owed set is `merge_train.py owed-reds` (`ev/owed-reds.txt`). The CI state at this head is recorded under `## CI`.

## CI

- `merge_train.py classify 91beabcecc --pr 3897` was polled every 90 s from 09:10 to 09:45 UTC, and every run printed `WAIT 91beabcecc22c2e8fb55c46e1f112bfe8ab19dc0 pending: gate red: none` (`ev/poll.log`).
- The live check-runs at 09:46 UTC show no red. Most required lanes are still queued (`ev/check-runs.txt`).
- So this verdict is returned with `pending-ci: gate`, for the relay to post once the head is green.

## Findings

These are the previous verdict's findings. The delta touches neither line, so they stand as carried.
- Residual: M20 survives. It removes the cycle's `async with pump_arbiter.state_for(self).tail_lock:` around `_async_step_tail()` in `_actuate_plan`. Design invariant 7 is pinned only on the tick's side. Control: the M20 mutant of the 1d64b7fbfd verdict's `ev/mutants.py`. Carry: #3755
- Residual: M21 survives. It removes `not inp.entry_released and` from `_step_writes`' `run = ...`. The mutant may be equivalent, which is unmeasured. Control: the M21 mutant of that verdict. Carry: #3755

## Notes

- Note: stale-body: `## Head` says each resolution inside a code head "is described below". The production resolution in `d992f5d0a` (main's `swaps` field moved into `arbiter_record.ArbiterState`) is described nowhere in the body. I re-derived it here: the field set, the checks and the mutant above. Carry: dismissed: paperwork for the orchestrator at merge (card C5); the resolution is verified in this verdict's evidence
