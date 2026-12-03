Fix review: merge ea3812dffb3b85571ed2e25db5e637a0a81c417b

bus-nonce: 172746a5744d1cd7d35ef75dae0acbed

## Evidence

- RESULT: re-fire review. The earlier verdict (probe/rev-4023-rev4023-, tip d4c5aa5651fa) reviewed head 0e98c4d7de91f564fd3349f4ae93bc60b7d2bb68 and returned merge with no findings and no block, so no finding is owed resolution. This review covers `git diff 0e98c4d7de ea3812dffb` and whether that verdict carries.
- RESULT: the delta is one commit, ea3812dffb, a merge of origin/main (7c9ffb609d, bringing #4006) into the branch. Its tree e738f2c107 equals `git merge-tree --write-tree 0e98c4d7de 7c9ffb609d`, so it is a clean automatic merge with no hand resolution (ev/delta.txt).
- RESULT: the PR's own diff is unchanged. Three-dot `git diff 5b5d86ff38...0e98c4d7de` and `git diff 7c9ffb609d...ea3812dffb` are byte-identical (7 files, 311+/90-), and `git range-diff` marks every commit `=`. By fix-review.md the earlier verdict carries while the PR's own diff is unchanged.
- RESULT: self-tests at the new head match the earlier figures: ledger 127/0, orchestrator_tick 410/0, owed_unactioned 61/0, open_driver 114/0 (ev/selftests-head.txt).
- RESULT: re-proved two mutants at the new head: mut:probe (ledger, 3 failed) and mut:carrymemo (tick, 1 failed). Both KILLED (ev/mutants.txt).
- RESULT: `git merge-tree --write-tree origin/main ea3812dffb3b85571ed2e25db5e637a0a81c417b` at origin/main 1951a954a9 exits 0 with no conflict (ev/merge-tree.txt).
- RESULT: CI. `merge_train.py classify ea3812dffb3b85571ed2e25db5e637a0a81c417b --pr 4023` printed `GREEN ea3812dffb3b85571ed2e25db5e637a0a81c417b pending: none red: none` and exited 0 (ev/classify.log). The earlier verdict's `pending-ci: gate` and its policy-docs red are therefore settled at this head, and no owed red remains to answer.
