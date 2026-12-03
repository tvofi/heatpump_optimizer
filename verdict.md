Fix review: merge 17f78e85e38048960729583f140d9ba90cb0e786

bus-nonce: 0fcaa331c0dc8ff89e3b1d94d7020b47

## Evidence

Round: re-fire. Review scope: `git diff 3bb4a36d0c308cde42165d47d2da674ab90e85e4 17f78e85e38048960729583f140d9ba90cb0e786` and the earlier verdict's findings (probe/rev-4017-rev4017-, be32b5877f7d).

- RESULT: the earlier verdict at 3bb4a36d0c30 was `Fix review: merge` with no findings, so no finding is open to resolve.
- RESULT: the new head 17f78e85e380 is one merge commit of origin/main (7c9ffb609dca) into 3bb4a36d0c30. Its tree 62f17e6cd6b3 equals `git merge-tree --write-tree 3bb4a36 7c9ffb6`, so the merge is clean and carries no hand resolution (ev/merge-tree.txt).
- RESULT: the PR's own diff from its merge base is byte-identical at both heads: 8 files, +90 -61 (ev/diff-stat.txt). The earlier verdict's mutation, figure, budget and payment checks therefore still apply to this diff, by fix-review.md.
- RESULT: re-run at this head. `loop_ledger.py --self-test` exits 0 with `0 failed` (ev/selftest.txt). In `policy_lint.mjs --budgets`, defect-root-cause measures 151/151 lines and 1865/1865 tokens, root-cause 81/81 and 985/985, proposal-triage 43/43 and 616/616. `rules_sync.mjs --check` prints RULES-SYNC ok (ev/budgets.txt).
- RESULT: `git merge-tree --write-tree origin/main 17f78e85e38048960729583f140d9ba90cb0e786` against origin/main 1951a954a9f0 exits 0 with no conflict (ev/merge-tree.txt). A three-dot diff of VERSION, RELEASE_NOTES.md, the manifest and tests/golden/ is empty.
- RESULT: review packet. Refusals: none. CARRY-AUDIT: 0 finding items. FIGURES: 4 resolved, 1 not verified, 0 refused. The earlier reviewer re-derived the body's figures against an unchanged diff (ev/review-packet.md).
- CI: `merge_train.py classify 17f78e85e38048960729583f140d9ba90cb0e786 --pr 4017` exited 4 (ev/classify.log): `APPROVAL-OWED 17f78e85e38048960729583f140d9ba90cb0e786 2 budget raise(s), first .claude/workflows/policy_budgets.json: files.dev/governance/roles/proposal-triage.md: 42 -> 43 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request`. By the brief, the head is judged GREEN.
- Red checks (owed set, ev/owed-reds.txt): `budget-raise-gate` is red by design until the owner approves, and the body answers it. `gate` is red only because of it: both gate job logs print `FAIL budget-raise-gate / budget-raise-gate` and nothing else (ev/gate-log-tail.txt). `governance / policy-docs` is green at this head. `tests / nightly-status` is red but outside the owed set, so it needs no answer (ev/checks.txt).
- Policy approval: the diff changes code-owned policy and raises a cap. It merges only on the owner's approving review or under a budget-raise mandate in force. This verdict is not that approval.
