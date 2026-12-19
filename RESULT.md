head=e9970bbe86755f3d614c859b5358f04f5a93c63b
target=e9970bbe86755f3d614c859b5358f04f5a93c63b
main=346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
merged-tree=894ed05b8c8c302e3202d66de449b81573ebc174
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GOLDEN_REF=346ae68d, merge-base origin/main of the merged tree; stress.py and harness_headers.py ran alone, rc 0; ALL TEST SCRIPTS PASSED)
selftests rc=0 FULL selection (diff adds tools/audit/classes/* files): all 138 steps of instrument-self-tests replayed from the merged worktree under one RUNNER_TEMP, launch first, strace/trace steps skipped. NOTE: first pass had 137/138 rc 0; step verdict-bus (bus.sh --self-test) failed one check, "a fourth round after a ci-pending block dispatches with no note (carry 11)", while run.sh and the replay shared a loaded box; re-run alone, rc=0, 261 checks 0 failed. Reported rc=0 on the alone run; the first-pass failure is recorded here.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only): tests / mutation, tests / typing, validate / validate-hacs
VERDICT: PASS
TOKENS input_tokens=120 output_tokens=17607 cache_creation_input_tokens=75177 cache_read_input_tokens=5966285 turns=65
METER started=2026-12-19T20:41:40Z finished=2026-12-19T22:26:45Z wall_s=6305 logs_bytes=3201541 model=claude-sonnet-5-5
