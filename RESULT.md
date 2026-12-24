# RESULT ciproxy-4914-7174152c-r-gate

head=7174152c91334652c911d252f147dd339f95e85b
target=7174152c91334652c911d252f147dd339f95e85b
main=b3809bfe1ab79c8c7047722d811c40d2c723494a
tree=aa30b8575da7e35b1701fab5b65bf63581494132
merged=f3cc6bbb59e8a8cde0ea94ddb62cf9185f18ae53

## Planned commands (rc or NOT RUN)
run.sh rc=1
derive_closures rc=0
closure-check rc=2
closure no-copies rc=0
structure rc=0
class_ratchet rc=0
features rc=0
features_actuation rc=0
features_cycle rc=0
features_dhw rc=0
features_inputs rc=0
features_model rc=0
features_plan rc=0
features_surface rc=0
entities rc=1
guard_pins rc=0
policy_lint rc=0
check-wave-script rc=0
agreement-self-test rc=0
fold_ledger-self-test rc=0
fold_ledger-check rc=0
friction_issues-self-test rc=0
policy_lint-stats rc=0
policy_lint-sunset rc=0
policy_lint-record rc=0

## rc lines
run.sh rc=1
derive_closures rc=0
closure-check rc=2
closure no-copies rc=0
structure rc=0
class_ratchet rc=0
features rc=0
features_actuation rc=0
features_cycle rc=0
features_dhw rc=0
features_inputs rc=0
features_model rc=0
features_plan rc=0
features_surface rc=0
entities rc=1
guard_pins rc=0
policy_lint rc=0
check-wave-script rc=0
agreement-self-test rc=0
fold_ledger-self-test rc=0
fold_ledger-check rc=0
friction_issues-self-test rc=0
policy_lint-stats rc=0
policy_lint-sunset rc=0
policy_lint-record rc=0

## FAIL detail
### run.sh rc=1
13801:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
13802-  ok   a3:roster fails when the registered ids are not collect()'s set
13803-  ok   a3:orjson serialises through Home Assistant's json_bytes
13804-  ok   a3:orjson  [0 failed HA json_bytes]
13805:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
13806-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
13807-  ok   a3:orjson  [0 failed HA json_bytes]
13808-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
13809:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13810-  ok   a3:finite  [0 non-finite]
13811-  ok   a3:finite fails a non-finite attribute and passes a finite one
13812-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
13813:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13814-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
13815-  ok   a3:device_class_state_class fails a pair the HA table forbids
13816-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
13817:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13818:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13819:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
13820:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13821-  ok   a3:no_constructor_defaults fails an empty sweep
13822-  ok   a3:no_constructor_defaults passes unavailable records
13823-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
--
13834:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13835:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13836:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13837:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13838-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
13839-  ok   a4:failed  [last_update_success=False]
13840:  FAIL a4:failed  [last_update_success=True]
13841-  ok   a4:failed fails when last_update_success stayed True
13842-  ok   a4:unavailable  [2 unavailable]
13843:  FAIL a4:unavailable  [0 still published: []]
13844:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13845-  ok   a4:unavailable fails an empty sweep and a leftover available state
13846-  ok   a4:buttons  [1 button(s) unavailable]
13847:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13848:  FAIL a4:buttons  [no button entity in the enabled roster]
13849-  ok   a4:buttons fails a clickable button and a roster with no button
13850-  ok   a4:no_stale  [2 pre-break value(s) gone]
13851:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13852:  FAIL a4:no_stale  [no available value before the break]
13853-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
13854-  ok   a4:recovered  [recovered 2 after last_update_success=True]
13855:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13856:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13857-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
13858-  ok   and passing A4 checks still keep their detail
13859-  ok   the nightly demands A10 privacy checks by name
--
13864:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13865-  ok   a10:no_credential fails a payload that still carries the token
13866:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13867-  ok   a10:no_precise_location fails a coordinate beyond two decimals
13868-  ok   and a passing A10 check still keeps its detail
13869-  ok   A5/A8/A9 named escapes are unique E-identifiers
--
13876:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
13877-  ok   a5:pages_ok  [39 step(s) save-or-menu]
--- last 40 lines:
     301s  python3 tests/cycle_lane.py
      50s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
      15s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      17s  python3 tests/guard_pins.py
       3s  python3 tests/debug_collect.py
     197s  python3 tests/finite_boundary.py
     120s  python3 tests/class_ratchet.py
      10s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     610s  python3 tests/env_drift.py --all origin/main
     113s  python3 tests/arch_score_head.py
      65s  python3 tests/validate.py
      86s  python3 tests/edge.py
     151s  python3 tests/backtest.py
     505s  python3 tests/boost_drift_replay.py
     458s  python3 tests/optimality.py
       3s  python3 tests/plan_view.py
     228s  node tests/card.mjs
       6s  node tests/card_drift.mjs origin/main
    1573s  python3 tests/stress.py
     372s  python3 tests/harness_headers.py
    9217s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

