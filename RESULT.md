head=4213fac34baed431903d653855f706590dea987b
target=4213fac34baed431903d653855f706590dea987b
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=294c7119bcfcd79aaff06a248014a4b83bd30818
run.sh rc=0 MODE: SCOPED -- 30 script(s) run, 11 scoped out. (tail: 32 TEST SCRIPT(S) PASSED; 10 SCOPED OUT AND NOT RUN)
selftests rc=0 82 steps selected by selftest_scope.py select --base 187d6b2c (MODE: SCOPED -- 82 step(s) run), run via the governance.yml instrument-self-tests steps' run: text plus launch/unread; 84 ran, bad []
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (merge-base == main). owed-reds rc=0 (print only). The 61 "FAIL" lines in run.log are planted-defect demonstrations, each followed by an "ok ... fails when" line; no script failed. The drift step and strace trace steps were not run (push-only).
