head=88a9de2396da69c07dfbeb4be4adc689878f7d54
target=88a9de2396da69c07dfbeb4be4adc689878f7d54
main=4c2abc55d1e09a0770f5aec31f32d920e14d2a80
merged-tree=7c36de1477f3a3f4c59319062b0054c80340700b
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto resolved to FULL; ALL TEST SCRIPTS PASSED; tests/stress.py ok in the full run, 567s, shared with the self-test replay)
selftests rc=0 selftest_scope.py selected 83 steps (+ launch, regret-oracle-python skipped as setup action, unread); replayed 85 steps from governance.yml at the merged tree with one RUNNER_TEMP, launch first, bad=[]. regret-oracle ran with PY=python3 (not 3.14).
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
merge_train owed-reds rc=0 (print only; log /tmp/cilogs/owed.log)
Note: run.log holds many 'FAIL a3:/a4:/hb:...' lines; they are sub-harness negative-control/positive-control output inside scripts that passed (wrapper rc 0, ALL TEST SCRIPTS PASSED).
VERDICT: PASS
TOKENS input_tokens=140 output_tokens=25774 cache_creation_input_tokens=107698 cache_read_input_tokens=2958779 turns=70
METER started=2026-12-18T06:22:48Z finished=2026-12-18T07:37:09Z wall_s=4461 logs_bytes=2955499 model=claude-sonnet-5-5
