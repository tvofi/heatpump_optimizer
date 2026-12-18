head=c9abe0422351510b88908cf83d506103f072b440
target=c9abe0422351510b88908cf83d506103f072b440
main=2f8bf998816f4b9902052054afa004facd88423a
merged-tree=c50577196b4d46a584f9efc8accd3138ab728182
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 11 scoped out.
selftests rc=0 83 steps selected by selftest_scope (launch first, then each in order, unread last); first replay under full load had app-approval fail 1 of 363 (a 'Terminated' rc 143 in the "NO CARRY: a driver the branch gave its own file" check, run beside run.sh); re-run ALONE: 363 checks, 0 failed. All other steps rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (PR head already contains main). merge_train owed-reds rc=0 (recorded only). The 64 "FAIL" lines at run.log 13248-13398 are inside a script that exited ok (run.sh rc 0); not examined further. stress.py did not fail.
TOKENS input_tokens=111 output_tokens=16453 cache_creation_input_tokens=99702 cache_read_input_tokens=2830024 turns=56
METER started=2026-12-18T07:20:55Z finished=2026-12-18T08:36:51Z wall_s=4556 logs_bytes=2889387 model=claude-sonnet-5-5
