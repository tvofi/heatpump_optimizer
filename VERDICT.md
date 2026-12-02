Fix review: blocked ed81004e799cfb625df23876c457a1f6087c68b7 tests-red: the main merge's hand resolution of tests/features_frozen_budgets.json keeps main's lines cap 106609 over a tests/features.py of 106540 lines, so entities.py's laundering null control fails and the required tests / fast (3.14, 1/4) is red

bus-nonce: 71c520957912f4969ef203503e58d39f

## Scope

Round 9 on #3907. This is a delta review under fix-review.md step 12, covering 909299b612..ed81004e79. `review_carry.py` prints `FRESH-REVIEW` because `ed3d797fe7` is not the automatic merge of its parents. The branch-only commits are `ed3d797fe7` (merge of main 95e30c6d40) and `ed81004e79` (`tests/boost_duration.py`'s closure gains `approach.py`). The merge differs from `git merge-tree --write-tree 909299b612 95e30c6d40` only in `tests/features_frozen_budgets.json`, which is the one conflicted path. No production line is hand-resolved. The `custom_components/` delta is main's own code, so the review is not widened.

## Block

- `tests/features_frozen_budgets.json` at the head has `lines` 106609, which is main's figure, and `spans` equal to both parents' 254 ids (checked as sets: union minus head and head minus union are both empty). `tests/features.py` at the head has 106540 lines: the base was 107127, the branch took off 69 and main took off 518. On main (106609/106609) and at the prior head (107058/107058) the cap equals the file. At this head the cap sits 69 lines above the file.
- `tests/entities.py:45748`, "null control (laundering)", appends a two-line plant to `features.py` (106542 lines) and requires `budget_raise_gate.file_raises` to report a `lines` raise. Against a cap of 106609 it reports none, so the check fails. CI log: `1 of 2851 ENTITY CHECKS FAILED`, failing that check (`ev/fast1_tail.txt`).
- Reproduced with `file_raises` directly (`ev/laundering_repro.txt`). With cap=106609 the output is `lines-raise-seen=False`. Control, cap=106540: `lines-raise-seen=True`.
- Repair: re-record `lines` to 106540 (`features_freeze.py`'s recorder). That moves the cap down, which is routine under the gate's `max` rule. `features_freeze.py --check` prints `HOLDS` at the head, because the cap is a maximum, so it does not detect this.

## Notes

- Note: round: this is round 9 on #3907; fix-review.md owes a re-cut from the fourth round.
- Note: root-cause-unanswered: tests / fast (3.14): the red is in the owed-reds set and the body does not answer it. A cheaper detector exists: `tests/entities.py` on a merge that conflicts in the freeze manifest, or a re-record of `lines` as part of resolving that conflict.

## Evidence

- RESULT head=ed81004e799cfb625df23876c457a1f6087c68b7 (`ev/HEAD.txt`), which is the PR's live head per `gh api pulls/3907`.
- RESULT merge-tree origin/main(95e30c6d40) head: exit 0 (`ev/merge_tree.txt`). The head contains main's tip.
- RESULT prior block and findings at 909299b612: that verdict was `merge` with no open finding.
- RESULT `ed81004e79` closure commit: adds `approach.py` to `tests/boost_duration.py`'s closure. `tests / closure-scope` is green.
- RESULT classify: `WAIT ed81004e799cfb625df23876c457a1f6087c68b7 pending: gate red: none` rc 3 (`ev/classify.txt`). Pending: `tests / closures`, the `tests / mutation-pins` shards. I did not wait for CI to finish, because the block is on a failing test the shard already concluded, and I reproduced it.
- RESULT `tests / mutation` red: the killed-unpinned case. Answered by naming it: the mutation-autofix `mutation-pins` shards are in flight (ci-autofix.md).
- RESULT `tests / nightly-status` red: not in `merge_train.py owed-reds`, so no answer is owed.
- Every other check is success or skipped (`ev/check_runs.txt`).
