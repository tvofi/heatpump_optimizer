Fix review: merge 34959205ec0532bb399efc0394eca316b9dd1efa

bus-nonce: 2f6aa6b2a12985421994c855304bb658

Round: 3

The tree is the reviewed head. A diff of 34959205ec0532bb399efc0394eca316b9dd1efa against itself is empty. The body was patched after the blocked verdict. This round re-measured the carry and the six mutants.

## Evidence

The prior block, own-group carry, is resolved. fixer.md allows an own-group carry that names an orchestrator ruling, or a split the approved plan names. The live body names the orchestrator ruling under mandate 6893738184 recorded in comment 7511079355: part (2), the churn_guard back-off, is split and dispatched from main once pull request 4127 merges. Comment 7511079355, author tvofi, 2026-12-08T08:34:36Z, is that text. Pull request 4127 is open at 235d667b493eca8fe57fe2e7d82a5ee7abebc540. The re-apply script the ruling names is in BLOCKED.md on handoff-wip/r11-ci-rate-budget at 8421cecbee7675724895ec68b911ea5d6c7a6ac2. The roster carry on origin/handoff/audit-r11-roster at 677034b1cc05828d06e60fe323dc0605d59038f8 still holds the item; its text predates the comment citation, and the body is the newer copy. The precondition is pull request 4127 merged, then a build from main in the churn guard and its self-test, to the shape stated in the body.

RESULT self-tests at 34959205ec0532bb399efc0394eca316b9dd1efa, unmutated: cloud_dispatch self-test 252 checks, 0 failed; gh_read self-test 181 checks, 0 failed.
RESULT mutants: SURVIVED NULL; KILLED mint_flag, record_ignored, go_oldest, fnf_none, label_default, rw_last_status. rw_last_status failed the check that of two status lines the last decides.
RESULT checks: no check-run on this commit has a failure conclusion. gate, tests / fast (three shards), tests / closures, tests / mutation, pr-contract / pr-contract, budget-raise-gate / budget-raise-gate and tests / nightly-status are success.
RESULT merge-tree: git merge-tree --write-tree origin/main HEAD exits 0. origin/main is 1138563fc038c9e18ecd33270189324546816b37. Merge base is 578ebe43c3ae3fdf1151e2404b1c6bec9457598f. The roles diff against origin/main is empty. VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched.
RESULT enumeration: the brief's grep hits the modules the body dispositions, plus those modules' instrument notes and self-tests. churn_guard.py is not in this tree.

## Findings

- none
