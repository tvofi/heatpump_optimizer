head=bac749c5ff6f4aa7f6d8b41a3c451fda6ab18ddf
target=bac749c5ff6f4aa7f6d8b41a3c451fda6ab18ddf
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=864fa13d9d3c07dbfb3d42096f53df0f7cc365a4
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 6 scoped out.
selftests rc=0 86 steps (scope, launch, 83 selected by selftest_scope.py select, unread); none nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Merge note: branch already contained origin/main (merge was 'Already up to date').
Only failing script: tests/config_flow_steps.py (deterministic, 1 of 1032 checks; step_opt_building error_branches=11/12):
  FAIL active room source with neither probe nor flag returns room_source_needs_input  [{'room_source_a_kind': 'room_source_needs_input', 'room_source': 'room_source_needs_input'}]
stress.py and harness_headers.py passed in run.sh's alone block; no alone re-run needed.

--- last 60 lines of run.sh log ---
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 88f91c73b84722dd7296e08ee3b7695c35e15279
       5s  python3 tests/closure.py selftest
    1644s  python3 tests/features.py
    1099s  python3 tests/features_plan.py
      74s  python3 tests/features_surface.py
      38s  python3 tests/features_inputs.py
      35s  python3 tests/features_model.py
       7s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1414s  python3 tests/entities.py
      20s  python3 tests/block_duty.py
       2s  python3 tests/boost_duration.py
     331s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      47s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
     115s  python3 tests/cycle_lane.py
      48s  python3 tests/structure.py
      42s  python3 tests/typing_ruler.py
      12s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      16s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     174s  python3 tests/finite_boundary.py
      11s  python3 tests/layout.py
       5s  python3 tests/deployment_shape.py
     563s  python3 tests/env_drift.py --all 88f91c73b84722dd7296e08ee3b7695c35e15279
      97s  python3 tests/arch_score_head.py
      57s  python3 tests/validate.py
     112s  python3 tests/edge.py
     148s  python3 tests/backtest.py
     406s  python3 tests/boost_drift_replay.py
     405s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     223s  node tests/card.mjs
       9s  node tests/card_drift.mjs 88f91c73b84722dd7296e08ee3b7695c35e15279
     981s  python3 tests/stress.py
     266s  python3 tests/harness_headers.py
    6397s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
--- config_flow_steps tail ---
RESULT step_opt_building happy=69/69 error_branches=11/12
RESULT step_opt_thermal_model happy=16/16 error_branches=3/3
RESULT step_opt_thermal_model_zones happy=11/11 error_branches=1/1
RESULT step_opt_tuning happy=3/3 error_branches=0/0
RESULT step_opt_heat_curve happy=15/15 error_branches=9/9
RESULT step_opt_building_preset happy=3/3 error_branches=0/0
RESULT step_opt_grid happy=6/6 error_branches=5/5
RESULT step_opt_grid_connection happy=8/8 error_branches=6/6
RESULT step_opt_grid_fees happy=7/7 error_branches=5/5
RESULT step_opt_solar_pv happy=13/13 error_branches=0/0
RESULT step_opt_away happy=12/12 error_branches=0/0
RESULT step_opt_learning happy=3/3 error_branches=0/0
RESULT step_opt_learning_features happy=1/1 error_branches=0/0
RESULT step_opt_modbus_prefill happy=24/24 error_branches=5/5
RESULT step_opt_quick_setup happy=14/14 error_branches=0/0
RESULT options_steps_covered=25/25 pages
RESULT step_reconfigure happy=7/7 error_branches=3/3
RESULT reauth_round_trips=1
RESULT reconfigure_round_trips=1
RESULT options_close_round_trips=1
RESULT duplicate_aborts=1

1 of 1032 checks FAILED
>>> FAILED: python3 tests/config_flow_steps.py
TOKENS input_tokens=185 output_tokens=28765 cache_creation_input_tokens=212298 cache_read_input_tokens=4117402 turns=93
METER started=2026-12-18T14:22:52Z finished=2026-12-18T16:16:44Z wall_s=6832 logs_bytes=2930564 model=claude-sonnet-5-5
