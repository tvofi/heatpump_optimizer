head=10899fbf4803fb2ef7c0668285aaf6e96938dc4a
target=10899fbf4803fb2ef7c0668285aaf6e96938dc4a
main=3efca419f5cf325ea99f6190ce0aa23aa48b92f3
merged-tree=1ed0cd536bd640ba7bbf03b2b2a1c3aeeafa0a78
run.sh rc=0 no MODE: line in the log; scoped summary: 8 TEST SCRIPT(S) PASSED; 36 SCOPED OUT AND NOT RUN
selftests rc=0 48 selected steps (launch + 5 waiters prepr/open-pr/pr-args/beatd/update-pr + rest); first pass 45 ok; the 5 waiters failed in the first pass only because my replay left $RUNNER_TEMP/selftest-scope.txt unwritten so launch started nothing (replay fault); re-run with it written and one RUNNER_TEMP: launch,prepr,open-pr,pr-args,beatd,update-pr all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0 (first run hit my own 100s timeout, rc 124; re-run unbounded rc 0)
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=224 output_tokens=37962 cache_creation_input_tokens=183208 cache_read_input_tokens=6642787 turns=114
METER started=2026-12-16T22:27:36Z finished=2026-12-16T23:32:31Z wall_s=3895 logs_bytes=1904551 model=claude-sonnet-5-5
