head=5a0fe7e3878c032cd7d2303e776a7985feb8c1c1
target=5a0fe7e3878c032cd7d2303e776a7985feb8c1c1
main=734967f4b4c46e93318711bd9c53f6f3cd439a50
merged-tree=cb34b46ea7144a5510d892baf75d3832459c99b5
run.sh rc=1 MODE: SCOPED -- 34 script(s) run, 9 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py (SCOPED); 85 steps ran incl. launch/waiters/unread, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Only failing script: tests/stress.py (run.sh lane: FAILED after 667s). Re-run ALONE under gate_lock (label ciproxy), PYTHONPATH=tests/hastub, nothing else running: rc=1, 1 of 123 stress checks failed:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine [111.5 s of solver CPU vs 1.6 s of reference CPU = 68.91x, over the 68.54x budget]
(margin 0.37x; both runs' FAIL lines: the in-gate run's stress output was not captured to a log by run.sh; the alone-run is the one reported.)
owed-reds printed (arch-score, budget-raise-gate, codeql x3, ...) -- print only, see logs.
Note: the 'FAIL a3:...' lines in run.log are fixtures' expected output of passing self-checks, not failures.

last lines of stress alone-run log:
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 123 STRESS CHECKS FAILED

TOKENS input_tokens=287 output_tokens=31932 cache_creation_input_tokens=153492 cache_read_input_tokens=8357969 turns=148
METER started=2026-12-19T00:55:35Z finished=2026-12-19T02:35:34Z wall_s=5999 logs_bytes=2941170 model=claude-sonnet-5-5
