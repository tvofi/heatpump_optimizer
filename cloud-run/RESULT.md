VERDICT: PART-FAIL gate

head=aed63bc06e272d0a8fffcc3aec160b4be97c8530
target=aed63bc06e272d0a8fffcc3aec160b4be97c8530
merged=62e333a3f4a9500410df5e1e6dba4e2ebbb005ff
main=d38f3c78617cb8970231010a68a910e42bffddb5
tree=80393faa2d8108fbdfc0268457d467b62b5594c5

Planned steps: 23; ran: 23; failed: 3
Steps not run (NOT RUN): 0

## Step rc lines
run.sh rc=1
derive_closures rc=0
closure-check rc=1
closure no-copies rc=1
structure rc=0
class_ratchet rc=0
features features.py rc=0
features features_actuation.py rc=0
features features_cycle.py rc=0
features features_dhw.py rc=0
features features_inputs.py rc=0
features features_model.py rc=0
features features_plan.py rc=0
features features_surface.py rc=0
entities rc=0
guard_pins rc=0
policy_lint rc=0
Restore the check source from the base commit rc=0
Drive the wave script's branching rc=0
Refuse two readers of one concept that disagree rc=0
Show the agreement lane refusing each shape it exists to refuse rc=0
Check the bug-class register against the rounds in the tree rc=0
fold_ledger merged-tree check rc=0

## Failing checks (rc != 0)
### run.sh rc=1
FAIL lines (with 3 after):
13699:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
13700-  ok   a3:roster fails when the registered ids are not collect()'s set
13701-  ok   a3:orjson serialises through Home Assistant's json_bytes
13702-  ok   a3:orjson  [0 failed HA json_bytes]
13703:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
13704-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
13705-  ok   a3:orjson  [0 failed HA json_bytes]
13706-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
13707:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13708-  ok   a3:finite  [0 non-finite]
13709-  ok   a3:finite fails a non-finite attribute and passes a finite one
13710-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
13711:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13712-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
13713-  ok   a3:device_class_state_class fails a pair the HA table forbids
13714-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
13715:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13716:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13717:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
13718:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13719-  ok   a3:no_constructor_defaults fails an empty sweep
13720-  ok   a3:no_constructor_defaults passes unavailable records
13721-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
--
13732:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13733:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13734:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13735:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13736-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
13737-  ok   a4:failed  [last_update_success=False]
13738:  FAIL a4:failed  [last_update_success=True]
13739-  ok   a4:failed fails when last_update_success stayed True
13740-  ok   a4:unavailable  [2 unavailable]
13741:  FAIL a4:unavailable  [0 still published: []]
13742:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13743-  ok   a4:unavailable fails an empty sweep and a leftover available state
13744-  ok   a4:buttons  [1 button(s) unavailable]
13745:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13746:  FAIL a4:buttons  [no button entity in the enabled roster]
13747-  ok   a4:buttons fails a clickable button and a roster with no button
13748-  ok   a4:no_stale  [2 pre-break value(s) gone]
13749:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13750:  FAIL a4:no_stale  [no available value before the break]
13751-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
13752-  ok   a4:recovered  [recovered 2 after last_update_success=True]
13753:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13754:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13755-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
13756-  ok   and passing A4 checks still keep their detail
13757-  ok   the nightly demands A10 privacy checks by name
--
13762:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13763-  ok   a10:no_credential fails a payload that still carries the token
13764:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13765-  ok   a10:no_precise_location fails a coordinate beyond two decimals
13766-  ok   and a passing A10 check still keeps its detail
13767-  ok   A5/A8/A9 named escapes are unique E-identifiers
--
13774:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
13775-  ok   a5:pages_ok  [39 step(s) save-or-menu]
last 40 log lines:
       1s  python3 tests/features_dhw.py
    1572s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     392s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      37s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
     173s  python3 tests/cycle_lane.py
      34s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      15s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     130s  python3 tests/finite_boundary.py
      83s  python3 tests/class_ratchet.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     397s  python3 tests/env_drift.py --all origin/main
    1803s  python3 tests/arch_score.py
      95s  python3 tests/arch_score_head.py
      46s  python3 tests/validate.py
      64s  python3 tests/edge.py
      98s  python3 tests/backtest.py
     388s  python3 tests/boost_drift_replay.py
     458s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     284s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      10s  node tests/card_drift.mjs origin/main
     785s  python3 tests/stress.py
     225s  python3 tests/harness_headers.py
    6541s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

### closure-check rc=1
FAIL lines (with 3 after):
last 40 log lines:
note: tests/guard_pins.py lists 4 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/ha_contract.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/ha_contract.py.json
UNDER-SCOPED: tests/harness_headers.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/harness_headers.py.json
note: tests/harness_headers.py lists 3 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/layout.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/layout.py.json
UNDER-SCOPED: tests/manual_plan.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/manual_plan.py.json
note: tests/manual_plan.py lists 2 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/open_meteo.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/open_meteo.py.json
UNDER-SCOPED: tests/optimality.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/optimality.py.json
note: tests/optimality.py lists 6 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/plan_view.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/plan_view.py.json
note: tests/plan_view.py lists 4 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/solar_alignment.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/solar_alignment.py.json
note: tests/solar_alignment.py lists 4 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/stress.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/stress.py.json
note: tests/stress.py lists 4 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/structure.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/structure.py.json
UNDER-SCOPED: tests/typing_ruler.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/typing_ruler.py.json
UNDER-SCOPED: tests/validate.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/validate.py.json
note: tests/validate.py lists 6 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/wood_advisor.py really reads 1 file(s) the committed closure does not list:
    cloud-run/derive/wood_advisor.py.json
note: tests/wood_advisor.py lists 4 file(s) this run did not touch (safe: over-scoped)

43 closure(s) are stale. Re-derive the named script:
    ./tests/derive_closures.sh --single <script>
and commit tests/closures.json. A full derive_closures.sh off
Linux replaces node-lane recordings; --single cannot shrink them.

### closure no-copies rc=1
FAIL lines (with 3 after):
last 40 log lines:
COPY-CLAIMED: tests/entities.py defines '_settled', which is production's pump_arbiter._settled

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.


This record was published by cloud-run/run.sh. Steps not listed above did not run.
end-of-record
