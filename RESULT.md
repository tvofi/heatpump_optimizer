head=37cb3cce316379dcf9ad06a43545fd2c86bdbae5
target=37cb3cce316379dcf9ad06a43545fd2c86bdbae5
main=8eca9cb3fb21e16dff7024536ef2558ec614783b
merged-tree=5f410d73c43d5eff5b57161c242aa7760f6db3e1
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto resolved to full; stress.py passed in the run alone, 682s)
selftests rc=0 83 steps selected by selftest_scope.py (MODE: SCOPED -- 83 step(s) run), all rc 0; the five slow ones (prepr, open-pr, pr-args, beatd, update-pr) plus unread re-run after my first replay omitted the scope step's selftest-scope.txt (replay fault, first-pass rc 1 not a finding)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
VERDICT: FAIL
(owed-reds rc=0, printed only: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs)

closure no-copies log:
COPY-CLAIMED: tests/config_flow_steps.py defines 'DHW_ANSWERS', which is production's process_plant.DHW_ANSWERS

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

TOKENS input_tokens=119 output_tokens=12103 cache_creation_input_tokens=72017 cache_read_input_tokens=5861002 turns=63
METER started=2026-12-19T18:03:46Z finished=2026-12-19T19:33:15Z wall_s=5369 logs_bytes=23707092 model=claude-sonnet-5-5
