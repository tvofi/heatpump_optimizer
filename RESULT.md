head=d2960e94254ee659097d7e7fc31e27d58b02d045
target=d2960e94254ee659097d7e7fc31e27d58b02d045
main=7c4763c024278bf0069601d5aa0c47791942471e
merged-tree=10ea28cfe12e4c40144c8a45dba917673162f3fd
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto escalated to FULL; "ALL TEST SCRIPTS PASSED", 5227s total; FAIL-text lines in the log are negative-control output of passing scripts; stress.py ran alone in the harness's own alone lane, rc 0)
selftests rc=0 selftest_scope.py select = MODE: FULL (gate file tools/ci/selftest_closures.json changed); replayed 136 run-steps of governance.yml instrument-self-tests (launch first, one RUNNER_TEMP, scope/strace/drift omitted, trace off); FAILS []
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

owed-reds (print only):
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

TOKENS input_tokens=251 output_tokens=51081 cache_creation_input_tokens=273617 cache_read_input_tokens=9780937 turns=130
METER started=2026-12-16T20:10:52Z finished=2026-12-16T21:41:20Z wall_s=5428 logs_bytes=3041037 model=claude-sonnet-5-5
