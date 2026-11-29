Fix review: merge ca3319aa3228ff005ac36b34cc8a66f7b5a7080e

bus-nonce: a44737c8fd531887aaf561c38c8ebbb1
pending-ci: gate

## Scope

This is round 6: the sixth verdict on #3845. The earlier five were four `merge` verdicts and one `main-conflict` block. This is a delta round. The previous verdict was `merge b3762bb01f8b348a6792b0954473a61ab7b529e3`, which had no findings and was carried to `564e9dd1cf`. The scope is `git diff 564e9dd1cf ca3319aa32`. `review_carry.py 564e9dd1cf ca3319aa32` prints `FRESH-REVIEW` because the range holds hand-resolved merges. I reviewed every PR-side merge with `git show --remerge-diff` (ev/remerge-*.txt) and every non-merge PR-side commit:

- `ccee1e05d4` moves the cycle-reporting span from tests/features.py into tests/features_surface.py.
- `6b7a84d7f3` records closures and spans and raises ci_budgets.
- `5f00289712` fixes the entities.py closure.
- `e943277354` is the bot's closure re-record.

Two resolutions touch `custom_components/`. That is a production delta, so I widened the review to exactly those two pieces of code:

- `fault_log.py` `_save`, in `b7add97216`. Main's #3870 added a store save that was swallowed at DEBUG under a broad handler. The risk: the resolution could have kept that swallowed save, an open D1-s3-05 seam that CI shows only if the census reads the new module.
- `early_cutoff.py` `CutoffInputs`/`arm` and the `coordinator.py` arm call, in `936bd65473`. Main's #3957 added `frost_off` and still passed `opt_config`, which this branch moved onto `ArbiterInputs`. The risk: dropping `opt_config` could have shifted `frost_off` into the wrong positional slot, or lost it, so a frost hold would no longer stop the early cut-off.

## Evidence

- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing.
- RESULT resolutions (ev/remerge-*.txt):
  - `b7add97216` (main `7095f4ac45`, #3870):
    - fault_log.py `_save` is routed through `store.save_held`, and the unused `logging`/`_LOGGER` are dropped.
    - tests/features_surface.py was an add/add conflict. Its head content is the union of both sides: 12 + 26 = 38 `R.check` names, none missing and none extra (a script compared the check names of both parents with the head).
    - tests/run.sh keeps the one `run tests/features_surface.py` line.
    - `features_frozen_budgets.json` `lines` is 105813, main's 105814 less this branch's −1.
    - `ci_budgets.json` takes main's reason text. The values are 60/72 on both sides.
  - `936bd65473` (main `dc6e593d50`, #3957):
    - The coordinator arm call keeps main's `frost_off=` and drops `_ctx_of(self)._opt_config`.
    - `CutoffInputs` drops `opt_config` and keeps `frost_off` with its default.
    - `arm` builds `CutoffInputs(inputs, boosts, frost_off)`.
    - The features.py `_fh_*` callers and `dev/audit/harnesses/early_cutoff_closed_loop.py` are re-pointed to `ArbiterInputs.opt_config`.
  - `884e9da762`: `case_select.SCRIPTS` and run.sh take both seam scripts (features_plan.py and features_surface.py). `ci_budgets` is 60/72.
  - `a19681e6af`: features.py keeps both blocks entire.
  - Every other merge has an empty remerge diff, or only ledger-driver resolutions.
- RESULT moved span: all 12 `R.check` names of the cycle-reporting block in tests/features.py at b3762bb01f are present in tests/features_surface.py at the head. The block header no longer occurs in tests/features.py.
- RESULT targeted mutant 1 (ev/mutant-fault_log.diff): I put back main's `try: await rec.store.async_save(...) except Exception: debug` form of fault_log `_save`. `tests/features_surface.py` went from `ALL 38 FEATURE CHECKS (surface) PASSED` rc=0 (ev/features_surface-head.log) to `1 of 38 FEATURE CHECKS (surface) FAILED` rc=1. The failing check is the D1-s3-05 census, with `swallowed [('fault_log.py', 289, 'swallowed')]` (ev/features_surface-mutant-fault_log.log). KILLED.
- RESULT targeted mutant 2 (ev/mutant-early_cutoff.diff): I changed `arm` to build `CutoffInputs(inputs, boosts)`, dropping `frost_off`. `tests/features.py` FAILs "frost hold, real coordinator: ... the cycle's cut-off wiring asks the hold" with `cutoff_holds: False` (ev/features-mutant-early_cutoff.log, line 7386). It is the only non-echo FAIL up to that point, and I stopped the run there. KILLED. The unmutated features.py is CI's: `tests / fast (3.14, 3/4)`, which runs it, reads success at this head.
- RESULT at the head (worktree):
  - `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc=0.
  - `python3 dev/audit/harnesses/features_freeze.py --check` printed `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc=0.
  - `tests/features_surface.py` printed ALL 38 PASSED, rc=0.
- RESULT budgets, three-dot against merge base 14c2dbc9fb (ev/budgets-three-dot.diff):
  - `structure_budgets.json` moves down: class_excess_loc 17187→17183, max_class_loc 7754→7746, module_excess_loc 21590→21578.
  - `features_frozen_budgets.json` `lines` moves 105814→105813.
  - `tests/ci_budgets.json` is no longer in the three-dot diff, because main's #3870 already recorded 60/72. So no budget is raised at this head.
- RESULT version: `VERSION` and `RELEASE_NOTES.md` are not in the three-dot diff. The manifest's only change is `quality_scale` platinum→gold, which was already reviewed in round 1. No claim file is in the diff.
- RESULT merge-tree: `git merge-tree --write-tree origin/main ca3319aa32` (origin/main `1d9255838f`) exits 0, tree 74d305b42d, with no conflict (ev/merge-tree.txt).
- RESULT head: the PR's head.sha reads ca3319aa3228ff005ac36b34cc8a66f7b5a7080e, and the body's `## Head` names it.
- RESULT CI:
  - `merge_train.py classify ca3319aa32 --pr 3845` printed `WAIT ... pending: gate red: none` (rc=3) at every poll from 21:14Z to 21:45Z (ev/classify.txt). Hence `pending-ci: gate`. `tests / mutation` was still in progress.
  - `tests / fast (3.14, 2/4)` reads failure. It fails on one tests/entities.py check: "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it ... (U5, null control)".
  - That red is inherited. Main's own push run at the merge base 14c2dbc9fb (run 46297756318, job 141456163018) fails the identical check in the same shard.
  - I reproduced it locally (ev/run_part-*.log). `dev/audit/harnesses/r10_ci_layout_u5/run_part.py` passes with `HPO_FAST_SHARD` unset, at the head and at the merge base. It fails `ran 0 script(s)` / `ran []` when `HPO_FAST_SHARD` is 2/4, 3/4 or 4/4, at the merge base as well as at the head. The diff touches neither the harness nor tests/entities.py's U5 block.
  - classify reads `red: none`. `tests / nightly-status` is red and is not in owed-reds.

## Findings

- Note: inherited-red: `tests / fast (3.14, 2/4)` is red on the U5 `run_part.py` check at this head and on main at 14c2dbc9fb. The harness inherits CI's `HPO_FAST_SHARD`, so `run.sh` routes its fixture plan to no script outside shard 1/4. This pull request did not introduce it, and the body does not answer it. The lane is main's, so the orchestrator's main repair (`web-fragments.md`) owns it. Carry: dismissed: main's red at the merge base, not this pull request's; the orchestrator repairs main's lane
- Note: body-stale: `## Raise justification` and `## Red checks` still describe a `tests/ci_budgets.json` raise (58→60, 70→72) and a `budget-raise-gate` predicted red. At this head the three-dot diff raises no budget, because main's #3870 recorded 60/72, and `budget-raise-gate` reads success. Carry: dismissed: paperwork in this pull request's body; the budget file is the record
- Note: body-figure: `## Head` says of `f1ac88c7ad`/`b7add97216` that any resolution "is described below", but it describes none. `b7add97216` hand-resolved fault_log.py, tests/features_surface.py (add/add), tests/run.sh, tests/ci_budgets.json and tests/features_frozen_budgets.json, and `936bd65473` resolved early_cutoff.py and coordinator.py. All were verified above. Carry: dismissed: paperwork in this pull request's body; the resolutions are verified in this verdict

- Note: round-count: this is round 6, and fix-review.md says a re-cut is owed from the fourth round. Every round after round 1 was a delta made by main merges, with no code, test or harness finding. I find nothing in the fix to re-cut. Whether the rule applies to rounds driven by main merges is the orchestrator's call. Carry: dismissed: round accounting for the orchestrator, no stage downstream reads it

## Friction

none
