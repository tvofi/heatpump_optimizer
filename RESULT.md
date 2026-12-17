head=e2a25025a041b3cf662b4db176c35ca76f48ab38
target=e2a25025a041b3cf662b4db176c35ca76f48ab38
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=5060daba51884f1fc4fa56d091f4252b70686da2
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 42 scoped out. (run.log tail: 4 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN; no FAIL lines)
selftests rc=0 51-line scope (50 steps selected by selftest_scope.py select, plus launch/unread; all rc 0 in the replay except verdict-bus). NOTE: verdict-bus (bus.sh --self-test) failed once in the replay (rc 1, "FAIL null control: a dead holder's lock is taken over and released (P354)", 1 of 261 checks) while run.sh, structure, lints and other self-tests ran beside it; re-run ALONE on the idle box it passed (rc 0, 261 checks, 0 failed). rc above is the alone-run's; treat the first-run red as a load flake candidate.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
(owed-reds output is in the seat's log, printed for the record only; merge-base of main with head equals the merged tree, so main was already contained.)
TOKENS input_tokens=126 output_tokens=25162 cache_creation_input_tokens=169874 cache_read_input_tokens=4323389 turns=65
METER started=2026-12-17T21:26:36Z finished=2026-12-17T22:08:08Z wall_s=2492 logs_bytes=826225 model=claude-sonnet-5-5
