head=f8901965bbf92d41bd6aec00a21392757f2f4d77
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=5f30db3b04e3c1d84a80d4d6c239ab76f09013e8
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out. (33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN)
selftests rc=0 83 step(s) run (launch + the 82 scoped by selftest_scope.py select --base origin/main --head HEAD); 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: run.sh's log carries FAIL-prefixed lines (a3:roster, a3:orjson) inside test output; the script exits 0 and they are not failing rc.
owed-reds printed (rc=0), see the merge_train owed-reds output (not gated).
METER started=2026-12-12T19:11:58Z finished=2026-12-12T20:10:03Z wall_s=3485 logs_bytes=2698131 model=claude-haiku-5-5
