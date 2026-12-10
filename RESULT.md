head=fa44aa5f544bd9b2bd4e840c942d54643d820639
main=d7892d1cd28c67321a1a51682a55765ad5fde7b4
merged-tree=f354fb77d96a0caa341afb2f12b71954e268fd35
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 3 scoped out. (summary: 39 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN)
selftests rc=0 selftest_scope.py select --base origin/main chose 81 steps (SCOPED); ran those steps from governance.yml's instrument-self-tests job via a local runner (launch + every chosen step + waiters), all rc 0; unread-status check rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main into head was clean (no conflicts). owed-reds rc=0 (printed only). GOLDEN_REF=merge-base 6ece58f66e. Lines "FAIL hb:positive_control" / "FAIL hb:changed_save" in run.log are inside scripts that exited 0 (heartbeat harness cases). Self-test runner ran untraced (SELFTEST_TRACE empty), so the read-set drift step was not run.
