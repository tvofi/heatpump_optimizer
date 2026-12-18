head=8ad5945ebf3ed4e55f3b8dd03d553f7fd2eba687
target=8ad5945ebf3ed4e55f3b8dd03d553f7fd2eba687
main=092cc2ea82ff42ad85a84c804d5ce8e500d1ce01
merged-tree=c9693cc9c76a0d142405d29fecb0cd8db275a7b4
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. -- the only failure is tests/stress.py, which failed while the self-test replay ran beside it; alone re-run under gate_lock rc=0 (ALL 123 STRESS CHECKS PASSED), effective rc=0
selftests rc=0 85 steps run (instrument-self-tests, scope: MODE: SCOPED -- 83 step(s) run, plus launch/waiters; replayed via governance.yml run: blocks, no FAIL)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
(owed-reds rc=0, print only. Note: run.sh printed the three a3:* FAIL lines inside passing self-test output; no test script besides stress.py FAILED.)
TOKENS input_tokens=111 output_tokens=15169 cache_creation_input_tokens=92480 cache_read_input_tokens=3524566 turns=57
METER started=2026-12-18T04:32:34Z finished=2026-12-18T05:59:58Z wall_s=5244 logs_bytes=2042933 model=claude-sonnet-5-5
