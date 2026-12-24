head=ab8f1d389fc66671e114f8e900fef658d35c85c5
VERDICT: PART-FAIL whatif

# ciproxy-4909-whatif-ab8f1d38: RESULT

Planned commands, each with its rc (PYTHONPATH=tests/hastub; tests/mutation_table.py as the tests / mutation job drives it, --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120):

- features_plan rc=0
- class_ratchet rc=0
- doc_claims rc=1
- entities rc=0
- mutation rc=0

Last line of each log:
- class_ratchet.log: RESULT classes=27 controls_run=24 void=1 failed=0
- doc_claims.log: 1 of 485 checks FAILED
- entities.log: ALL 3301 ENTITY CHECKS PASSED
- features_plan.log: ALL 378 FEATURE CHECKS (PLAN SEAM) PASSED
- mutation.log: MUTATION TABLE PASSED

## FAIL lines with 3 lines of context, from every log (grep -n -A3 '^  FAIL')

### class_ratchet.log
```
(none)
```

### doc_claims.log
```
573:  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/features_plan.py: long units 0 -> 1; new: "What the live half never reads, so a move of it must ..."]
574-
575--- fault-slot help and Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)
576-  ok   every fault-slot help without the option beside it, and every Fault alarm row, names Fault hold and its 10 minutes
```

