head=ba97b02c870c43faed4157113d0d4d571c276afa
target=ba97b02c870c43faed4157113d0d4d571c276afa
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22
VERDICT: PASS

Tree 084aaecc = batch/r12-w1b da7d20be merged with ba97b02c. Two halves:
features half (ref 24e8f60ee481): tests/features.py rc 0, all 6487 checks. Its own VERDICT line reads FAIL only because the exit codes of the setup commands went through a pipe and were not recorded.
static half (ref 6d620bcb2d49, pre-4852-rest): PASS, below.
All six static-half scripts returned 0 in the cloud: features_model, config_flow_steps, entities, structure, class_ratchet, mutation_table. The FAIL lines in the entities log are planted negative cases; its rc is 0.
Confirmed: 084aaecc is git merge-tree of batch/r12-w1b da7d20be with ba97b02c. It is NOT the tree of current main 1f27f2b0 merged with the head (d8432b09), which no run tested.
Stress: batch r12-w2b part a (5193ff5d, contains da7d20be) PASS, 66.16x, same-host 0.91x; accepted by the owner's order for wave 1's product group.
Closures: wave 1b part f (5d1c27de) on da7d20be.

----- static half -----
tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22
VERDICT: PASS
Rule: every command below returned 0 (the brief's PASS rule).
NOTE: tests/entities.py returned rc=0 but its log holds 61 lines matching FAIL (listed verbatim below). The verdict follows the rc rule; the FAIL lines are reported as found, for the reader to judge.
Command order: features_model.py (PYTHONPATH=tests/hastub) first, then config_flow_steps.py, entities.py, structure.py, class_ratchet.py, mutation_table.py --base ed93672c04138000de371b57df5c5c09f228bab3.
XFAIL known-defect lines in features_model.log are expected failures, not FAIL, and are not listed.

features_model rc=0
config_flow_steps rc=0
entities rc=0
structure rc=0
class_ratchet rc=0
mutation_table rc=0
features_model last line: rc=0
== features_model: lines matching \bFAIL\b or XPASS (verbatim):
(none)
== config_flow_steps: lines matching \bFAIL\b or XPASS (verbatim):
(none)
== entities: lines matching \bFAIL\b or XPASS (verbatim):
2159:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
2163:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
2167:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
2171:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
2175:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
2176:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
2177:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
2178:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
2192:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
2193:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
2194:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
2195:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
2198:  FAIL a4:failed  [last_update_success=True]
2201:  FAIL a4:unavailable  [0 still published: []]
2202:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2205:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
2206:  FAIL a4:buttons  [no button entity in the enabled roster]
2209:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2210:  FAIL a4:no_stale  [no available value before the break]
2213:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2214:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
2222:  FAIL a10:no_credential  [token(s) in payload: secret-token]
2224:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
2234:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
2236:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
2244:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
2246:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
2250:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
2253:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
2256:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'set_thermal_parameters__dup', 'suggest_settings__dup']; missing=[]]
2259:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
2260:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
2263:  FAIL a8:already_configured  [duplicate setup aborted as None]
2276:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
2279:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
2282:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
2291:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2294:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2297:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2312:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2313:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
2315:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
2316:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2318:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
2321:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
2322:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2323:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2324:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2327:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
2328:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
2476:  FAIL hb:positive_control  [a 600 ms spin read as 747.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2513:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2535:  FAIL a6:list  [raised=True applied=False]
2536:  FAIL a6:list  [raised=False applied=True]
2538:  FAIL a6:loaded  [entry down after corrupt stores]
2542:  FAIL a11:invalid  [service no-op]
2545:  FAIL a12:migrates  [after=1 expected=7]
2549:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
3530:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
3546:  ok   a red script whose output has no FAIL line still names its reason
3549:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
== structure: lines matching \bFAIL\b or XPASS (verbatim):
(none)
== class_ratchet: lines matching \bFAIL\b or XPASS (verbatim):
412:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
== mutation_table: lines matching \bFAIL\b or XPASS (verbatim):
(none)
== mutation_table last 3 lines:
  0 survivor(s) of 8 evaluated = 0.0%, cap 20.0%

MUTATION TABLE PASSED
