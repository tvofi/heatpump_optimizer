head=81b547365806ec71fb1f2c0e18bc9bf340830108
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=f60c444933bbd6cdd489fb0cb57768d02b2bafa0
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 step(s) selected by tools/ci/selftest_scope.py select; first pass had 5 env-driver failures (launch not run), all 6 steps re-run rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- run.sh: 40 test scripts passed, 2 scoped out (arch_score.py, ha_contract.py), layout.py ran (run_always). Lines beginning FAIL in the log are negative-control assertions inside tests/entities.py; the run exited 0.
- owed-reds: print-only, run in the background chain; its output is in the logs.
- No nonzero rc, so no log tails are included.
- Merge of origin/main into HEAD was a no-op (HEAD already contains main).
- Environment: venv-ci python3 3.14.7.

TOKENS input_tokens=92 output_tokens=20703 cache_creation_input_tokens=78150 cache_read_input_tokens=3729355 turns=40
METER started=2026-12-13T01:32:00Z finished=2026-12-13T02:30:10Z wall_s=3490 logs_bytes=2933594 model=claude-haiku-5-5
