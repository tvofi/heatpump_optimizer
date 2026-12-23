# ciproxy-4899-bab690e1 result

head=bab690e1ca7cd51a6f47c05df3d91f0d03223bb5
main=1f27f2b0443118814ff55182df7b4a5757674e08
tree=eac3b42604298d5bddbffb463d12266fcf411d86
merge=8590f6617d1cc094774666bcf9313c4e557e8e24 (bab690e1 merged with origin/main, clean)

## Commands and rc
- GATE_SCOPE=auto ./tests/run.sh (base origin/main): rc=0 -- "7 TEST SCRIPT(S) PASSED; 39 SCOPED OUT AND NOT RUN"; RESULT classes=18 controls_run=15 void=2 failed=0
- python3 tests/structure.py: rc=0 (STRUCTURE RATCHET PASSED)
- node tools/policy/policy_lint.mjs: rc=0
- node tools/policy/brief_lint.mjs: rc=0
- python3 tests/closure.py no-copies: rc=0
- tools/audit/seat/bus.sh --self-test: NOT RUN (stopped by orchestrator STOP before stage 3)

## FAIL lines in gate.log (test output; gate rc=0)
    1518:Traceback (most recent call last):
    1528:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1562:Traceback (most recent call last):
    1572:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1574:Traceback (most recent call last):
    1584:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1586:Traceback (most recent call last):
    1596:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1598:Traceback (most recent call last):
    1608:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1610:Traceback (most recent call last):
    1620:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1625:Traceback (most recent call last):
    1635:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1637:Traceback (most recent call last):
    1647:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1649:Traceback (most recent call last):
    1659:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1661:Traceback (most recent call last):
    1671:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1673:Traceback (most recent call last):
    1683:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1685:Traceback (most recent call last):
    1695:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1697:Traceback (most recent call last):
    1707:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1709:Traceback (most recent call last):
    1719:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1721:Traceback (most recent call last):
    1731:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    1733:Traceback (most recent call last):
    1743:AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    2438:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    2442:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    2446:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    2450:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    2454:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    2455:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    2456:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    2457:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    2471:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    2472:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    2473:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    2474:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    2477:  FAIL a4:failed  [last_update_success=True]
    2480:  FAIL a4:unavailable  [0 still published: []]
    2481:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    2484:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    2485:  FAIL a4:buttons  [no button entity in the enabled roster]
    2488:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    2489:  FAIL a4:no_stale  [no available value before the break]
    2492:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    2493:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    2501:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    2503:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    2523:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    2525:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    2529:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    2532:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
    2535:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'clear_manual_plan__dup', 'set_boost__dup']; missing=[]]
    2538:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    2539:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    2542:  FAIL a8:already_configured  [duplicate setup aborted as None]
    2555:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    2558:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    2561:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    2570:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    2573:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    2576:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    2591:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    2592:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    2594:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    2595:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    2597:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    2600:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    2601:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    2602:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    2603:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    2606:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    2607:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    2755:  FAIL hb:positive_control  [a 600 ms spin read as 741.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    2792:  FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    2814:  FAIL a6:list  [raised=True applied=False]
    2815:  FAIL a6:list  [raised=False applied=True]
    2817:  FAIL a6:loaded  [entry down after corrupt stores]
    2821:  FAIL a11:invalid  [service no-op]
    2824:  FAIL a12:migrates  [after=1 expected=7]
    2828:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    4964:Traceback (most recent call last):
    4972:RuntimeError: planted solve failure
    5424:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')

## Verdict
VERDICT: FAIL -- stage 3 (bus.sh self-test) was not run because of the STOP command; the run is incomplete.
