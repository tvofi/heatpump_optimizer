head=10cce3c1f543efa53a87eda836c887998440d182
main=2ebc53eb34cc58fa336d21eba1bacce5fcd34176
merged-tree=fe31e0d7bd9d41f21e6f17f3c4a4149369fd584b
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 selftest_scope.py select selected 81 steps (MODE: SCOPED -- 81 step(s) run); all 81 rc=0. First pass ran 76 rc=0 and 5 (prepr open-pr pr-args beatd update-pr) failed only because my driver had not run the 'launch' step that writes $RUNNER_TEMP/bg/lib.sh (env/driver failure, not the PR); rerun with launch: all 5 rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

NOTES: merge of origin/main was 'Already up to date' at MAIN=2ebc53eb (origin/main has since moved; ls-remote later showed b35557330c05). merge_train.py owed-reds rc=0.
Real failure: tests/entities.py (969s) -> '4 of 2942 ENTITY CHECKS FAILED': tests/features.py has 106390 lines, above the 106383 recorded in tests/features_frozen_budgets.json (features-freeze check plus 3 null controls 'seam home', 'copy', 'copy, aliases' that read the same lines overflow). Fix: net the growth out / move test to a seam script, or raise via budget-raise-gate.
Other FAIL lines in run.log are negative-control fixtures printed by passing self-tests.

--- last 60 lines of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 2ebc53eb34cc58fa336d21eba1bacce5fcd34176
       7s  python3 tests/closure.py selftest
    1211s  python3 tests/features.py
     148s  python3 tests/features_plan.py
      27s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     969s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     166s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      54s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     105s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     520s  python3 tests/env_drift.py --all 2ebc53eb34cc58fa336d21eba1bacce5fcd34176
      72s  python3 tests/arch_score_head.py
      36s  python3 tests/validate.py
     122s  python3 tests/edge.py
     113s  python3 tests/backtest.py
     319s  python3 tests/boost_drift_replay.py
     202s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     129s  node tests/card.mjs
       5s  node tests/card_drift.mjs 2ebc53eb34cc58fa336d21eba1bacce5fcd34176
     513s  python3 tests/stress.py
     141s  python3 tests/harness_headers.py
    3497s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
