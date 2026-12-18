head=0a161d80d4bbdfd343d39edfeb369f4c87f719df
target=0a161d80d4bbdfd343d39edfeb369f4c87f719df
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=1d19d84413c3d3d451a86ac0a00c90c25719f288
run.sh rc=0 MODE: SCOPED -- 4 script(s) run, 38 scoped out.
selftests rc=0 the 52 steps tools/ci/selftest_scope.py selects (SCOPED -- 52 step(s) run vs merge-base 99d5cea9), replayed from governance.yml run: blocks; the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) first failed only because my replay omitted selftest-scope.txt so launch started nothing (replay fault), and were re-run with launch+unread under one RUNNER_TEMP: all rc 0 (bg_unread: 5 started, 0 unread)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
note: run.sh log has FAIL-text lines from tests' own planted-control output (a3/a4 groups); run.sh rc=0. owed-reds printed (record only). tests/stress.py was not in the scoped selection.
TOKENS input_tokens=179 output_tokens=33433 cache_creation_input_tokens=187517 cache_read_input_tokens=7019791 turns=93
METER started=2026-12-18T03:03:22Z finished=2026-12-18T04:05:11Z wall_s=3709 logs_bytes=1301555 model=claude-sonnet-5-5
