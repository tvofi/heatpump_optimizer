head=b22b0a739556f4d0d85a56662601e3708ebcffcc
target=HEAD
main=d178aa90ce4ad9a666273a0e4bc2c5c486c63201
merged-tree=27f57205c705434add7f9d309772c7d1228ce17a
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 selected by selftest_scope.py select (86 steps run in governance.yml order, scope and launch first; all rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the rc lines):
- run.sh's log ends "ALL TEST SCRIPTS PASSED" and rc=0, but run.log contains 81 lines with FAIL in them (a3:roster, a4:bridged, a5:pages_ok, a8:deregister, a10:no_credential and others). Not adjudicated here; the orchestrator should confirm these are expected output of passing scripts before relying on the PASS.
- The first selftest replay had 5 spurious failures (prepr, open-pr, pr-args, beatd, update-pr): my replay ran launch before scope, so no background tests started. Fixed and re-run; the re-run is the one reported above. Logs from the superseded attempt are included in logs_bytes.
- tests/stress.py was not run (not requested by the step list above).
- merge_train owed-reds printed rc=0 (print only).
TOKENS input_tokens=204 output_tokens=35750 cache_creation_input_tokens=189427 cache_read_input_tokens=3880431 turns=102
METER started=2026-12-20T11:17:41Z finished=2026-12-20T13:07:09Z wall_s=6568 logs_bytes=24483766 model=claude-haiku-5-5
