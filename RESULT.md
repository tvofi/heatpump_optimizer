head=3750a986fc7fe8a7edd8d160cd4f1651a6070adf
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=2c436d40033e7a1d4dc759e20570471cb2f186c8
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=0 launch policy-lint-mutants owner-only-channel field-coverage push-script-decisions app-push dependency-graph-census verdict-bus codeql-leg-scope merge-fast-path temp-or-machine-path push-names-the-host orchestrator-tick selftest-wiring critical-path-and-flow self-tests-outside-seat record-row-generator review-packet roster-library outside-contract tick-loop beat-job-rows throwaway-git-helper merge-train ci-shards gate-sweep ci-probe-instrument ci-predictor prepr beatd selftest-scope
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes (not part of the rc lines):
- run.sh exited 0, but its log carries FAIL lines in the a3, a4, a5, a8, a9 and a10 check groups (for example `FAIL a3:roster [1 registered, 84 in the committed collect() roster; missing=[...]; extra=['sensor.not_ours']]`, `FAIL a4:bridged [last_update_success=False price_feed_stale_raised=True unavailable=none]`, `FAIL a8:deregister [0 registered after unload; catalog 18; ...]`). Some of these are inside a check group whose own summary says `5 TEST SCRIPT(S) PASSED; 41 SCOPED OUT AND NOT RUN`, and that count disagrees with the MODE line (2 run, 42 scoped out). Not reconciled here: the FAIL lines need a judgement on whether run.sh counts them as failures. VERDICT is FAIL on that basis, not on any nonzero rc.
- The first replay of selftests had `prepr` and `beatd` at rc=1. Cause: my replay skipped the `scope` step, so `$RUNNER_TEMP/selftest-scope.txt` was never written and the `launch` step's `sel` checks skipped both background starts. That is a fault in the replay, fixed by writing the file and rerunning `launch`, `prepr` and `beatd` in the same runner temp dir: prepr rc=0 (628 passed, 0 failed), beatd rc=0 (166 checks, 0 failed). The rerun's rc is what the selftests rc line above records.
- Orchestrator NOTE received on the comms topic (asking this seat to stop this stand-in, claim a second job with claim.sh, and push no result): recorded as pending owner confirmation, not acted on, because it conflicts with this brief (push the result ref; run claim.sh once only).
- Gate lease `ciproxy` taken for run.sh and released after it.

TOKENS unavailable is not the case here; see the line below.
TOKENS input_tokens=162 output_tokens=63458 cache_creation_input_tokens=207093 cache_read_input_tokens=5486365 turns=79
METER started=2026-12-23T07:10:33Z finished=2026-12-23T08:03:31Z wall_s=3178 logs_bytes=925604 model=claude-haiku-5-5
