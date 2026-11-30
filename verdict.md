Fix review: blocked 2eaf6b1d29e78a09118e710fff7a426402b79907 ci-red: gate red on tests / fast (3.14, 2/4), tests/entities.py U5 run_part check fails under the inherited HPO_FAST_SHARD; a main-side harness defect, not this diff

bus-nonce: 425935ad1826cbc6eda6c5151f7dd5b9

## Block

- `merge_train.py classify 2eaf6b1d29e78a09118e710fff7a426402b79907 --pr 3845` prints `RED 2eaf6b1d29e78a09118e710fff7a426402b79907 pending: none red: gate` (rc 1). A head red on a required check takes no `merge` verdict (C8), so this verdict is `blocked`.
- The red is `tests / fast (3.14, 2/4)` (job 141571118443): `1 of 2821 ENTITY CHECKS FAILED`, the one failure being `RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)`, detail `FAIL arch: only the pair runs, and its accounting passes: rc=0 ran []` (ev/ci_fast_2of4_failing_line.txt).
- Cause, reproduced: `dev/audit/harnesses/r10_ci_layout_u5/run_part.py` `drive()` strips only `RUN_PART`, `GATE_SCOPE` and `HPO_CI_METRICS` from the child's environment, so the fast job's `HPO_FAST_SHARD` reaches the nested `tests/run.sh`, which routes through `tools/ci/shards.py` and runs nothing. At this head the harness prints `RESULT PASS (0 failed)` with `HPO_FAST_SHARD` unset and `RESULT FAIL (2 failed)` with `HPO_FAST_SHARD=2/4` (ev/u5_run_part.unset.txt, ev/u5_run_part.shard_2of4.txt). Run unsharded, `tests/entities.py` at this head prints `ALL 2821 ENTITY CHECKS PASSED` (ev/entities.local_head.tail.txt).
- This diff touches neither the harness, `tools/ci/shards.py` nor the U5 check (`git diff 7a9d34db47...2eaf6b1d29 -- tests/entities.py dev/audit/harnesses/r10_ci_layout_u5 tools/ci/shards.py` shows only the `parse_return_time` rename and the `_R10_LOG_ALLOWED_BY_REASON` rows). The shard leak came in with main's `dc877ef927`/`fc14b73207` (R11-CI-CASE-SELECT P2), and the merge base `7a9d34db47` itself classifies `RED ... red: gate`. The code under review is not what is red; the head must go green (the main-side repair, then a re-run) before a `merge` verdict can attach.

## Findings

- The U5 `run_part.py` harness inherits `HPO_FAST_SHARD` from a sharded fast job, so `tests/entities.py`'s U5 check fails in any fast shard; it reddens every PR whose closure selects `tests/entities.py` and main's own push. Repair: drop `HPO_FAST_SHARD` (and any shard routing variable) in `drive()`'s env filter; the control is the two runs in ev/ (unset passes, `HPO_FAST_SHARD=2/4` fails). Carry: dismissed: main's lane, outside this pull request; the orchestrator repairs main's red lane (defect-root-cause.md), with the reproduction in this verdict's ev/

## Evidence

- Head reviewed: `2eaf6b1d29e78a09118e710fff7a426402b79907` (ev/HEAD.txt), an automatic merge of main `7a9d34db47` into `ca3319aa32`; the body's `## Head` names `ca3319aa32` and not this merge head (paperwork only).
- Round: first review dispatched to this seat at this head.
- Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge with main: `git merge-tree --write-tree origin/main 2eaf6b1d29` exits 0 (ev/merge_tree.txt).
- VERSION 10.1.10 at base and head; the manifest's version is untouched (its only change is `quality_scale` platinum -> gold, the body's D10 re-measure); `RELEASE_NOTES.md` untouched.
- Mutation proof (one site, targeted): `store.save_held`'s `log_held(..., True, ...)` on a failed save replaced by `pass` takes `tests/features_surface.py` from `ALL 38 FEATURE CHECKS (surface) PASSED` to `3 of 38 FEATURE CHECKS (surface) FAILED` (ev/features_surface.head.log, ev/features_surface.mutant_save_held.log); restored.
- Not done at this head, owed by the next review once green: the remaining mutation sites, the finder's harnesses at both ends, the class enumeration, the figures (figure_lint: 6 resolved, 21 not verified, ev/review-packet.md), the budget-raise payments. The packet's carry_audit reads 7 items, 7 routed.
- Owed reds (`merge_train.py owed-reds` includes `gate` and `tests / fast (3.14)`): the body's `## Red checks` does not answer this head's `tests / fast (3.14, 2/4)` red; the answer is the cause above, outside this repository's diff. `tests / nightly-status` is red and outside the owed set.