### entities.log
```
2162:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
2163-  ok   a3:roster fails when the registered ids are not collect()'s set
2164-  ok   a3:orjson serialises through Home Assistant's json_bytes
2165-  ok   a3:orjson  [0 failed HA json_bytes]
2166:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
2167-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
2168-  ok   a3:orjson  [0 failed HA json_bytes]
2169-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
2170:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
2171-  ok   a3:finite  [0 non-finite]
2172-  ok   a3:finite fails a non-finite attribute and passes a finite one
2173-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
2174:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
2175-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
2176-  ok   a3:device_class_state_class fails a pair the HA table forbids
2177-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
2178:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
2179:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
2180:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
2181:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
2182-  ok   a3:no_constructor_defaults fails an empty sweep
2183-  ok   a3:no_constructor_defaults passes unavailable records
2184-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
--
2195:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
2196:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
2197:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
2198:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
2199-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
2200-  ok   a4:failed  [last_update_success=False]
2201:  FAIL a4:failed  [last_update_success=True]
2202-  ok   a4:failed fails when last_update_success stayed True
2203-  ok   a4:unavailable  [2 unavailable]
2204:  FAIL a4:unavailable  [0 still published: []]
2205:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2206-  ok   a4:unavailable fails an empty sweep and a leftover available state
2207-  ok   a4:buttons  [1 button(s) unavailable]
2208:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
2209:  FAIL a4:buttons  [no button entity in the enabled roster]
2210-  ok   a4:buttons fails a clickable button and a roster with no button
2211-  ok   a4:no_stale  [2 pre-break value(s) gone]
2212:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2213:  FAIL a4:no_stale  [no available value before the break]
2214-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
2215-  ok   a4:recovered  [recovered 2 after last_update_success=True]
2216:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2217:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
2218-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
2219-  ok   and passing A4 checks still keep their detail
2220-  ok   the nightly demands A10 privacy checks by name
--
2225:  FAIL a10:no_credential  [token(s) in payload: secret-token]
2226-  ok   a10:no_credential fails a payload that still carries the token
2227:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
2228-  ok   a10:no_precise_location fails a coordinate beyond two decimals
2229-  ok   and a passing A10 check still keeps its detail
2230-  ok   A5/A8/A9 named escapes are unique E-identifiers
--
2237:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
2238-  ok   a5:pages_ok  [39 step(s) save-or-menu]
2239:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
2240-  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
2241-  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
2242-  ok   option_resubmit posts the sectioned shape the comfort schema validates
--
2247:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
2248-  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
2249:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
2250-  ok   a5:byte_unchanged names the keys that moved, in all three directions
2251-  ok   the probe marker is emitted as a log record, not appended to the log file
2252-  ok   a5:service_examples  [10 example(s) accepted]
2253:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
2254-  ok   a5:service_examples fails a rejected example and passes the registered catalog
2255-  ok   a5:service_bounds  [98 bound(s) accepted]
2256:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
2257-  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
2258-  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
2259:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_schedule__dup', 'apply_topology__dup', 'simulate_plan__dup']; missing=[]]
2260-  ok   a8:register_once fails a doubled catalog and passes the yaml set
2261-  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
2262:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
2263:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
2264-  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
2265-  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
2266:  FAIL a8:already_configured  [duplicate setup aborted as None]
2267-  ok   a8:already_configured fails a missing abort and passes already_configured
2268-  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
2269-  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
--
2279:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
2280-  ok   a9:reload_loaded fails a short or not-loaded series
2281-  ok   a9:roster_unchanged  [1 id(s) unchanged]
2282:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
2283-  ok   a9:roster_unchanged fails a grown roster
2284-  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
2285:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
2286-  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
2287-  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
2288-  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
--
2294:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2295-Task was destroyed but it is pending!
2296-task: <Task pending name='Task-2411' coro=<_a9_never() done, defined at tests/entities.py:22850> wait_for=<Future pending cb=[Task.task_wakeup()]>>
2297-Task was destroyed but it is pending!
--
2301:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
2302-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
2303-  ok   a9:roster_unchanged  [1 id(s) unchanged]
2304:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2305-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
2306-  ok   A9's growth ceiling is the first sample, not a hard zero
2307-  ok   and passing A5/A8/A9 checks still keep their detail
--
2319:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2320:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
2321-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
2322:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
2323:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2324-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2325:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
2326-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
2327-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
2328:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
2329:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2330:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2331:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2332-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
2333-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
2334:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
2335:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
2336-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
2337-  ..   hb:positive_control| stall >= 203 ms; loop thread:
2338-  ..   hb:positive_control|   File "tests/entities.py", line 23118, in <module>
--
2483:  FAIL hb:positive_control  [a 600 ms spin read as 736.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2484-  ..   hb:positive_control| stall >= 203 ms; loop thread:
2485-  ..   hb:positive_control|   File "tests/entities.py", line 23124, in <module>
2486-  ..   hb:positive_control|   File "tests/entities.py", line 23109, in _hb_spy_run
--
2520:  FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2521-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
2522-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
2523-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
--
2542:  FAIL a6:list  [raised=True applied=False]
2543:  FAIL a6:list  [raised=False applied=True]
2544-  ok   a6:loaded  [entry loaded after corrupt stores]
2545:  FAIL a6:loaded  [entry down after corrupt stores]
2546-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
2547-  ok   A6 stages four corrupt stores, not a carried anecdote
2548-  ok   a11:invalid  [service raised]
2549:  FAIL a11:invalid  [service no-op]
2550-  ok   a11:invalid fails a silent no-op and passes a raise
2551-  ok   a12:migrates  [after=7 expected=7]
2552:  FAIL a12:migrates  [after=1 expected=7]
2553-  ok   a12:migrates fails an unstamped older version and passes the current stamp
2554-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
2555-  ok   a13:currency  [coordinator='EUR' instance='EUR']
2556:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
2557-  ok   a13:currency fails a hardcoded SEK on an EUR instance
2558-  ok   A13's instance currency is not the SEK fallback
2559-  ok   write_corrupt_stores emits one HA store file per A6 case
```

### features_plan.log
```
(none)
```

### mutation.log
```
(none)
```

## Note
doc_claims.py exits 1 with "1 of 485 checks FAILED": the comment ratchet refuses one sentence over 40 words in tests/features_plan.py (long units 0 -> 1). That is the only FAILED check in doc_claims. entities.py exits 0 with "ALL 3301 ENTITY CHECKS PASSED"; its FAIL lines are the planted-fault controls' detected output, which the script prints by design.
