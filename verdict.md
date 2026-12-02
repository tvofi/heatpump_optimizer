Fix review: merge 7144d7884c98a7a61d14a50f4db0e3dd42a25e7e

bus-nonce: 07104b2fbcd8a0da922f6310448868af
pending-ci: tests / mutation-pins (1), tests / mutation-pins (2), tests / mutation-pins (3), tests / mutation-pins (4), tests / mutation-pins (5), tests / mutation-pins (6), tests / mutation-pins (7), tests / mutation-pins (8), tests / mutation-pins (9), tests / mutation-pins (10), tests / mutation-pins (11), tests / mutation-pins (12)

## Scope

Round 10 on #3907. This is a delta review under fix-review.md step 12, over ed81004e79..7144d7884c. The delta is `20f00216ac` plus `7144d7884c`, which merges it onto ed81004e79. The tree of `7144d7884c` is identical to the tree of `20f00216ac` (bd117a7552). The diff changes exactly one line: `tests/features_frozen_budgets.json` `lines` goes from 106609 to 106540 (`ev/delta.diff`). It touches no `custom_components/` path, so the review is not widened.

## Prior finding

- Resolved: the previous verdict blocked `tests-red` because a cap of 106609 sat over a `tests/features.py` of 106540 lines. That made the `null control (laundering)` check in `tests/entities.py` fail. At the head the cap is 106540, and `tests/features.py` also has 106540 lines (`wc -l`, and `count("\n")` in the harness).

## Findings

- Note: root-cause-unanswered: tests / fast (3.14): the `1/4` shard red at ed81004e79 (`null control (laundering)`) is in the owed-reds set. The body's `## Red checks` does not answer it. The cheaper detector is a `features_freeze.py --record` (or `tests/entities.py`) run on a merge that conflicts in the freeze manifest. Paperwork, so it does not block (C5). Carry: dismissed: paperwork note resolved at merge (card C5), the repair itself is this head
- Note: stale-body: the body's head line for ed81004e79 still says the manifest conflict was "resolved to main's file" with `HOLDS`. It does not record that `20f00216ac` re-records `lines` down to 106540. Carry: dismissed: paperwork, the commit message of 20f00216ac carries the reason
- Note: round: this is round 10 on #3907. fix-review.md owes a re-cut from the fourth round. Carry: dismissed: orchestrator's call per fix-review.md, not a code defect

## Evidence

- RESULT head=7144d7884c98a7a61d14a50f4db0e3dd42a25e7e (`ev/HEAD.txt`), which is the live head per `gh api pulls/3907` (author `hpo-author[bot]`).
- RESULT mutation of the delta: I reverted the cap to 106609 and planted a 2-line growth (106542). `budget_raise_gate.file_raises` reports no `lines` raise: `lines-raise-seen= False`, so the laundering control fails. At the head's 106540 it reports `True`. The down move 106609 -> 106540 itself reports no raise (`[]`), so it is routine under the gate's MAX rule (`ev/laundering_repro.txt`).
- RESULT `features_freeze.tree_refusals` at the head: `[]`. A planted cap of 106539 is refused on `lines:`, so the cap is tight, not loose.
- RESULT metric earned (step 14): the move is down to the measured `tests/features.py` line count. That file is 69 lines below main's 106609 because of this branch's own net change, not because of an instrument edit.
- RESULT merge-tree origin/main(95e30c6d40) head: exit 0. The tree equals the head tree, so the head contains main (`ev/merge_tree.txt`).
- RESULT VERSION, manifest version and RELEASE_NOTES.md: untouched by the three-dot diff against the merge base (`ev/version_files.txt`, empty).
- RESULT classify: 30 runs from 16:07 to 16:40 UTC, all `WAIT 7144d7884c98a7a61d14a50f4db0e3dd42a25e7e pending: gate red: none` rc 3 (`ev/classify.log`). The classify line names no context after `pending:`. The `pending-ci:` line therefore lists the in-flight `tests / mutation-pins` shards that the check-runs API shows (`ev/check_runs.txt`). Every `tests / fast (3.14, n/4)` shard concluded `success` at this head, including the `1/4` shard that was red at ed81004e79.
- RESULT `tests / mutation` red: this is in `merge_train.py owed-reds` (`ev/owed_reds.txt`). It is answered by naming the killed-unpinned case: the mutation-autofix `mutation-pins` shards are in flight (ci-autofix.md). The diff writes no production line, so it draws no mutant of its own.
- RESULT `tests / nightly-status` red: not in owed-reds, so no answer is owed.
