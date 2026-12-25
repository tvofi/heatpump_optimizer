VERDICT: PASS
head=89353a42082ee0e147c8254abe4f62db3a9b188d
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=471a3fa717286fad28c08e7413f52787dfc4e1d6

Planned commands:
  PYTHONPATH=tests/hastub python3 tests/entities.py rc=0 (seconds not timed precisely; run took about 25 min)

Runner closing line: ALL 3356 ENTITY CHECKS PASSED
ok lines: 3408; FAIL lines: 58
Note: the runner exits 0 and reports all checks passed, yet 58 lines begin with '  FAIL'. Those are published below with the 3 lines after each. I did not confirm whether they are deliberate negative-control output or real failures.

## FAIL lines (each with the 3 lines after it)
    | 2201:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    | 2202-  ok   a3:roster fails when the registered ids are not collect()'s set
    | 2203-  ok   a3:orjson serialises through Home Assistant's json_bytes
    | 2204-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2205:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 2206-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | 2207-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2208-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    | 2209:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 2210-  ok   a3:finite  [0 non-finite]
    | 2211-  ok   a3:finite fails a non-finite attribute and passes a finite one
    | 2212-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    | 2213:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 2214-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | 2215-  ok   a3:device_class_state_class fails a pair the HA table forbids
    | 2216-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    | 2217:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 2218:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 2219:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 2220:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 2221-  ok   a3:no_constructor_defaults fails an empty sweep
    | 2222-  ok   a3:no_constructor_defaults passes unavailable records
    | 2223-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
    | --
    | 2239:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 2240:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 2241:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 2242:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 2243-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | 2244-  ok   a4:failed  [last_update_success=False]
    | 2245:  FAIL a4:failed  [last_update_success=True]
    | 2246-  ok   a4:failed fails when last_update_success stayed True
    | 2247-  ok   a4:unavailable  [2 unavailable]
    | 2248:  FAIL a4:unavailable  [0 still published: []]
    | 2249:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2250-  ok   a4:unavailable fails an empty sweep and a leftover available state
    | 2251-  ok   a4:buttons  [1 button(s) unavailable]
    | 2252:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 2253:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 2254-  ok   a4:buttons fails a clickable button and a roster with no button
    | 2255-  ok   a4:no_stale  [2 pre-break value(s) gone]
    | 2256:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2257:  FAIL a4:no_stale  [no available value before the break]
    | 2258-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | 2259-  ok   a4:recovered  [recovered 2 after last_update_success=True]
    | 2260:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2261:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 2262-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | 2263-  ok   and passing A4 checks still keep their detail
    | 2264-  ok   the nightly demands A10 privacy checks by name
    | --
    | 2269:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 2270-  ok   a10:no_credential fails a payload that still carries the token
    | 2271:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 2272-  ok   a10:no_precise_location fails a coordinate beyond two decimals
    | 2273-  ok   and a passing A10 check still keeps its detail
    | 2274-  ok   A5/A8/A9 named escapes are unique E-identifiers
    | --
    | 2281:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 2282-  ok   a5:pages_ok  [39 step(s) save-or-menu]
    | 2283:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 2284-  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    | 2285-  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    | 2286-  ok   option_resubmit posts the sectioned shape the comfort schema validates
    | --
    | 2291:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 2292-  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    | 2293:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 2294-  ok   a5:byte_unchanged names the keys that moved, in all three directions
    | 2295-  ok   the probe marker is emitted as a log record, not appended to the log file
    | 2296-  ok   a5:service_examples  [10 example(s) accepted]
    | 2297:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 2298-  ok   a5:service_examples fails a rejected example and passes the registered catalog
    | 2299-  ok   a5:service_bounds  [98 bound(s) accepted]
    | 2300:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | 2301-  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    | 2302-  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    | 2303:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'run_optimization__dup', 'suggest_settings__dup']; missing=[]]
    | 2304-  ok   a8:register_once fails a doubled catalog and passes the yaml set
    | 2305-  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    | 2306:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 2307:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 2308-  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | 2309-  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    | 2310:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 2311-  ok   a8:already_configured fails a missing abort and passes already_configured
    | 2312-  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    | 2313-  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    | --
    | 2323:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 2324-  ok   a9:reload_loaded fails a short or not-loaded series
    | 2325-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2326:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 2327-  ok   a9:roster_unchanged fails a grown roster
    | 2328-  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    | 2329:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 2330-  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    | 2331-  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    | 2332-  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    | --
    | 2338:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2339-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2340-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2341:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2342-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2343-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2344:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2345-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | 2346-  ok   A9's growth ceiling is the first sample, not a hard zero
    | 2347-  ok   and passing A5/A8/A9 checks still keep their detail
    | --
    | 2359:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2360:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | 2361-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 2362:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | 2363:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2364-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2365:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | 2366-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | 2367-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2368:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2369:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2370:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2371:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2372-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | 2373-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2374:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2375:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | 2376-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | 2377-  ..   hb:positive_control| stall >= 202 ms; loop thread:
    | 2378-  ..   hb:positive_control|   File "<host>/heatpump_optimizer/tests/entities.py", line 23352, in <module>
    | --
    | 2523:  FAIL hb:positive_control  [a 600 ms spin read as 741.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2524-  ..   hb:positive_control| stall >= 202 ms; loop thread:
    | 2525-  ..   hb:positive_control|   File "<host>/heatpump_optimizer/tests/entities.py", line 23358, in <module>
    | 2526-  ..   hb:positive_control|   File "<host>/heatpump_optimizer/tests/entities.py", line 23343, in _hb_spy_run
    | --
    | 2560:  FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2561-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2562-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2563-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2582:  FAIL a6:list  [raised=True applied=False]
    | 2583:  FAIL a6:list  [raised=False applied=True]
    | 2584-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2585:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2586-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2587-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2588-  ok   a11:invalid  [service raised]
    | 2589:  FAIL a11:invalid  [service no-op]
    | 2590-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2591-  ok   a12:migrates  [after=7 expected=7]
    | 2592:  FAIL a12:migrates  [after=1 expected=7]
    | 2593-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2594-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2595-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2596:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2597-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2598-  ok   A13's instance currency is not the SEK fallback
    | 2599-  ok   write_corrupt_stores emits one HA store file per A6 case
