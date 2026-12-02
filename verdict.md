Fix review: merge cc440faccaffe9f0a324a9c601e70b9e2d53dd1e

bus-nonce: rev4010-1796249643
pending-ci: gate

## Evidence

- Round 2, scope delta over the reviewed head 480e901951b0920d7796a73ccb9d4f22cf4e4fdd (review packet `## Review scope: delta`). The delta is one commit, cc440facca, a merge of origin/main 7c9ffb609d into the branch. `review_carry.py 480e9019 cc440fac` prints `CARRY` ("0 of 1 branch-only commit(s) are non-merge"). The branch's own three-dot diff at this head is byte-identical to that at the reviewed head (ev/own_diff.txt): 3 files under dev/ with no custom_components/ line. The production lines the delta brings in are main's (#4006, #4011), not this PR's, and the PR's harness does not change them, so the scope does not widen.
- Previous finding resolved: the round-1 block was C8, a red gate from `governance / policy-docs` `machinery_ratchet.py --check` `FAIL target nonproduction_merges 454 <= 430 + band 5`, which also failed at origin/main. #4012, merged in this delta, re-anchored that target. At this head the check prints `ok   nonproduction_merges 453 <= 454 + band 5` (ev/machinery_ratchet.txt).
- Merge with main: `git merge-tree --write-tree origin/main cc440fac` rc=0, no conflict (ev/merge_tree.txt); origin/main is 7c9ffb609d, which is this head's merge base.
- Roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Figures re-derived at this head (ev/head_recorded.txt): recorded ratio 1.634..2.959 (median 2.712), above 1.5 on 96 of 96, min-ratio 3.170, spread 6.93, within 0.2 on 0 of 96, ERRORS 0. These equal the body and round 1. The round-1 mutants (M1 repricing removed: killed; M3 null unwired: killed) carry, because the harness file is unchanged.
- VERSION, manifest, RELEASE_NOTES.md and tests/golden have no change in the branch's own three-dot diff. RELEASE_NOTES.md appears in the two-dot delta only because of main's v10.1.16 stamp.
- CI: `merge_train.py classify cc440faccaffe9f0a324a9c601e70b9e2d53dd1e --pr 4010` printed `WAIT cc440faccaffe9f0a324a9c601e70b9e2d53dd1e pending: gate red: none` on every run from 22:23 to 22:53 UTC (ev/classify_poll.txt). No required check is red, so no `## Red checks` answer is owed. `review_packet.py` refused with `introduced-red: unreadable` because `instrument-self-tests` was in_progress at render time; classify decides. The relay posts this verdict once the gate is green at this head.
- The previous round's `tests / nightly-status` red is outside the owed-reds set (ev/owed_reds.txt).
