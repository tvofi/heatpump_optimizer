head=7c1032e2a2b6fdb0414b8ac71187b18366af133c
target=HEAD
main=c38f80355b16d7eed3fde351f2dcd49ead5e5519
merged-tree=a20cd6170b0b744f0cf5178b28083ed474d342c6
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/actions/nightly-ha/action.yml changes the gate itself; run.sh printed ALL TEST SCRIPTS PASSED)
selftests rc=0 43 step(s) from selftest_scope.py select --base origin/main --head HEAD (MODE: SCOPED -- 43 step(s) run): policy-lint-mutants,fragment-check,probe-bridge,owner-only-launcher,owner-only-channel,field-coverage,push-script-decisions,app-push,app-approval,dependency-graph-census,verdict-bus,budget-raise-gate,codeql-leg-scope,temp-or-machine-path,bare-array-expansion,push-names-the-host,orchestrator-tick,critical-path-and-flow,body-patch,regret-oracle,self-tests-outside-seat,record-row-generator,review-packet,roster-library,seat-venv-recipe,gh-call-log-shim,outside-contract,tick-loop,selftest-absorb,hooks-setup,throwaway-git-helper,merge-train,pin-rule,ci-shards,ci-probe-instrument,ci-predictor,prepr,open-pr,pr-args,beatd,update-pr,selftest-scope,selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only, not a verdict; output in the seat log)
VERDICT: PASS
note: the first selftest pass (26 steps) exited 1 only because this container's RUNNER_TEMP (/opt/hpo/runner-temp) does not exist; each of those steps' own logs reported 0 failed. Re-run with RUNNER_TEMP set to a writable directory: 38 steps passed, and 5 steps that read bg/lib.sh written by the workflow's launch step (prepr, beatd, open-pr, pr-args, update-pr) were run through that launch step and each returned rc 0.
METER started=2026-12-12T18:53:58Z finished=2026-12-12T20:53:14Z wall_s=7156 logs_bytes=2956089 model=claude-haiku-5-5
