head=8db4f0d7a8f1fe9ebd05d9c2a0515798aa613723
target=8db4f0d7a8f1fe9ebd05d9c2a0515798aa613723
main=c98544d0236123eb73d1920b19c518d5f5190dc8
merged-tree=bf18f2fc4643ebbbdeac68c371741ce3044c38a7
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 11 scoped out. (34 test scripts passed, 10 scoped out and not run)
selftests rc=0 83 steps selected by selftest_scope.py; 78 in-line steps passed in the first replay; the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) failed there only because my replay omitted the scope step's selftest-scope.txt, and passed on a re-run with it (prepr 730s, update-pr 340s), plus unread rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=141 output_tokens=18144 cache_creation_input_tokens=90863 cache_read_input_tokens=2883219 turns=72
METER started=2026-12-18T19:42:26Z finished=2026-12-18T20:55:26Z wall_s=4380 logs_bytes=2887698 model=claude-sonnet-5-5
