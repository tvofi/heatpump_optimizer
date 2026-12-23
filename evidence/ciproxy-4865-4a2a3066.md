head=4a2a3066092d6e152f2a86c0b1c7a221e96f8667
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=ecf0dc25251a92df0351acf3e0860bda4530b55a
run.sh rc=0 MODE: SCOPED -- 1 script(s) run, 43 scoped out.
selftests rc=0 49 step(s) run, in order: launch policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
NOTE: run.sh's log carries six "FAIL hb:positive_control" lines, all from retry tries (1 and 2 of 3) of a timing check under load; the same check then passes on a later try and run.sh exits rc=0. The first replay attempt was voided: its launch step lacked the scope file the scope step writes, so its five background self-tests never started; the replay was re-run in full with that file and all 49 steps passed.
TOKENS input_tokens=234 output_tokens=61095 cache_creation_input_tokens=249736 cache_read_input_tokens=11003557 turns=116
METER started=2026-12-23T09:37:05Z finished=2026-12-23T11:09:59Z wall_s=5528 logs_bytes=1074185 model=withheld
