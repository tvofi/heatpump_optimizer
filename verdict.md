Fix review: merge efee1520370329f72624ff0ec731b0e610ba4dd9

bus-nonce: c3a013eb3cc4c1f4900abe3ef4495206
pending-ci: gate

Round: 3. This is a delta review (tvofi 2026-11-09) of the head after two blocked verdicts at c97af6895f8da698a441ceb03da5d4c8a272505a (probe/rev-4036-rev4036- and probe/rev-4036-ec2ff3bb), each `mutation-survivors`. The delta `git diff c97af6895f8da698a441ceb03da5d4c8a272505a efee1520370329f72624ff0ec731b0e610ba4dd9` is two commits:
- a159ea3490, the PR's own change: 34 added check lines in the self-tests of roster_queue.py, cloud_dispatch.py and roster_edit.py, with no production line changed (`ev/own-delta.diff`).
- efee1520, a merge of origin/main a403cf39. Its only conflict was roster_lib.py `_self_test`, resolved by keeping both sides: the PR's tree-gate checks and main's branch_of check, with nothing dropped (`ev/merge-resolution.diff`).

The delta touches no `custom_components/` code, so the review does not widen.

## Evidence

- RESULT: prior block M11 (check_op triage gate deleted) is resolved, KILLED at this head. `roster_queue --self-test` rc 1 with FAIL `(b) check_op: a carry citing a REJECT ruling is refused by the triage gate` and FAIL `(b) enqueue refuses a carry citing a REJECT triage ruling` (`ev/mut-rerun.txt`, driver `ev/mut-rerun.py`).
- RESULT: prior block M12 (check_op privacy gate deleted) is resolved, KILLED. `roster_queue --self-test` rc 1 with FAIL on both privacy-gate checks: the carry and the resume value.
- RESULT: prior block M3 (stage_refusal refusing every role on a finished stage) is resolved, KILLED. `cloud_dispatch --self-test` rc 1 with FAIL `dispatch null: a finished stage refuses only the fixer ...`.
- RESULT: the prior residual M6 (move-finding self-move refusal deleted, which was dismissed in that review) is now KILLED as well. `roster_edit --self-test` rc 1 with FAIL `move-finding: refused when source and destination are one group ...`.
- RESULT: each new check has a null that passes on the unmutated head: an ACCEPT citation, a scrubbed path, the non-fixer roles and a probe for a done group.
- RESULT: clean self-tests at the head, all rc 0 (`ev/selftest-*.log`): roster_lib 131 checks, 0 failed; roster_edit 327/0; roster_queue 114/0; cloud_dispatch 200/0.
- These counts are re-derived here at this head. Against the prior review's figures, roster_edit is +1 and roster_queue +7, matching the delta's added checks. roster_lib is +1 from main's branch_of check, which the resolution kept. cloud_dispatch is +7: +1 from this delta and the rest from the main merge (cloud_dispatch.py is in the merge's diff from main). I did not compare these against the PR body's quoted self-test figures.
- RESULT: `git merge-tree --write-tree origin/main efee1520370329f72624ff0ec731b0e610ba4dd9` exited 0 with no conflict (`ev/mergetree.txt`).
- RESULT: policy currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT: VERSION, the manifest, RELEASE_NOTES.md, tests/golden/claimed_drift.txt and card_claimed_drift.txt are untouched in the three-dot diff.
- The prior reviews' killed mutants M1, M2, M4, M5 and M7 to M10 are in production code this delta leaves unchanged, so I did not re-take them. The finder's harness is none (an instrument group), as before.
- The review packet was rendered at this head (`ev/review-packet.md`). Refusals: none. carry_audit: 2 items, 2 routed.
- CI: `merge_train.py classify efee1520370329f72624ff0ec731b0e610ba4dd9 --pr 4036` printed `WAIT efee1520370329f72624ff0ec731b0e610ba4dd9 pending: gate red: none` (rc 3) on every read from 14:20 to 15:01 UTC (`ev/classify.txt`), so the verdict carries `pending-ci: gate`.
- In the packet's digest, `tests / nightly-status` reads failure. That check is outside the `owed-reds` set (`ev/owed-reds.txt`), so no answer is owed. The digest's `gate` failure is the aggregator, which classify still reads as pending with no red.
