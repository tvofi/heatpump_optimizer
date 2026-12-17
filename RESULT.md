head=6ad45972eb23be3283ad8476554019adee57aa85
target=6ad45972eb23be3283ad8476554019adee57aa85
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=99b84fc6ab98f69bb07f9aa41313cab19feade4a
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 42 scoped out.
selftests rc=0 87 steps replayed (85 selected by selftest_scope.py select --base merge-base); the five detached-waiter steps (prepr, open-pr, pr-args, beatd, update-pr) failed in the first pass only because my replay never wrote selftest-scope.txt (replay fault, launch.log: grep: selftest-scope.txt missing); launch + those five + unread re-run with the file present: 7 steps, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=432 output_tokens=47798 cache_creation_input_tokens=192657 cache_read_input_tokens=8922855 turns=219
METER started=2026-12-17T10:18:47Z finished=2026-12-17T11:39:40Z wall_s=4853 logs_bytes=1038640 model=claude-sonnet-5-5
