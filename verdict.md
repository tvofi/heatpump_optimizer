Fix review: merge 7144d7884c98a7a61d14a50f4db0e3dd42a25e7e

bus-nonce: rev3907-1796237192
pending-ci: tests / mutation-pins (1), tests / mutation-pins (6), tests / mutation-pins (7), tests / mutation-pins (8), tests / mutation-pins (9), tests / mutation-pins (10), tests / mutation-pins (11), tests / mutation-pins (12)

## Scope

Round 10 on #3907. This is a delta review under fix-review.md step 12, covering ed81004e79..7144d7884c. The prior verdict at ed81004e79 was `blocked tests-red` (probe/rev-3907-71c52095). The delta has two commits. The first is `20f00216ac`, a child of ed81004e79, which changes one file, `tests/features_frozen_budgets.json`, moving `lines` from 106609 to 106540. The second is the head, `7144d7884c`, which merges `20f00216ac` into ed81004e79 and adds no further change: `git diff ed81004e 7144d788` is that one-line hunk. There is no `custom_components/` delta, so the review is not widened.

## Prior finding

- Resolved: tests-red, the laundering null control at `tests/entities.py:45748`. At the head the cap is 106540, and `tests/features.py` has 106540 lines, so the cap now equals the measured file. That is the repair the prior block named. It is a re-record down, which is routine under the gate's `max` rule. Because the cap now equals the file, the movement is earned and is not `metric-gamed`.
- Reverting the fix brings the failure back. With the cap put back to 106609, `budget_raise_gate.file_raises` sees no `lines` raise for a two-line plant (`lines-raise-seen=False`). At the head's 106540 it sees one (`lines-raise-seen=True`). Output in `ev/laundering_repro.txt`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: `ALL 2851 ENTITY CHECKS PASSED`, exit 0 (`ev/entities_head.txt`). In CI, all four `tests / fast (3.14, n/4)` shards are green at this head.

## Notes

- Note: round: this is round 10 on #3907. fix-review.md owes a re-cut from the fourth round.
- Note: stale-body: the `## Head` paragraph for `ed81004e79` still says the features_frozen_budgets.json conflict was "resolved to main's file". The body does not describe `20f00216ac`'s re-record to 106540.
- Note: root-cause-unanswered: tests / fast (3.14, 1/4) at ed81004e79. The laundering red is in the owed-reds set, and the body's `## Red checks` has no entry for it. A cheaper detector would have caught it: `tests/entities.py`, or comparing `lines` against `wc -l tests/features.py`, on any merge that conflicts in the freeze manifest.

## Evidence

- RESULT head=7144d7884c98a7a61d14a50f4db0e3dd42a25e7e (`ev/HEAD.txt`). This is the PR's live head per `gh api pulls/3907`.
- RESULT merge-tree origin/main (fabf5a1f54) head: exit 0 (`ev/merge_tree.txt`). The head is behind main but merges cleanly.
- RESULT `dev/audit/harnesses/features_freeze.py --check` at the head: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/features_freeze_check.txt`).
- RESULT review packet: no refusals, no advisories. carry_audit at the head: 3 finding items, all routed.
- RESULT `tests / mutation` red: this is the killed-unpinned case, answered by naming it. The mutation-autofix `mutation-pins` shards are in flight (ci-autofix.md). `tests / nightly-status` red: it is not in `owed-reds` (`ev/owed_reds.txt`), so no answer is owed.
- RESULT classify: `WAIT 7144d7884c98a7a61d14a50f4db0e3dd42a25e7e pending: gate red: none`, rc 3, polled 18:54 to 19:25 UTC (`ev/classify.txt`). The pending contexts, read from the check-runs API, are the `tests / mutation-pins` shards 1 and 6 to 12 (`ev/check_runs.txt`). The review is complete, so the verdict carries `pending-ci:`.
