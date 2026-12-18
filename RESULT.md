head=e5e85b5613378f09cd7c8127ab55fe9fe38a0bc5
target=e5e85b5613378f09cd7c8127ab55fe9fe38a0bc5
main=c98544d0236123eb73d1920b19c518d5f5190dc8
merged-tree=1db9f931843fe96668674f9101562d3dcac9abb5
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out.
selftests rc=0 83 selected steps by selftest_scope.py (SCOPED -- 83 step(s) run), replayed from governance.yml with launch first. First replay: all rc 0 except verdict-bus (1 check, "null control: a dead holder's lock is taken over", under load beside run.sh) and the five detached waiters prepr/open-pr/pr-args/beatd/update-pr (my replay omitted selftest-scope.txt, so launch started none: replay fault). Re-run with the scope file written, launch first: verdict-bus, prepr, open-pr, pr-args, beatd, update-pr, unread all rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS

Notes: head already contains origin/main (merge "Already up to date"). run.log holds 64 lines tagged FAIL (e.g. "FAIL a3:roster", "FAIL a16:debug_inline"); each is a planted-fault demonstration followed by an "ok" line asserting it fails; run.sh rc is 0 and its tail reports PASSED. stress.py ran alone inside run.sh and passed. The worker restarted once mid-run; run.sh and the waiter steps were re-run from the start.
TOKENS input_tokens=203 output_tokens=27542 cache_creation_input_tokens=134885 cache_read_input_tokens=4732413 turns=103
METER started=2026-12-18T19:35:42Z finished=2026-12-18T21:28:39Z wall_s=6777 logs_bytes=2935063 model=claude-sonnet-5-5
