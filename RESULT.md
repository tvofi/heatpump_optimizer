head=627bdeebade3b68db66de9e29359aea4df0365b9
target=HEAD
main=b6d3339453a3f6c1506da57cf74d2e717871498e
merged-tree=6826394e941cfc7ed1d9336aa44bdb3edd6a93c3
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 (85 steps driven from governance.yml instrument-self-tests by tools/ci/selftest_scope.py select: 82 gated ids selected; all steps rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

## run.sh failures (3 test script(s))

## last 60 lines of run.sh log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only b6d3339453a3f6c1506da57cf74d2e717871498e
      11s  python3 tests/closure.py selftest
    1120s  python3 tests/features.py
     298s  python3 tests/features_plan.py
      30s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     929s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       2s  python3 tests/boost_duration.py
     156s  python3 tests/doc_claims.py
       0s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      47s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     104s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     452s  python3 tests/env_drift.py --all b6d3339453a3f6c1506da57cf74d2e717871498e
      59s  python3 tests/arch_score_head.py
      55s  python3 tests/validate.py
      91s  python3 tests/edge.py
     116s  python3 tests/backtest.py
     295s  python3 tests/boost_drift_replay.py
     161s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     115s  node tests/card.mjs
       6s  node tests/card_drift.mjs b6d3339453a3f6c1506da57cf74d2e717871498e
     447s  python3 tests/stress.py
     136s  python3 tests/harness_headers.py
    3428s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

3 TEST SCRIPT(S) FAILED

METER started=2026-12-12T17:01:51Z finished=2026-12-12T18:01:40Z wall_s=3589 logs_bytes=2741899 model=claude-haiku-5-5
