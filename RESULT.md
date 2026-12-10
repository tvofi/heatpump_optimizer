head=3aa5b90e179823deefffdde8253a921d80c270fe
target=3aa5b90e179823deefffdde8253a921d80c270fe
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=e01a9a31f6dade811ef842c1f8bb62a31300f246
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 steps selected by selftest_scope.py select (all rc 0; prepr, open-pr, pr-args, beatd, update-pr first failed in my harness for a missing bg/lib.sh launcher, then passed rc 0 after rerunning the launch step)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (merged tree equals PR head tree). run.sh final line: 40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT (tests/arch_score.py, tests/ha_contract.py). owed-reds printed: tests / closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing; validate / validate-hacs (and possibly more above the tail).
