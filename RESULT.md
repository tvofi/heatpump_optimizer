head=f362b91942eb3423ae51048ec2b73bdab21a69a1
main=2ebc53eb34cc58fa336d21eba1bacce5fcd34176
merged-tree=73ed1470e0646cc66e9417383658b7e7ee2265e4
run.sh rc=1 MODE: SCOPED -- 32 script(s) run, 9 scoped out.
selftests rc=0 58 steps selected by selftest_scope.py select --base origin/main (all 58 plus launch/unread exited 0; per-step logs in session only)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Failed scripts (run.sh): node tests/card.mjs; python3 tests/entities.py; python3 tests/harness_headers.py
- entities.py: da/fi/nb.json lack strings.json keys (options.error.house_flow_meter_direct_slab, ...house_flow_meter_needs_probes, entities_metering compressor house_flow_meter_entity/house_return_temp_entity/house_supply_temp_entity data+data_description); 'every flow field has a label/description' FAIL for da, fi, nb.
- card.mjs: 'every card language is key-for-key with en and keeps en's placeholders' FAIL (+ its null-control line).
- harness_headers.py: dev/audit/rounds/round4/D6/claims.py claims_true header=123 printed=122, claims_false header=0 printed=1; harnesses leave committed output modified (claims.json, claims.md). Not confirmed whether env-caused; not re-run at main.
(a3:* FAIL lines in entities.py are the script's negative controls, not failures.)

## last 60 lines of run.log

3 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       6s  python3 tests/closure.py selftest
    1084s  python3 tests/features.py
     148s  python3 tests/features_plan.py
      29s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     929s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     146s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      46s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      96s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     485s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
      57s  python3 tests/arch_score_head.py
     302s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     137s  node tests/card.mjs
       7s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     435s  python3 tests/stress.py
     132s  python3 tests/harness_headers.py
    3199s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

3 TEST SCRIPT(S) FAILED
