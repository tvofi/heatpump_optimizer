PR: #4961
Head: 7473c797ea7e6ae6ae50b4d11a461b37458074a0
Status: FAIL
Checks: selftest-wiring-check,selftest-wiring-selftest,selftest-scope-static,selftest-scope-select,selftest-scope-precheck-partial,policy-lint-mutants,fragment-check,probe-bridge,plan-public,round-metrics,token-ledger,session-yield,finder-overlap,owner-only-launcher,owner-only-channel,early-red-replay,loop-ledger,field-coverage,comment-poster,push-script-decisions,app-push,app-approval,merge-main-bot,dependency-graph-census,app-verdict-poster,verdict-bus,budget-raise-gate,codeql-leg-scope,temp-or-machine-path,bare-array-expansion,push-names-the-host,orchestrator-tick,selftest-wiring,review-strength-enumerator,critical-path-and-flow,body-patch,regret-oracle,self-tests-outside-seat,cloud-dispatcher,cloud-relay,roster-queue-runner,pr-merger,plan-page,ref-pruner,round-closeout,programme-pulse,record-row-generator,review-packet,roster-editor,ledger-mutation-harness,roster-library,roster-sync-reconciler,seat-venv-recipe,gh-call-log-shim,state-doc-writer,outside-contract,tick-loop,beat-job-rows,selftest-absorb,hooks-setup,agy-local-ports,throwaway-git-helper,merge-train,pin-rule,ci-shards,ci-probe-instrument,ci-predictor,prepr,open-pr,pr-args,beatd,update-pr,dev-controls,seat-controls,mutant-driver-anchors,selftest-scope,selftest-scope-mutants

## Summary

Stand-in delta CI for PR #4961 (`refs/heads/fix/r12-batch-tools-7` at `7473c797ea7e6ae6ae50b4d11a461b37458074a0`, merge base `555db4e38bb400f5d30012912511ef78b0aa6c05`).

- `python3 -I tools/audit/seat/selftest_wiring.py --check`: exit 0 (`184 self-testing, 184 wired, 0 unwired`; `5 control(s)`, `0 index gap(s)`)
- `python3 -I tools/audit/seat/selftest_wiring.py --self-test`: exit 0 (`51 checks, 0 failed`)
- `python3 -I tools/ci/selftest_scope.py static`: exit 0 (`145 gated step(s), 0 problem(s)`)
- `python3 -I tools/ci/selftest_scope.py select --base origin/main --head 7473c797ea7e6ae6ae50b4d11a461b37458074a0`: exit 0 (`MODE: SCOPED -- 72 step(s) run`)
- `python3 -I tools/ci/selftest_scope.py precheck --base 555db4e38bb400f5d30012912511ef78b0aa6c05`: partial (5 of 6 touched steps traced & folded: `finder-overlap`, `pr-merger`, `selftest-absorb`, `ci-predictor` clean; `verdict-bus` hit 1200s BOUND under strace and its partial `dev/audit/config/class_ratchet.json` probe miss also reproduces on merge-base `555db4e38bb400f5d30012912511ef78b0aa6c05`; `prepr` traced `bg-prepr` stopped after ~62m at 71/637 lines)
- Scoped self-tests (`72` selected steps): `69` passed, `3` failed

## Failed Scoped Steps

- `#17 app-approval`: exit=1 (150.5s)
- `#63 prepr`: exit=2 (6067.2s)
- `#66 beatd`: exit=1 (2866.9s)

## Failure Notes

1. `prepr` (`#63`, exit 2, `635 passed, 2 failed`): fails on the P849 checks added by PR #4961 (`tools/pr/prepr.sh` lines 3449 and 3453: `6b verdict keeps --single for tests/features_plan.py (<= LEASE_SECONDS, null control)` and `6b verdict splits mixed fast+oversized scripts`) because `tests/closures_recorded/tests/features_plan.py.json` at this merged head records `1890.8 s > LEASE_SECONDS (1800 s)` (`tools/pr/ci_predict.py` uses `tests/golden.py` instead).
2. `app-approval` (`#17`, exit 1, `367 checks, 1 failed`): unmodified by PR #4961; fails line 1607 under `LC_ALL=en_US.UTF-8` collation splitting `?*` in `sort -u`. Diagnostic `LC_ALL=C.UTF-8 bash tools/pr/app_approve.sh --self-test` exits 0 (`367 checks, 0 failed`, see `logs/17_app_approval_C_UTF8.log`).
3. `beatd` (`#66`, exit 1, `166 checks, 1 failed`): unmodified by PR #4961; `beatd.py`'s `fresh()` (`Path(__file__).resolve().parents[3]`) checked out `origin/main` (which had advanced past `7473c797ea7e6ae6ae50b4d11a461b37458074a0` during the run) inside the worktree during the self-test, causing `FAIL (2) SIGTERM stops the beat and TERMs its job: rc 0, PASS rc=-15, STOP`.
