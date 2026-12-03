Fix review: merge e0b5054c3e13c2df06dcf1cfb57049a1fd9ad440

bus-nonce: 6bdd8e01414d2e9fa1164d14160cc41d

Round 2, a delta review (fix-review.md step 12): the reviewed head is 1f895bc79fb7f4eb09184fea977f5f6563a751cc (verdict 9c7631a287fa on probe/rev-4022-rev4022-, not relayed for a malformed nonce); this head adds one commit, a merge of origin/main.

## Evidence

- RESULT: `git log 1f895bc7..e0b5054c` has exactly one branch-only commit, e0b5054c3e, a merge of origin/main 7c9ffb609d (#4006, #4012, the v10.1.16 stamp); `review_carry.py 1f895bc7 e0b5054c` prints `review_carry: CARRY` (ev/review_carry.txt).
- RESULT: the merge is unhand-edited: `git merge-tree --write-tree` of its two parents gives tree 3c07fa0e85, equal to the head's tree (ev/merge_resolution.txt).
- RESULT: the PR's own three-dot diff is byte-identical at both heads, the same five files (`loop_ledger.py`, `round_metrics.py`, `round_metrics_selftest.py`, `instruments/loop_ledger.py.md`, `delivery/4022.md`), so the round-1 evidence (mutation proof, null controls, class enumeration, structure, closure select) stands unchanged. The delta touches `custom_components/` only through main's own merged PRs, none of it this PR's code, so it does not widen the review.
- RESULT: `git merge-tree --write-tree origin/main e0b5054c` at origin/main 1951a954a9 exits 0, tree 4e5d9f7029 (ev/merge_tree.txt): merges cleanly.
- RESULT: cheap re-run at head: `loop_ledger self-test: 0 failed`, `round_metrics self-test: ok (with mutants)` (ev/selftests_at_head.txt).
- RESULT: round 1's `pending-ci: gate` resolved: the inherited `machinery_ratchet` target red on `governance / policy-docs` was cleared by #4012, which this merge brings in.
- CI: `merge_train.py classify e0b5054c --pr 4022` prints `GREEN e0b5054c3e13c2df06dcf1cfb57049a1fd9ad440 pending: none red: none`, rc 0 (ev/classify.log). No owed red is red, so no `## Red checks` answer is owed (ev/owed_reds.txt).
- RESULT: prior findings: neither is settled by this delta, which leaves the PR's own diff unchanged; both are re-carried below as round 1 carried them.

## Findings

- Follow-up: a surviving mutant on an added line, unchanged from round 1: in the new re-judged arm of `gate_reds`' cause in `tools/audit/seat/loop_ledger.py`, replacing `k = key(r)` with `k = r.get("pr")` fails no self-test check; one plant (a red with `pr=None` and an edit green at its head naming `pr=5` reads `#5`) would kill it. Behaviour at head is correct. Carry: R11-CLOSEOUT-CLEANUP
- Residual: the pre-existing `at_head` survivor (dropping the `r.get("head_sha") and` guard fails nothing, at head and at base 95e30c6d). Carry: dismissed: pre-existing at the base and near-equivalent (head_sha is always listed), under ruling (3)
