# RESULT ciproxy-4896-880f9721-r2

head=880f9721cfb99f4556ec90cf6282255bc3cfb77b
target=880f9721cfb99f4556ec90cf6282255bc3cfb77b
main=9e8d9ab5f87b0ee0675a2e0323313b6158453bba
tree=78ffadd5b5253b6638aebd431dc05bb22b5a0728

## Commands and rc
- merge-main rc=0
- env-drift-driver rc=0
- main-record rc=0
- run-gate rc=0
- stress rc=0
- structure rc=0
- class-ratchet rc=0
- policy-lint rc=0
- brief-lint rc=0
- closure-no-copies rc=0
- mutation-table rc=0
- finite-boundary rc=0
- not run: none

## FAIL lines
[class-ratchet] CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
[run-gate]   ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
[run-gate]   ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
[run-gate]   ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
[run-gate]   FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
[run-gate]   FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
[run-gate]   FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
[run-gate]   FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
[run-gate]   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
[run-gate]   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
[run-gate]   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
[run-gate]   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
[run-gate]   FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
[run-gate]   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
[run-gate]   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
[run-gate]   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
[run-gate]   FAIL a4:failed  [last_update_success=True]
[run-gate]   FAIL a4:unavailable  [0 still published: []]
[run-gate]   FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
[run-gate]   FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
[run-gate]   FAIL a4:buttons  [no button entity in the enabled roster]
[run-gate]   FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
[run-gate]   FAIL a4:no_stale  [no available value before the break]
[run-gate]   FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
[run-gate]   FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
[run-gate]   FAIL a10:no_credential  [token(s) in payload: secret-token]
[run-gate]   FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
[run-gate]   FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
[run-gate]   FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
[run-gate]   FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
[run-gate]   FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
[run-gate]   FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
[run-gate]   FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
[run-gate]   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'run_optimization__dup', 'set_boost__dup']; missing=[]]
[run-gate]   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
[run-gate]   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
[run-gate]   FAIL a8:already_configured  [duplicate setup aborted as None]
[run-gate]   FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
[run-gate]   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
[run-gate]   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
[run-gate]   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]

VERDICT: PASS
