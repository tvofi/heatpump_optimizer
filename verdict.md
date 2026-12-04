Fix review: merge 258b50511488628b99a512b6032964ce0107fa4d

bus-nonce: 859b4a40837fbee84b5e70c431bc818f
pending-ci: gate

## Scope

Round 10 on #3907. This is a delta review under fix-review.md step 12, over `git diff ed81004e79 258b505114`. `review_carry.py ed81004e79 258b505114` prints `FRESH-REVIEW` (`ev/review_carry.txt`). The first-parent range (`ev/range_first_parent.txt`) holds two `github-actions[bot]` `ci: pin killed mutants` commits, 9d313a333f and a889657696, which only add `tests/mutation_ledger/killed_by/` files. It also holds main merges 7144d7884c, 4bcd9eea76 and 8d25d2c564, the hand-resolved 9fe9463440 (via 880305b8f2), and the clean main merge 258b505114. The production delta is main's own code, so the review is not widened.

## Evidence

- RESULT head=258b50511488628b99a512b6032964ce0107fa4d (`ev/HEAD.txt`).
- RESULT merge-tree origin/main head: exit 0, no conflict (`ev/merge_tree.txt`). The head's merge-base with origin/main is main's tip 2747609a02.
- RESULT prior block at ed81004e79 (probe/rev-3907-71c52095, `tests-red`): the `lines` cap sat 69 above `tests/features.py`. It is resolved. At this head the cap is `lines` 106383, and `tests/features.py` has 106383 lines. `ev/laundering_repro.txt` re-runs entities.py's laundering null control through `budget_raise_gate.file_raises`. With a two-line plant against the head cap the output is `lines-raise-seen=True`. The control at the old defective cap 106609 gives `False`.
- RESULT brief item 1: `features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc 0 (`ev/features_freeze_check.txt`). The `lines` cap 106383 is below main's 106452 and below both sides of the conflict (branch 106540, main-at-merge 106452). It equals the measured length. No cap is raised.
- RESULT brief item 2: three-dot against origin/main (`ev/budgets_threedot.txt`). `tests/features_frozen_budgets.json` differs only in `lines` 106452 -> 106383, which is the branch's own `tests/features.py` diff (+13 -82). `tests/structure_budgets.json` moves `class_excess_loc` 17045 -> 17040 and `in_function_copies` 11 -> 10. Both are decreases, the `LEDGER-MERGE` driver resolved them (`ev/remerge_diffs.txt`), and the gate measures them.
- RESULT brief item 3: the branch's own diff under `custom_components/` at ed81004e79 against the same diff at this head differs only in hunk offsets, index lines and context lines (`ev/own_prod_diff_delta.txt`). No added or removed production line differs. The path-set delta (`ev/own_diff_paths_delta.txt`) is the bot's mutation-ledger pins, two re-hashed ledger names, and test files. The one non-trivial hand resolution beyond the manifest is in 9fe9463440, in `tests/features_plan.py`. The PR's local `_t2_coord` copy is replaced by an import of `plants._t2_coord`, which main added to `tests/plants.py:166` with the same body (`FakeEntry` for `_DsFakeEntry`). This is a test fixture dedupe that main's copy refusal requires. It is not a behaviour change.
- RESULT CI at this head (`ev/check_runs.txt`, `ev/classify.log`): `merge_train.py classify --pr 3907` printed `WAIT 258b50511488628b99a512b6032964ce0107fa4d pending: gate red: none` (rc 3) on every run from 02:16:53 to 02:46:56 UTC, at 60 s spacing. A second `gate` run (144776242974) is queued after the first concluded failure. In flight: `tests / closures` and the `tests / mutation-pins` shards. `tests / fast (3.14)` 1/4 to 4/4 are all success, and 1/4 was the prior block's red. The relay posts this verdict only once CI is green at this head.
- RESULT `tests / mutation` red: the killed-unpinned case, answered by naming it. The `mutation-pins` autofix shards are in flight (ci-autofix.md), and two bot pin commits already landed in this range.
- RESULT `tests / nightly-status` red: not in `merge_train.py owed-reds`, so no answer is owed.
- RESULT PR head per `refs/pull/3907/head` is 258b50511488628b99a512b6032964ce0107fa4d, the head measured here.

## Notes

- Note: round: round 10 on #3907. fix-review.md owes a re-cut from the fourth round, and the orchestrator holds that.
