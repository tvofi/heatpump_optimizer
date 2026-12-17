head=2b6a7aafebd74fd853c684b37c1f260a2f7fdd99
target=2b6a7aafebd74fd853c684b37c1f260a2f7fdd99
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=d2b29faba61cd2346ec7ad767a57db75bf1124a4
run.sh rc=1 MODE: SCOPED -- 28 script(s) run, 14 scoped out.
selftests rc=0 83 selected steps (selftest_scope select) replayed from governance.yml incl. launch + 5 waiters + unread; first replay's 5 waiter steps rc1 were my replay's fault (skipped the scope step that writes selftest-scope.txt) and passed rc0 on re-run (launch,prepr,open-pr,pr-args,beatd,update-pr,unread)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

FAILED: python3 tests/config_flow_steps.py -- 1 of 978 checks FAILED; 'RESULT step_opt_building happy=47/48 error_branches=10/10' (the log names no specific check). tests/stress.py was scoped out (did not run). owed-reds (print only): tests / mutation, tests / typing, validate / validate-hacs (last 3 lines).

--- last 60 lines of run.log ---

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 2d8a4d093dd1c80de57d256f61254b739e57fd56
       6s  python3 tests/closure.py selftest
    1626s  python3 tests/features.py
    1038s  python3 tests/features_plan.py
      84s  python3 tests/features_surface.py
      43s  python3 tests/features_inputs.py
      29s  python3 tests/features_model.py
       7s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1370s  python3 tests/entities.py
      21s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     343s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
      54s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
      55s  python3 tests/structure.py
      42s  python3 tests/typing_ruler.py
      12s  python3 tests/manual_plan.py
       3s  python3 tests/debug_collect.py
     191s  python3 tests/finite_boundary.py
      13s  python3 tests/layout.py
       6s  python3 tests/deployment_shape.py
     683s  python3 tests/env_drift.py --all 2d8a4d093dd1c80de57d256f61254b739e57fd56
      96s  python3 tests/arch_score_head.py
     415s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     185s  node tests/card.mjs
       8s  node tests/card_drift.mjs 2d8a4d093dd1c80de57d256f61254b739e57fd56
     198s  python3 tests/harness_headers.py
    5148s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 128 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 127 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 58 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- run.log lines 17165-17179 ---
RESULT step_opt_solar_pv happy=13/13 error_branches=0/0
RESULT step_opt_away happy=11/11 error_branches=0/0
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

1 of 978 checks FAILED
>>> FAILED: python3 tests/config_flow_steps.py

TOKENS input_tokens=201 output_tokens=38164 cache_creation_input_tokens=238237 cache_read_input_tokens=6772295 turns=104
METER started=2026-12-17T09:39:12Z finished=2026-12-17T11:16:44Z wall_s=5852 logs_bytes=5619221 model=claude-sonnet-5-5
