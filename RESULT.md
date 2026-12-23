# RESULT: ciproxy-4872-1cf7c1ba

head=1cf7c1bace89f04fc23e852344581f3f336e73a2
target=1cf7c1bace89f04fc23e852344581f3f336e73a2
main=b91f022aa3237cee4d007076ffbea6ff721c4474
tree=ccd0081260e4265c6429a092ee959625f4c3796f

Merge of origin/main into the head was clean (72 files). Commands run with rc:

- `GATE_SCOPE=auto ./tests/run.sh` rc=1
- `python3 tests/structure.py` rc=0
- `node tools/policy/policy_lint.mjs` rc=0
- `node tools/policy/brief_lint.mjs` rc=0
- `python3 tests/closure.py no-copies` rc=0
- `python3 tests/mutation_table.py --base b91f022aa3237cee4d007076ffbea6ff721c4474 --max 0` rc=0

## FAIL lines from the gate log (tests/run.sh)

```
100:  [22:07:56] FAILED python3 tests/golden.py (218s)
2920:  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
4387:  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
5331:  ok   a pump command that FAILED is not remembered as done
10678:  XFAIL (known defect) flat-price 1z valved (carnot=True): deferred_energy_cost credits cap COP, creating phantom savings  [sav=1.6533 def=-4.6834 buf=26.60->48.23]
10681:  XFAIL (known defect) flat-price 2z unvalved: equilibrium savings delta exceeds tolerance  [sav=-2.3952 sav%=-14.49% def=4.7357]
13089:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
13091:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
13092:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
13292:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
13296:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
13300:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13304:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13308:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13309:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13310:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
13311:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13325:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13326:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13327:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13328:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13331:  FAIL a4:failed  [last_update_success=True]
13334:  FAIL a4:unavailable  [0 still published: []]
13335:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13338:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13339:  FAIL a4:buttons  [no button entity in the enabled roster]
13342:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13343:  FAIL a4:no_stale  [no available value before the break]
13346:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13347:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13355:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13357:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13367:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
13369:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
13377:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
13379:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
13383:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
13386:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
13389:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'run_optimization__dup', 'simulate_plan__dup']; missing=[]]
13392:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
13393:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
13396:  FAIL a8:already_configured  [duplicate setup aborted as None]
13409:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
13412:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
13415:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
13424:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13429:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=5/1/1]
13432:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13447:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13448:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
13450:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
13451:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13453:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
13456:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
13457:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13458:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13459:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13462:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
13463:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
13611:  FAIL hb:positive_control  [a 600 ms spin read as 737.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13648:  FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13670:  FAIL a6:list  [raised=True applied=False]
13671:  FAIL a6:list  [raised=False applied=True]
13673:  FAIL a6:loaded  [entry down after corrupt stores]
13677:  FAIL a11:invalid  [service no-op]
13680:  FAIL a12:migrates  [after=1 expected=7]
13684:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
14261:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
14265:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
14266:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
14670:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
14686:  ok   a red script whose output has no FAIL line still names its reason
14689:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
15580:  ok   the build exits 0 with no FAIL line
15614:  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
15616:  ok   a build that dies without a FAIL line is red, naming its exit
19139:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
19140:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
19141:  FAIL a16:debug_inline  [TypeError('not serializable')]
19142:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
19144:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
19145:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
19148:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
20056:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
20684:  ok   the gate turns that refusal into a named FAIL and rc 1, not a traceback
23317:1 TEST SCRIPT(S) FAILED
```

1 TEST SCRIPT(S) FAILED (gate.log line 23317). Failing script lines include tests/golden.py (FAILED, line 100). Note: the ciproxy run was not diagnosed further; the FAIL lines above are verbatim.

VERDICT: FAIL

