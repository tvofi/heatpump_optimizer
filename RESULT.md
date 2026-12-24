# ciproxy-4867-4e2da14c result

head=4e2da14c11c1deb78d308177fcda84e8c9796d5e
target=4e2da14c11c1deb78d308177fcda84e8c9796d5e
main=b91f022aa3237cee4d007076ffbea6ff721c4474
tree=ef464c041f13290a5c6639b5e45942afc65dc8b1

## Commands and rc
```
gate 1
structure 0
policy_lint 0
brief_lint 0
closure_nocopies 0
mutation_table 1
```

Commands: GATE_SCOPE=auto ./tests/run.sh; python3 tests/structure.py; node tools/policy/policy_lint.mjs; node tools/policy/brief_lint.mjs; python3 tests/closure.py no-copies; python3 tests/mutation_table.py --base origin/main --max 0

## FAIL lines (gate.out, all)
```
136:  [22:11:00] FAILED python3 tests/golden.py (188s)
214:  [23:51:57] FAILED python3 tests/stress.py (873s)
2968:  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
4435:  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
5379:  ok   a pump command that FAILED is not remembered as done
10715:  XFAIL (known defect) flat-price 1z valved (carnot=True): deferred_energy_cost credits cap COP, creating phantom savings  [sav=1.6533 def=-4.6834 buf=26.60->48.23]
10718:  XFAIL (known defect) flat-price 2z unvalved: equilibrium savings delta exceeds tolerance  [sav=-2.3952 sav%=-14.49% def=4.7357]
13140:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
13142:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
13143:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
13343:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
13347:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
13351:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13355:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13359:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13360:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13361:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
13362:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13376:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13377:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13378:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13379:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13382:  FAIL a4:failed  [last_update_success=True]
13385:  FAIL a4:unavailable  [0 still published: []]
13386:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13389:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13390:  FAIL a4:buttons  [no button entity in the enabled roster]
13393:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13394:  FAIL a4:no_stale  [no available value before the break]
13397:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13398:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13406:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13408:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13418:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
13420:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
13428:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
13430:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
13434:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
13437:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
13440:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['factory_reset__dup', 'set_mode__dup', 'suggest_settings__dup']; missing=[]]
13443:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
13444:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
13447:  FAIL a8:already_configured  [duplicate setup aborted as None]
13460:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
13463:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
13466:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
13475:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13478:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13481:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13496:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13497:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
13499:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
13500:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13502:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
13505:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
13506:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13507:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13508:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13511:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
13512:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
13660:  FAIL hb:positive_control  [a 600 ms spin read as 752.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13697:  FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13719:  FAIL a6:list  [raised=True applied=False]
13720:  FAIL a6:list  [raised=False applied=True]
13722:  FAIL a6:loaded  [entry down after corrupt stores]
13726:  FAIL a11:invalid  [service no-op]
13729:  FAIL a12:migrates  [after=1 expected=7]
13733:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
14311:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
14315:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
14316:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
14720:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
14736:  ok   a red script whose output has no FAIL line still names its reason
14739:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
15643:  ok   the build exits 0 with no FAIL line
15677:  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
15679:  ok   a build that dies without a FAIL line is red, naming its exit
19331:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
19332:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
19333:  FAIL a16:debug_inline  [TypeError('not serializable')]
19334:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
19336:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
19337:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
19340:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
20249:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
20885:  ok   the gate turns that refusal into a named FAIL and rc 1, not a traceback
24520:  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [125.6 s of solver CPU vs 1.8 s of reference CPU = 69.33x, over the 68.54x budget]
24555:1 of 133 STRESS CHECKS FAILED
24556:>>> FAILED: python3 tests/stress.py
24745:2 TEST SCRIPT(S) FAILED
```

## FAIL lines (mutation_table.out)
```
2:MUTATION TABLE REFUSED -- 559 unpinned site(s) against 632 at the ratchet base b91f022aa3237cee4d007076ffbea6ff721c4474, 1 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base origin/main` records every one a driver kills.
```

gate.out final line: 2 TEST SCRIPT(S) FAILED

VERDICT: FAIL
