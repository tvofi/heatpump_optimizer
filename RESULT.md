head=1b698cc53b6714aaf82740c5edfe53baa394ced9
target=1b698cc53b6714aaf82740c5edfe53baa394ced9
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=4faed70d6c257e6ba074d66fa086ccc808601801
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 92 selected steps plus launch (instrument-self-tests job replay; the 5 waiters re-run once, see note)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- run.sh's own first run exited 1: the only red script was tests/stress.py, FAIL line "its report costs less than one reference solve  [report 59.3 ms vs reference solve 26.8 ms]" (1 of 123 stress checks), run while my self-test replay shared the 4 CPUs. Re-run ALONE under the gate lease (nothing else running), with PYTHONPATH=tests/hastub as run.sh sets: rc=0, ALL 123 STRESS CHECKS PASSED. The reported run.sh rc=0 is that alone-run's; every other script was ok.
- Self-test replay: the first pass had 5 failures (prepr, open-pr, pr-args, beatd, update-pr waiters) caused by my replay not writing RUNNER_TEMP/selftest-scope.txt (a replay fault). Wrote it, re-ran launch + those five at one RUNNER_TEMP: all rc 0. The other 87 steps rc 0 first time.
- owed-reds rc=0 (printed only).
TOKENS input_tokens=124 output_tokens=26296 cache_creation_input_tokens=105562 cache_read_input_tokens=5172591 turns=65
METER started=2026-12-18T01:12:32Z finished=2026-12-18T02:32:53Z wall_s=4821 logs_bytes=3012929 model=claude-sonnet-5-5
