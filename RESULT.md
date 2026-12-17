head=530c1fdbb6a6c0086e27c730d3aa75caf4caadfb
target=530c1fdbb6a6c0086e27c730d3aa75caf4caadfb
main=5d70fc9773fd0db5c7846595ab011c00f88266eb
merged-tree=cf33da9e0dfd7798020801b78c8fe1bc49d962dd
run.sh rc=0   MODE: SCOPED -- 31 script(s) run, 11 scoped out.
selftests rc=0 86 selected steps replayed per selftest_scope.py select (launch first, all waiters, unread last): 88 steps run, 0 nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: "FAIL" substring count in run.log: 73 (all negative-control output, no failing script). merge was "Already up to date" (head already contains origin/main). merge_train owed-reds rc=0 (print only). stress.py was SKIPPED by the scoped gate (no changed file in its closure). The "FAIL a3:*" lines in run.log are tests/entities.py negative-control fixtures printing the checker refusing planted bad input; the script and the whole run passed.
TOKENS input_tokens=99 output_tokens=12980 cache_creation_input_tokens=66124 cache_read_input_tokens=4685035 turns=52
METER started=2026-12-17T00:48:53Z finished=2026-12-17T01:54:19Z wall_s=3926 logs_bytes=2859894 model=claude-sonnet-5-5
