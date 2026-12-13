head=7d9ba08d66351c11025f74136f8f0cd3e0da4292
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=f0740f6773fed60312027f3ec03b4766f45b4eb5
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 82 step(s) run: policy-lint-mutants,fragment-check,lane-skip-decision,probe-bridge,plan-public,toolchain,round-metrics,session-yield,plant-recall,owner-only-launcher,corpus-mirror,owner-only-channel,loop-ledger,field-coverage,comment-poster,push-script-decisions,app-push,app-approval,merge-main-bot,figure-block,dependency-graph-census,app-verdict-poster,verdict-bus,budget-raise-gate,machinery-ratchet,codeql-leg-scope,merge-fast-path,p3-move-ledger-and,temp-or-machine-path,bare-array-expansion,push-names-the-host,orchestrator-tick,review-strength-enumerator,critical-path-and-flow,body-patch,regret-oracle,self-tests-outside-seat,cloud-dispatcher,cloud-relay,obligations-ledger,post-merge-record-line,post-merge-bookkeeping,roster-queue-runner,topic-grammar,mutant-driver,handover-prompt,pr-merger,moved-path-reader,plan-page,open-driver,ref-pruner,round-closeout,record-row-generator,review-packet,review-carry,roster-editor,roster-library,roster-sync-reconciler,seat-venv-recipe,gh-call-log-shim,state-doc-writer,outside-contract,tick-loop,selftest-absorb,hooks-setup,throwaway-git-helper,merge-train,carry-check-and-the,pin-rule,ci-prelude,ci-shards,gantt-and-verdict-audit,survivor-list,ci-probe-instrument,ci-predictor,prepr,open-pr,pr-args,beatd,update-pr,selftest-scope,selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

NOTES: run.sh FAILED 2 scripts: tests/entities.py (1 of 3075 checks: 'null control (laundering)' in the features freeze/budget-raise null controls) and tests/stress.py (1 of 123 checks: heavy_old/winter production-call count 0.816x vs baseline, over the 1.05x allowance). Neither is an environment error in its output; attribution to this diff was not checked. selftests: the five self-tests the job starts beside itself (prepr, open-pr, pr-args, beatd, update-pr) were run through the launch step and their waiters, all rc 0; a first pass without the launch step had failed them for lack of lib.sh and was discarded.

===== tail -60 run.sh log (rc=1) =====
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 884ac91c80b41cb9b7d40d73830bf97e43f94684
       6s  python3 tests/closure.py selftest
    1176s  python3 tests/features.py
     332s  python3 tests/features_plan.py
      52s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       8s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1123s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     170s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      32s  python3 tests/config_flow_steps.py
      52s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     134s  python3 tests/finite_boundary.py
       9s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     413s  python3 tests/env_drift.py --all 884ac91c80b41cb9b7d40d73830bf97e43f94684
      69s  python3 tests/arch_score_head.py
      29s  python3 tests/validate.py
      51s  python3 tests/edge.py
     111s  python3 tests/backtest.py
     323s  python3 tests/boost_drift_replay.py
     168s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     127s  node tests/card.mjs
       5s  node tests/card_drift.mjs 884ac91c80b41cb9b7d40d73830bf97e43f94684
     592s  python3 tests/stress.py
     167s  python3 tests/harness_headers.py
    3991s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

TOKENS input_tokens=138 output_tokens=31084 cache_creation_input_tokens=96269 cache_read_input_tokens=6889443 turns=69
METER started=2026-12-13T01:20:40Z finished=2026-12-13T02:36:24Z wall_s=4544 logs_bytes=2947685 model=claude-haiku-5-5
