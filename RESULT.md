head=df99f5715b29d2785290cdae0ca520689563213b
target=HEAD
main=e5dc864180498dc38d105172055287418fed6427
merged-tree=a80df7b1ff6f0cb35adaa115da2576644f6c2137
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 (82 step(s) from tools/ci/selftest_scope.py select, all rc 0 on the rerun pass; see notes)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

## Notes
- Gate (run.sh): the FAIL-prefixed lines in the log (a3:roster, a3:orjson, a4:bridged, ...) are negative-control refusals printed inside tests/entities.py, which passed (ok python3 tests/entities.py, rc 0). The run.sh exit code is 0.
- Self-tests, first pass: 54 steps exited 1 because $RUNNER_TEMP (/opt/hpo/runner-temp) does not exist on this runner, so tee failed under pipefail; 5 steps (prepr, open-pr, pr-args, beatd, update-pr) also lacked bg/lib.sh; regret-oracle (exit 127) had an unexpanded ${{ }} env. Their self-test output read 0 failed. Rerun with RUNNER_TEMP set to a writable dir, after the launch step, and PY=python3: all 56 passed rc 0.
- owed-reds (print only) rc 0; output is in the log.
- no-copies rc 0.

TOKENS input_tokens=156 output_tokens=31289 cache_creation_input_tokens=100942 cache_read_input_tokens=7473228 turns=78
METER started=2026-12-13T17:21:32Z finished=2026-12-13T18:24:06Z wall_s=3754 logs_bytes=3331432 model=claude-haiku-5-5
