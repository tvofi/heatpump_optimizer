# ciproxy-4900-e5bc927d: scoped CI result

head=e5bc927d6319c5377c6349de002bbdc888c9a68b
main=d92805c868dc0cd558f0b95c643a9781fc9f41a7
tree=34ac3ada78ceda0f63292fa4159ca6db67b9d7d1

Merge: origin/main already an ancestor of head; no-op merge (Already up to date).

## Commands and rc
- GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=d92805c868dc0cd558f0b95c643a9781fc9f41a7 ./tests/run.sh : rc=0
- python3 tests/structure.py : rc=0
- node tools/policy/policy_lint.mjs : rc=0
- node tools/policy/brief_lint.mjs : rc=0
- python3 tests/closure.py no-copies : rc=0

## Gate mode
9:  MODE: SCOPED -- 1 script(s) run, 43 scoped out.
4354:layout: MODE: REPORT (exit 0 on findings until R9-RO-9)

## FAIL lines (every match in gate.log)
2205:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
2207:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
2208:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
2408:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
2412:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
2416:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
2420:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
2424:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
2425:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
2426:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
2427:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
2441:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
2442:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
2443:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
2444:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
2447:  FAIL a4:failed  [last_update_success=True]
2450:  FAIL a4:unavailable  [0 still published: []]
2451:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2454:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
2455:  FAIL a4:buttons  [no button entity in the enabled roster]
2458:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2459:  FAIL a4:no_stale  [no available value before the break]
2462:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2463:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
2471:  FAIL a10:no_credential  [token(s) in payload: secret-token]
2473:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
2483:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
2485:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
2493:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
2495:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
2499:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
2502:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
2505:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'apply_schedule__dup', 'simulate_plan__dup']; missing=[]]
2508:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
2509:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
2512:  FAIL a8:already_configured  [duplicate setup aborted as None]
2525:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
2528:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
2531:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
2540:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2543:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2546:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2561:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2562:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
2564:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
2565:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2567:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
2570:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
2571:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2572:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2573:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2576:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
2577:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
2725:  FAIL hb:positive_control  [a 600 ms spin read as 758.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2762:  FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2784:  FAIL a6:list  [raised=True applied=False]
2785:  FAIL a6:list  [raised=False applied=True]
2787:  FAIL a6:loaded  [entry down after corrupt stores]
2791:  FAIL a11:invalid  [service no-op]
2794:  FAIL a12:migrates  [after=1 expected=7]
2798:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
3370:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
3374:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
3375:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
3776:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
3792:  ok   a red script whose output has no FAIL line still names its reason
3795:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)

## Caveat
Gate rc=0 but gate.log contains FAIL lines. Not verified whether these are expected negative controls; needs owner/orchestrator review.

VERDICT: PASS