### closure-check rc=2
--- last 40 lines:
usage: closure.py check [-h] --in-dir IN_DIR [--partial]
closure.py check: error: the following arguments are required: --in-dir

### entities rc=1
2159:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
2160-  ok   a3:roster fails when the registered ids are not collect()'s set
2161-  ok   a3:orjson serialises through Home Assistant's json_bytes
2162-  ok   a3:orjson  [0 failed HA json_bytes]
2163:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
2164-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
2165-  ok   a3:orjson  [0 failed HA json_bytes]
2166-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
2167:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
2168-  ok   a3:finite  [0 non-finite]
2169-  ok   a3:finite fails a non-finite attribute and passes a finite one
2170-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
2171:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
2172-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
2173-  ok   a3:device_class_state_class fails a pair the HA table forbids
2174-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
2175:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
2176:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
2177:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
2178:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
2179-  ok   a3:no_constructor_defaults fails an empty sweep
2180-  ok   a3:no_constructor_defaults passes unavailable records
2181-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
--
2192:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
2193:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
2194:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
2195:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
2196-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
2197-  ok   a4:failed  [last_update_success=False]
2198:  FAIL a4:failed  [last_update_success=True]
2199-  ok   a4:failed fails when last_update_success stayed True
2200-  ok   a4:unavailable  [2 unavailable]
2201:  FAIL a4:unavailable  [0 still published: []]
2202:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2203-  ok   a4:unavailable fails an empty sweep and a leftover available state
2204-  ok   a4:buttons  [1 button(s) unavailable]
2205:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
2206:  FAIL a4:buttons  [no button entity in the enabled roster]
2207-  ok   a4:buttons fails a clickable button and a roster with no button
2208-  ok   a4:no_stale  [2 pre-break value(s) gone]
2209:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2210:  FAIL a4:no_stale  [no available value before the break]
2211-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
2212-  ok   a4:recovered  [recovered 2 after last_update_success=True]
2213:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2214:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
2215-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
2216-  ok   and passing A4 checks still keep their detail
2217-  ok   the nightly demands A10 privacy checks by name
--
2222:  FAIL a10:no_credential  [token(s) in payload: secret-token]
2223-  ok   a10:no_credential fails a payload that still carries the token
2224:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
2225-  ok   a10:no_precise_location fails a coordinate beyond two decimals
2226-  ok   and a passing A10 check still keeps its detail
2227-  ok   A5/A8/A9 named escapes are unique E-identifiers
--
2234:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
2235-  ok   a5:pages_ok  [39 step(s) save-or-menu]
--- last 40 lines:
  ok   mutpin: the solver status, next and last optimisation sensors publish the payload's own value
  ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
  ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
  ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
  ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
  ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
  ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it

-- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
  ok   R11 N-confounded-learner barrier: the census returns 319 seams (consumer arm 139, mutator arm 117, tripwire 133), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
  ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
  ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse

-- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
  ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
  ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES

-- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
  ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
  ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
  ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
  ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
  ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
  ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
  ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)

-- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
  ok   const.PLATFORMS is absent from production
  ok   __init__._LAZY_ATTRS is absent from production
  ok   __init__._lazy is absent from production
  ok   __init__.__getattr__ is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
  ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
  ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
  ok   pump_signals.PumpSignals.dhw is absent from production
  ok   climate entity keeps TURN_ON and TURN_OFF supported features

1 of 3295 ENTITY CHECKS FAILED


VERDICT: PART-FAIL gate
