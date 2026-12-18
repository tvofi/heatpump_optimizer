head=64c322fb081baf3868c5e13367c25b4e50ef0544
target=64c322fb081baf3868c5e13367c25b4e50ef0544
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=5cd262441d5c94f9cc2a97790254cfb581f7a8de
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 10 scoped out.
selftests rc=0 83 selected steps replayed from governance.yml (selftest_scope.py select: SCOPED, 83 steps); every step rc 0 except as noted below
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (no rc nonzero in the final state):
- merge of origin/main into HEAD was "Already up to date" (merge-base == origin/main).
- owed-reds (print only) rc=0.
- Replay faults, fixed and re-run: my first pass skipped the scope step, so launch started no slow self-tests and the 5 waiters (prepr, open-pr, pr-args, beatd, update-pr) failed on missing pid/log. Re-ran launch + waiters + unread with selftest-scope.txt written: open-pr, pr-args, beatd, update-pr, unread rc 0; prepr rc 2 with one FAIL "a caller passing no site file (null control) (got 143, wanted 0)" -- SIGTERM-style, under load beside run.sh. Re-ran prepr.sh --self-test alone: 608 passed, 0 failed, rc 0.
- regret-oracle step ran with PY=python3 (the python-path step output was not replayed).
- tests/stress.py was not separately re-run alone; run.sh rc 0 includes whatever it ran.
TOKENS input_tokens=175 output_tokens=21407 cache_creation_input_tokens=98146 cache_read_input_tokens=3149799 turns=89
METER started=2026-12-17T23:40:31Z finished=2026-12-18T01:23:23Z wall_s=6172 logs_bytes=2892305 model=claude-sonnet-5-5
