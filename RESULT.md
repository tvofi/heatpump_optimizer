head=b02e4ceab2b51281f65d295282629b902233273e
target=b02e4ceab2b51281f65d295282629b902233273e
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=262b4906673339ef4b51f9a4a9291e8717722e8f
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out. (40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN)
selftests rc=0 selftest_scope.py select --base origin/main --head HEAD: MODE: SCOPED -- 82 step(s) run (+launch, unread); all 84 steps rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: PR head was live (LIVE == HEAD); origin/main merged cleanly (already up to date). No gate FAIL lines. merge_train.py owed-reds (print only): arch-score, budget-raise-gate, codeql x3, gate, governance/env-matrix, governance/policy-docs, tests/coverage-ratchet, tests/fast (3.14), tests/mutation, tests/typing, validate-hacs.
