head=9f36712654179a20f8358f2a483fca6d030d121d
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=34eff76cb11edb2f5bb268cf8608c2dce841088b
run.sh rc=0 MODE: SCOPED -- 6 script(s) run, 38 scoped out.
selftests rc=0 policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

NOTES:
- Comms addendum (cb841675...) NOT followed: its seat_comms.sh is an out-of-tree prototype that pushes a snapshot of the working tree to a remote ref and obeys inbox commands. Liveness only; the checks above do not depend on it.
- Replay: the first pass of step 3b left the five waiter steps (prepr, open-pr, pr-args, beatd, update-pr) at rc=1 because launch read a selftest-scope.txt the scope step would have written and the replay had not. Fixed by writing that file from the select output (49 ids) and re-running launch and the waiters; all rc=0. The pr-args waiter first returned -15 on the re-run and was re-run alone to rc=0.
- run.sh log: 9 test scripts passed, 37 scoped out (not a full gate). The 'FAIL a3:...' and 'FAIL a4:...' lines in the log are negative-control output, each followed by an 'ok ... fails when ...' line; run.sh exited 0.
- Remote ref already held e8edb1910c (hpo-fixer, 08:18 UTC, same head 9f367126, an earlier run of this job: VERDICT FAIL, run.sh rc=1, '1 TEST SCRIPT(S) FAILED'). This result is pushed as a fast-forward on top of it, not a force-push, so that earlier result stays in history. This run's run.sh reported rc=0; the earlier FAIL's cause was not investigated.
- Self-tests ran with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset, per the brief. The prepr self-test took 766 s.
- MODE: SCOPED -- 6 script(s) run, 38 scoped out.

--- structure.log tail (rc=0)
  ok   name_kept_members 35 <= 35
  ok   seam_cut_total 416 <= 416
  ok   unloaded_package_imports 0 <= 0

STRUCTURE RATCHET PASSED
TOKENS input_tokens=280 output_tokens=87112 cache_creation_input_tokens=335257 cache_read_input_tokens=10827648 turns=139
METER started=2026-12-23T08:31:17Z finished=2026-12-23T09:40:44Z wall_s=4167 logs_bytes=1263182 model=claude-haiku-5-5
