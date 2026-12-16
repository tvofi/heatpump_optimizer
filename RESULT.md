head=78b7158ed0dba6c13e21367883067845873762e6
target=78b7158ed0dba6c13e21367883067845873762e6
main=7c4763c024278bf0069601d5aa0c47791942471e
merged-tree=e4f2e9fdef7143c721a908b1e938b1e99276ba98
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 selected steps (launch, 76 gated steps incl. verdict-bus, prepr, open-pr, pr-args, beatd, update-pr, unread); see notes
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- merge of origin/main was "Already up to date" (main is an ancestor of head); merged tree = head tree.
- owed-reds (merge_train.py owed-reds) rc=0, printed only.
- run.sh first run: rc=1, "1 TEST SCRIPT(S) FAILED" = tests/stress.py (FAILED 765s at 21:11) while my self-test replay shared the box (unsound). Alone re-run under gate_lock lease label ciproxy with PYTHONPATH=tests/hastub as run.sh sets: rc=0, ALL 123 STRESS CHECKS PASSED. harness_headers.py ok. The reported run.sh rc is that of the alone-run result for stress; every other script passed.
- selftests first replay: rc=1 for verdict-bus (1 of 261 checks: dead holder's lock takeover P354, under load) and the five detached self-tests (prepr, open-pr, pr-args, beatd, update-pr), which failed only because my replay lacked $RUNNER_TEMP/selftest-scope.txt (the scope step's output), so launch started none. Replay fault, fixed and re-run with the same RUNNER_TEMP: launch, prepr, beatd, open-pr, pr-args, update-pr, verdict-bus, unread all rc=0; all other selected steps rc=0 in the first replay.
TOKENS input_tokens=223 output_tokens=44181 cache_creation_input_tokens=263927 cache_read_input_tokens=8733390 turns=114
METER started=2026-12-16T19:51:45Z finished=2026-12-16T21:47:28Z wall_s=6943 logs_bytes=5094419 model=claude-sonnet-5-5
