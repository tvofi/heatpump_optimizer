head=c0e09576ccbfda25c4ed1ec338405f0bf2574b90
target=c0e09576ccbfda25c4ed1ec338405f0bf2574b90
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=581412afba5c6c1c86ec65608936ffd4e6d670d6
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (first run rc=1: only tests/stress.py failed, "86.6 s vs 1.3 s = 68.61x, over the 68.54x budget"; re-run ALONE under gate_lock rc=0, ALL 123 STRESS CHECKS PASSED)
selftests rc=0 all 134 gated steps selected (FULL: gate file tools/ci/selftest_closures.json changed) plus launch and unread; first replay had 3 reds (policy-lint-mutants rc=1, verdict-bus rc=1, prepr rc=2) caused by my replay running concurrently with run.sh/policy_lint in the same checkout (ENOENT on mutant files, missing refs); each re-run alone: launch+policy-lint-mutants+verdict-bus+prepr all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=105 output_tokens=20459 cache_creation_input_tokens=121825 cache_read_input_tokens=3933792 turns=54
METER started=2026-12-18T13:42:02Z finished=2026-12-18T15:21:34Z wall_s=5972 logs_bytes=3221867 model=claude-sonnet-5-5
