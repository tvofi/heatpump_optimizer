head=13ab81c67c0c2ba8171a13a59ce3ddc04d118dd9
target=13ab81c67c0c2ba8171a13a59ce3ddc04d118dd9
main=734967f4b4c46e93318711bd9c53f6f3cd439a50
merged-tree=595c21797d043458794fb8d09c23c54575d3e155
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 5 scoped out. (40 test script(s) passed; 4 scoped out and not run)
selftests rc=0 83 steps selected by selftest_scope.py select --base origin/main, all rc 0 (first replay: the five slow waiters prepr/open-pr/pr-args/beatd/update-pr failed only because my replay had not written $RUNNER_TEMP/selftest-scope.txt for the launch step; replay fault, re-run with it written: all five rc 0, unread rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (head already contains main). merge_train.py owed-reds rc=0 (log /tmp/L/owed.log). stress.py passed inside run.sh alone-on-box phase; no FAIL lines other than expected negative-control prints.
TOKENS input_tokens=91 output_tokens=13231 cache_creation_input_tokens=76033 cache_read_input_tokens=2828233 turns=46
METER started=2026-12-19T01:00:42Z finished=2026-12-19T02:33:14Z wall_s=5552 logs_bytes=2954027 model=claude-sonnet-5-5
