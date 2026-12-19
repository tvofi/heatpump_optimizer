head=fda138fb5181030556130b88e1d25335a9a98a94
target=fda138fb5181030556130b88e1d25335a9a98a94
main=b636cd7bd1c29afaee6414fa0980d0220f8fab00
merged-tree=3d58d1e27e61a576fd0cbe20556aaa3177b62282
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.  (ALL TEST SCRIPTS PASSED; no real FAIL lines; the FAIL lines in the log are planted self-test fixtures)
selftests rc=0 selftest_scope.py select chose 83 steps (SCOPED -- 83 step(s) run) plus launch and unread; all rc 0. A worker restart killed the replay mid-way: 11 steps (policy-lint-mutants .. owner-only-launcher) ran before it, the rest and a fresh launch ran after, run.sh was rerun in full.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
VERDICT: FAIL

owed-reds (print only, rc=0): 22 lines, first: arch-score / arch-score, budget-raise-gate / budget-raise-gate, codeql ...

== closure no-copies log (last 60 lines) ==
COPY-CLAIMED: tests/config_flow_steps.py defines 'DHW_ANSWERS', which is production's process_plant.DHW_ANSWERS

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

TOKENS input_tokens=140 output_tokens=17176 cache_creation_input_tokens=89910 cache_read_input_tokens=7603414 turns=74
METER started=2026-12-19T16:54:57Z finished=2026-12-19T18:49:46Z wall_s=6889 logs_bytes=23682377 model=claude-sonnet-5-5
