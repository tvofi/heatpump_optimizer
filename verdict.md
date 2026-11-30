Fix review: merge bdaa5d8c7491c3824f5278e9b464efbb184e5a8a

bus-nonce: 8e215beba3fc87ae8ea505f1746685fe
pending-ci: gate

## Scope

This is round 8 on #3907. The last `merge` verdict was at f344041697. The last verdict was `blocked 38a556747c tests-lost` (verdict/3907 tip `ab240ca55a`). `review_carry.py 38a556747c bdaa5d8c74` prints `FRESH-REVIEW` because `ad641aa488` changes the branch's content (`ev/review_carry.txt`). So this round reviews the delta `git diff 38a556747c bdaa5d8c74` under fix-review.md step 12. It has three commits:
- `ad641aa488`: authored. It adds 87 lines to `tests/features_plan.py` and nothing else.
- `a72f846271`: merges `ad641aa488` into `38a556747c`. A plain `git merge-tree` of its parents gives its exact tree `6567e962db` (`ev/remerge.txt`).
- `bdaa5d8c74`: merges origin/main `da4b59e381`. `git merge-tree --write-tree a72f846271 da4b59e381` with the repository's drivers gives its exact tree `965f6ca7b3`. The ledger driver printed `resolved` for `tests/structure_budgets.json`, `tests/closures.json` and `tests/case_closures.json` (`ev/remerge_bdaa.err`). Nothing was resolved by hand.

Main's side (`4ef8f59891..da4b59e381`, mainly #3845) touches three of this PR's eight production files. I compared the functions each side changes, by AST span over the hunks (`ev/main_pr_overlap.txt`):
- `optimizer.py`: no shared function.
- `store.py`: both sides touch module level only. Main adds an import and `save_held`; the PR adds `_ACCURACY` keys. They do not interact.
- `coordinator.py`: the one shared function is `_record_accuracy`. Main's change there is a single added `_LOGGER.debug("COP residual tag skipped", exc_info=True)` in an except arm. It appears identically at this head (`ev/record_accuracy_main_delta.diff`, `ev/record_accuracy_head_delta.diff`).

So the review does not widen past the delta.

## Prior finding: tests-lost, resolved

- The 87 added lines of `ad641aa488` occur verbatim in `030f36576b`'s `tests/features_plan.py`, the bytes the body names.
- The block sits at lines ~1785-1891, inside the `R11-OUTSIDE-HONEST-DHW-RUNS` section (header line 691, next section line 1892).
- `tests/features.py:99149-99150` says the choice "is pinned at the commit stage, in tests/features_plan.py's R11-OUTSIDE-HONEST-DHW-RUNS span". That pointer now resolves (`ev/features_py_pointer.txt`, `ev/check_presence.txt`).
- No `_hdr*` top-level name is defined twice.
- Mutation proof, re-run by this seat. Each run is the whole `PYTHONPATH=tests/hastub python3 tests/features_plan.py` in its own `git worktree` at the head, with the `optimizer._commit_runs` selection mutated:
  - null (unmutated): `ALL 98 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/features_plan_null.log`). This matches the body's 98 of 98.
  - m1, ship the first descent (`next(iter(...))`, the prior round's mutant): `2 of 98 ... FAILED`, rc 1. It fails both restored checks (`ev/mutant_m1.diff`, `ev/features_plan_m1.log`).
  - m2, ship the highest-scoring descent (`key=lambda c: -c[0]`): `2 of 98 ... FAILED`, rc 1. It fails "commits both descents and ships the lower" and "the published trajectory simulates runs.received of the shipped plan".
  - m3, commit only the first relaxed plan (`relaxed[:1]`): `2 of 98 ... FAILED`, rc 1. It fails both restored checks.
- RESULT mutants=3 killed=3 survived=0 null=passed.
- The body's own mutant reads `1 of 98` failed (a `[0]` index spelling). I did not drive that exact spelling. My m1 is the same behaviour and fails 2.

## Evidence

- `ev/HEAD.txt` names the reviewed head `bdaa5d8c7491c3824f5278e9b464efbb184e5a8a`. The PR head re-read before writing is the same SHA.
- Merge with main: `git merge-tree --write-tree origin/main bdaa5d8c74` exits 0 with an empty stderr. origin/main is `da4b59e381`, which is the merge base (`ev/merge-tree.err`).
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` have no three-dot diff from the merge base `da4b59e381` (`ev/untouched.txt`).
- Budgets:
  - `budget_raise_gate.py --base origin/main --head bdaa5d8c74 --pr 3907`: `RESULT budget_raise_raises=0`, `PASS: no budget raise; no owner review is owed` (`ev/budget_raise_gate.txt`).
  - `tests/structure_budgets.json` moves only down against main: `class_excess_loc` 17087 -> 17082 and `in_function_copies` 11 -> 10.
  - `tests/features_frozen_budgets.json` `lines` moves 105871 -> 105802, down. `wc -l` reads 105801 at the head and 105870 on main, the same off-by-one convention on both sides.
  - `features_freeze.py --check` at the head: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/features_freeze_check.txt`).
- Review packet (`ev/review-packet.md`): `CARRY-AUDIT: 0 finding item(s)`. Its one refusal is `introduced-red: unreadable` on `governance / instrument-self-tests` while it was still `in_progress`. classify decides (CI below).

## CI

- `merge_train.py classify bdaa5d8c74 --pr 3907` was polled every ~75 s from 17:18 to 17:50 UTC. Every run printed `WAIT bdaa5d8c7491c3824f5278e9b464efbb184e5a8a pending: gate red: none`, exit 3 (`ev/classify_poll.txt`). The review was complete, so I stopped waiting and returned with `pending-ci: gate`. Still running at 17:51 UTC: `tests / mutation-pins (1..12)` and `tests / closures`.
- `governance / instrument-self-tests` concluded `success` at this head. This settles the packet's `introduced-red: unreadable` refusal.
- `tests / replay` is red: `1 of 204 replay checks FAILED`, `synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.141 over its budget 2.084]` (`ev/replay_job.log`). It is a CPU-time ratio budget, and it is outside the owed-reds set, so it is neither answered nor a block.
- Live check runs are in `ev/check_runs.txt`.
- `tests / mutation` is red: `MUTATION TABLE REFUSED -- 1451 unpinned site(s) against 1355 at the ratchet base da4b59e381..., 96 of them added by this diff` (`ev/mutation_job.log`). This is the killed-unpinned-mutant red that `mutation-autofix` repairs (ci-autofix.md). The body answers it under `## Red checks`; this diff adds no production line since the last merge verdict.
- `tests / nightly-status` is red. It is outside the owed-reds set (`ev/owed_reds.txt`).

## Notes

- Note: stale-body: `## Raise justification` still justifies `module_excess_loc` 21419 -> 21468. At this head `budget_raise_gate.py` lists no raise, and `module_excess_loc` matches main. The section is stale paperwork, not a block. Carry: dismissed: paperwork; the gate reads no raise at this head
