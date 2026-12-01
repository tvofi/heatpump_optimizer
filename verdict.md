Fix review: merge 02cc0ddf0e01bf9103feffd683f9ff7a9e7f4816

bus-nonce: 8324877ef32fb7b8de8992be21cffdc4
pending-ci: gate

## Scope

This is round 11 on #3907, a later round over the reviewed head `fdc41f499e`. That head carries a `merge` verdict on `probe/rev-3907-36672b7b` (commit `7cd590362b`). The packet's `## Review scope` reads `full` only because `verdict/3907` still holds the blocked verdict at `38a556747c`: the probe verdicts were never relayed. This round reviews the delta `git diff fdc41f499e 02cc0ddf0e` under fix-review.md step 12. `review_carry.py fdc41f499e 02cc0ddf0e` prints `FRESH-REVIEW`, because `02cc0ddf0e` is not the automatic merge of its parents (`ev/review_carry.txt`).

The delta is one branch commit, `02cc0ddf0e`, which merges origin/main `aa8f3a2fe3` into `fdc41f499e`. `git show --remerge-diff` shows exactly two hand resolutions, both in test files (`ev/remerge_02cc0ddf.diff`). The ledger driver printed `resolved` for `tests/closures.json`.
- `tests/features_frozen_budgets.json`: the conflict was branch `lines` 106825 against main's 106526. The resolution is 106457. `wc -l tests/features.py` at the head reads 106457, which matches main's exact-count convention (main at `aa8f3a2fe3`: 106526 lines, budget 106526). It is a down move from main's value.
- `tests/features_plan.py`: main's #3973 (R11-ARBITER-PLANT) moved `_T2_DATA` into `tests/plants.py`, and the features freeze refuses a seam script's copy of that binding. The resolution replaces the branch's local copy with `from plants import _T2_DATA`. The dict in `tests/plants.py:146` is byte-identical to the copy it replaces.

Main's production side of the delta is the v10.1.13 stamp only: `manifest.json` and the card's `CARD_VERSION` (`ev/delta_prod_files.txt`). No function in the PR's eight production files is touched, so the review does not widen past the delta.

## Prior findings

The verdict at `fdc41f499e` left one note, `round-count`. It is still the orchestrator's call; see the note below.

## Mutation proof over the delta

Each run is in its own worktree at `02cc0ddf0e`:
- null: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc 0 (`ev/freeze_check.txt`). `tests/features_plan.py` prints `ALL 116 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/features_plan_head.log`). `tests/entities.py` prints `ALL 2828 ENTITY CHECKS PASSED`, rc 0 (`ev/entities_head.log`).
- m1 restores the branch's local `_T2_DATA` copy in `tests/features_plan.py` (`ev/mutant_m1.diff`). The freeze prints `copy: tests/features_plan.py:2285 binds _T2_DATA, a copy of a top-level binding ...` and `REFUSED (1 refusal(s))`, rc 1 (`ev/freeze_m1.txt`). Killed.
- m3 sets `lines` one below the count, to 106456 (`ev/mutant_m3.diff`). The freeze prints `tests/features.py has 106457 lines, above the 106456 ...`, rc 1 (`ev/freeze_m3.txt`). Killed: the recorded value is tight.
- m2 sets `lines` one above the count, to 106458 (`ev/mutant_m2.diff`). The freeze holds, rc 0 (`ev/freeze_m2.txt`). This is a control, not a mutant: a cap above the count is legal slack. The head's value is not slack, as m3 shows.
- m4 is round 8's mutant, which makes `optimizer._commit_runs` ship the first descent (`ev/mutant_m4.diff`). It checks that the main merge kept the commit-stage checks. `tests/features_plan.py` prints `2 of 116 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1. The two failures are "a solve that prices a stop commits both descents and ships the lower" and "and the choice is live" (`ev/features_plan_m4.log`). Killed.
- RESULT mutants=3 killed=3 survived=0 null=passed

## Evidence

- `ev/HEAD.txt` names the reviewed head `02cc0ddf0e01bf9103feffd683f9ff7a9e7f4816`. The PR head, re-read before writing, is the same SHA, and the body's `## Head` names it.
- Merge with main: `git merge-tree --write-tree origin/main 02cc0ddf0e` exits 0. origin/main is now `37004716ad`, and the driver printed `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge-tree.err`).
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files have no three-dot diff from the merge base `aa8f3a2fe3`.
- Budgets against the merge base (`ev/budgets_vs_mergebase.diff`). All three move down:
  - `class_excess_loc` 17091 -> 17086
  - `in_function_copies` 11 -> 10
  - features freeze `lines` 106526 -> 106457
- Review packet (`ev/review-packet.md`):
  - `CARRY-AUDIT: 0 finding item(s)`
  - `FIGURES: 17 resolved, 7 not verified, 0 refused`
  - one refusal, `introduced-red: unreadable` on `governance / instrument-self-tests`, which was `in_progress` at render. Classify decides that check; see `## CI`.

## CI

- I ran `merge_train.py classify 02cc0ddf0e --pr 3907` from 13:55 to 14:25 UTC. Every run printed `WAIT 02cc0ddf0e01bf9103feffd683f9ff7a9e7f4816 pending: gate red: none`, exit 3 (`ev/classify_poll.txt`). The review is complete, so this verdict returns with `pending-ci: gate`.
- Still running at 14:25 UTC: `tests / closures`, `tests / coverage` and `tests / mutation-pins (1..12)` (`ev/check_runs.txt`).
- `governance / instrument-self-tests` has concluded `success`, so the packet's `introduced-red: unreadable` refusal is settled.
- Every other check is `success` or `skipped`, except `tests / mutation` (see `## Red checks`).

## Red checks

- `tests / mutation` (job 142688639170) is red: `MUTATION TABLE REFUSED -- 1255 unpinned site(s) against 1159 at the ratchet base 37004716ad..., 96 of them added by this diff` (`ev/mutation_job.log`). This is the killed-unpinned-mutant red that `mutation-autofix` repairs (ci-autofix.md). The body's `## Red checks` names it, with the same 96 added sites and with `ci_predict.py` as its cheaper detector. The delta writes no production line.

## Notes

- Note: stale-body: `## Head` says `02cc0ddf0e` merges origin/main `a58a95e4a4`, but its second parent is `aa8f3a2fe3`. `a58a95e4a4` (#3995) is an ancestor of `aa8f3a2fe3`, 47 commits behind it. The two resolutions the paragraph describes match the commit. Carry: dismissed: paperwork; the merge parent is re-derived above
- Note: round-count: this is round 11, and fix-review.md owes a re-cut from the fourth round. This round's delta is a main merge with two test-file resolutions. Carry: dismissed: the rounds are driven by main merges re-heading the PR, and the production diff has carried merge verdicts since 6a354d0ed5
