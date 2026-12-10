head=8d9c0cb2600bcdaba88037cbc1ca95cc83e439e3
target=8d9c0cb2600bcdaba88037cbc1ca95cc83e439e3
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=d748a6dc695b5c65701b807d3caff17e6fd3858e
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 selected steps of selftest_scope.py (MODE: SCOPED -- 82 step(s) run), run in workflow order without strace; 84 OK incl. ungated launch/unread, FAILED: []
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

failed scripts in run.sh: tests/entities.py, node tests/card.mjs, tests/harness_headers.py (3 TEST SCRIPT(S) FAILED)
owed-reds (print only) lists: tests / coverage-ratchet, fast (3.14), mutation, typing, validate-hacs

## entities.py real FAIL lines (a3/a4/a5.. FAILs are negative-control output)
  FAIL da.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL fi.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL nb.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in da.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in da.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in fi.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in fi.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in nb.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in nb.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]
  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]

## card.mjs FAIL lines
  FAIL  every card language is key-for-key with en and keeps en's placeholders
  FAIL  and a planted missing key, dropped or unlisted extra placeholder, or extra key in any language fails it (null controls)
2 CARD CHECK(S) FAILED
>>> FAILED: node tests/card.mjs

## harness_headers.py FAIL lines
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
3 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py
3 TEST SCRIPT(S) FAILED

## last 60 lines of run.log

3 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
       5s  python3 tests/closure.py selftest
    1298s  python3 tests/features.py
     215s  python3 tests/features_plan.py
      23s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1056s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     182s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
      62s  python3 tests/cycle_lane.py
      31s  python3 tests/structure.py
      28s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     115s  python3 tests/finite_boundary.py
       9s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     473s  python3 tests/env_drift.py --all 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
      73s  python3 tests/arch_score_head.py
      47s  python3 tests/validate.py
      80s  python3 tests/edge.py
     120s  python3 tests/backtest.py
     361s  python3 tests/boost_drift_replay.py
     210s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     135s  node tests/card.mjs
       6s  node tests/card_drift.mjs 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
     544s  python3 tests/stress.py
     168s  python3 tests/harness_headers.py
    3845s  TOTAL (3 lane(s))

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

3 TEST SCRIPT(S) FAILED
