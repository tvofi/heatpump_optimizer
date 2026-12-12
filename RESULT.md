head=7600d77f5eb49f01b60e592e76da5af0ec40e164
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=187ecff4f2e887f8eb602f09e89677cf5a7dcf70
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 41 scoped out.
selftests rc=0 45/45 steps run (MODE: SCOPED -- 45 step(s) run): policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel loop-ledger field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-editor roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: selftests re-run once: the first pass left the five detached-dependent steps (prepr, open-pr, pr-args, beatd, update-pr) at rc=1 because my driver had not written the scope file that the launch step reads; I wrote it and re-ran those five with the launch step, all rc=0 (the first-pass logs are superseded).
run.sh summary: (see the NOT RUN block above -- this is not a full gate)
METER started=2026-12-12T20:46:37Z finished=2026-12-12T21:34:47Z wall_s=2890 logs_bytes=1310799 model=claude-haiku-5-5
