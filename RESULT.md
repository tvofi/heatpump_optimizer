head=6bde7428e9d11b084e009c266ccc202686d7aed8
target=6bde7428e9d11b084e009c266ccc202686d7aed8
main=88962284d8fda02333bde8b3f56a22a9222710ce
merged-tree=9710b0effef4810468af8d6c359f1d5913ede7bb
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (raw run.sh rc=1: its only failure was tests/stress.py, "the sweep as a whole costs what it has always cost": 68.88x against the 68.54x budget, at 09:40 alone on the box; the alone re-run under the gate lease, rc=0, "ALL 123 STRESS CHECKS PASSED", is the result reported per the brief. First run's FAIL lines: that one; other "FAIL" lines in run.log are self-test fixtures printing their own refusals.)
selftests rc=0 85 steps replayed from governance.yml instrument-self-tests (launch, 83 selected by selftest_scope.py select, unread); none nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=151 output_tokens=21912 cache_creation_input_tokens=113868 cache_read_input_tokens=3192883 turns=76
METER started=2026-12-18T08:00:50Z finished=2026-12-18T10:00:52Z wall_s=7202 logs_bytes=2985258 model=claude-sonnet-5-5
