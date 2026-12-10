head=c85fb521f4a2121973e09bb1293bed299439538b
main=975a8ee04d5b1af875da5977324c4a514c3180da
merged-tree=336e93cd25cd156d350c4553e6a2bc1c7311eaa8
run.sh rc=1 MODE: SCOPED -- 30 script(s) run, 11 scoped out.
selftests rc=0 86 steps selected by selftest_scope.py select (base 723473b2), run in order with launch/unread waiters; regret-oracle's setup-python 3.14 step not run (env python 3.14.7 used)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0:
arch-score / arch-score
budget-raise-gate / budget-raise-gate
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

FAILED: tests/entities.py -- 4 of 2942 ENTITY CHECKS FAILED: tests/features.py has 106388 lines, above the 106383 recorded in tests/features_frozen_budgets.json (freeze check + 3 null controls that read the live file). Not an env failure.

== last 60 lines of run.log ==
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 723473b24635289d3d93327865d1b3089a25ab73
       6s  python3 tests/closure.py selftest
    1065s  python3 tests/features.py
     151s  python3 tests/features_plan.py
      31s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
       4s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     973s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     166s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      44s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     111s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     490s  python3 tests/env_drift.py --all 723473b24635289d3d93327865d1b3089a25ab73
      56s  python3 tests/arch_score_head.py
     329s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     122s  node tests/card.mjs
       6s  node tests/card_drift.mjs 723473b24635289d3d93327865d1b3089a25ab73
     127s  python3 tests/harness_headers.py
    2825s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 56 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
