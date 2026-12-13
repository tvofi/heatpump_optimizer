head=40f7fe76bbd2b61dc369df692651a45885a84e5c
target=HEAD
main=8938c1bc223d61509b662a87c15188e9ba3813ff
merged-tree=e135f57cfb3ca25e312feabc88794c8ba46cc8ff
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 of 82 selected steps (MODE: SCOPED -- 82 step(s) run): policy-lint-mutants,fragment-check,lane-skip-decision,probe-bridge,plan-public,toolchain,round-metrics,session-yield,plant-recall,owner-only-launcher,corpus-mirror,owner-only-channel,loop-ledger,field-coverage,comment-poster,push-script-decisions,app-push,app-approval,merge-main-bot,figure-block,dependency-graph-census,app-verdict-poster,verdict-bus,budget-raise-gate,machinery-ratchet,codeql-leg-scope,merge-fast-path,p3-move-ledger-and,temp-or-machine-path,bare-array-expansion,push-names-the-host,orchestrator-tick,review-strength-enumerator,critical-path-and-flow,body-patch,regret-oracle,self-tests-outside-seat,cloud-dispatcher,cloud-relay,obligations-ledger,post-merge-record-line,post-merge-bookkeeping,roster-queue-runner,topic-grammar,mutant-driver,handover-prompt,pr-merger,moved-path-reader,plan-page,open-driver,ref-pruner,round-closeout,record-row-generator,review-packet,review-carry,roster-editor,roster-library,roster-sync-reconciler,seat-venv-recipe,gh-call-log-shim,state-doc-writer,outside-contract,tick-loop,selftest-absorb,hooks-setup,throwaway-git-helper,merge-train,carry-check-and-the,pin-rule,ci-prelude,ci-shards,gantt-and-verdict-audit,survivor-list,ci-probe-instrument,ci-predictor,prepr,open-pr,pr-args,beatd,update-pr,selftest-scope,selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

NOTES (no nonzero rc, so no log tails):
- run.sh final line: "40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN". tests/layout.py ran anyway (run_always). Lines beginning FAIL (61 in the log) are fault-injection output inside passing scripts (e.g. entities.py a3:roster, a4:bridged); each script reported ok and the run exited 0.
- selftests: drift and scope/strace (ungated, need SELFTEST_TRACE traces) were not run. First pass gave prepr, open-pr, pr-args, beatd and update-pr rc=1 from my driver's per-step RUNNER_TEMP (bg/lib.sh unset). Re-run with launch + those five + unread in one shared RUNNER_TEMP: all rc=0. prepr's detached run took about 15 min.
- structure.py: STRUCTURE RATCHET PASSED.
- owed-reds (print only): arch-score, budget-raise-gate, codeql (3 legs), gate, governance env-matrix/policy-docs/wave-script, hassfest, pr-contract, tests arch-instrument/briefs/browser/closure-scope/closures/coverage/coverage-ratchet/fast (3.14)/mutation/typing, validate-hacs.
- no-copies: "closure: no test file defines a symbol production also defines" (passed).
- worktree at /tmp/ci-4154 is clean after the run.
TOKENS input_tokens=148 output_tokens=33206 cache_creation_input_tokens=95143 cache_read_input_tokens=7211910 turns=74
METER started=2026-12-13T03:52:42Z finished=2026-12-13T04:59:09Z wall_s=3987 logs_bytes=2927066 model=claude-haiku-5-5
