# Result: ciproxy-batchb-459a8346-entities (#4918 batch B, tests/entities.py whole)

head=459a8346896673f7eb0c73476d1fce1da76ff1b0
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=92f60494c82fa44d3dd09f36dad8c0adfcb730fb
entities rc=1 seconds=1967
check count: 1 of 3335 ENTITY CHECKS FAILED
PYTHONPATH=tests/hastub, venv python 3.14, pinned tests/requirements-ci.txt installed with --require-hashes
Traceback lines in the log: 16; ModuleNotFoundError lines: 0

## Every FAIL line with the 3 lines after it (lines containing FAIL, plus three following)
```
    | 1981:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    | 1982-  ok   R11-HOTFIX-10416: scenario-savings entry reload: setup schedules the backfill (precondition)
    | 1983-  ok   #4469: scenario-savings entry reload: nothing is held under the entry id in hass.data
    | 1984:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    | 1985:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
    | 1986-  ok   R11-HOTFIX-10416 harness fidelity control: a None return unloads, every callback runs
    | 1987-  ok   R11-HOTFIX-10416 harness fidelity control: a coroutine return is awaited and unloads
    | 1988-  ok   R11-HOTFIX-10416 census precondition: every 'async_on_unload' string is a getattr(entry, ..) assigned to on_unload
    | --
    | 2074:  FAIL run.sh leases a FULL or stress run itself, for the scripts that measure alone, and a second one waits  [need=['lease', 'lease', 'slot', 'slot', 'slot'] waited=True rc=[3] released=True; run.sh must lease every run_always script but an explicit 'none', and give a 'slot' answer the pool rather than the exclusive lease]
    | 2075-  ok   the heavy-slot capacity is the cap unless the owner raises it (#2267)
    | 2076-lease class: dispatched=47 (floor 30) lease=['tests/stress.py', 'tests/harness_headers.py'] slot=18 none=27 unleased_but_heavy=[]
    | 2077-  ok   every script run.sh dispatches through `leased` is classified, and none heavy is left unleased (#2341)
    | --
    | 2180:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    | 2181-  ok   a3:roster fails when the registered ids are not collect()'s set
    | 2182-  ok   a3:orjson serialises through Home Assistant's json_bytes
    | 2183-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2184:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 2185-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | 2186-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2187-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    | 2188:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 2189-  ok   a3:finite  [0 non-finite]
    | 2190-  ok   a3:finite fails a non-finite attribute and passes a finite one
    | 2191-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    | 2192:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 2193-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | 2194-  ok   a3:device_class_state_class fails a pair the HA table forbids
    | 2195-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    | 2196:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 2197:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 2198:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 2199:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 2200-  ok   a3:no_constructor_defaults fails an empty sweep
    | 2201-  ok   a3:no_constructor_defaults passes unavailable records
    | 2202-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
    | --
    | 2218:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 2219:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 2220:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 2221:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 2222-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | 2223-  ok   a4:failed  [last_update_success=False]
    | 2224:  FAIL a4:failed  [last_update_success=True]
    | 2225-  ok   a4:failed fails when last_update_success stayed True
    | 2226-  ok   a4:unavailable  [2 unavailable]
    | 2227:  FAIL a4:unavailable  [0 still published: []]
    | 2228:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2229-  ok   a4:unavailable fails an empty sweep and a leftover available state
    | 2230-  ok   a4:buttons  [1 button(s) unavailable]
    | 2231:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 2232:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 2233-  ok   a4:buttons fails a clickable button and a roster with no button
    | 2234-  ok   a4:no_stale  [2 pre-break value(s) gone]
    | 2235:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2236:  FAIL a4:no_stale  [no available value before the break]
    | 2237-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | 2238-  ok   a4:recovered  [recovered 2 after last_update_success=True]
    | 2239:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2240:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 2241-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | 2242-  ok   and passing A4 checks still keep their detail
    | 2243-  ok   the nightly demands A10 privacy checks by name
    | --
    | 2248:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 2249-  ok   a10:no_credential fails a payload that still carries the token
    | 2250:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 2251-  ok   a10:no_precise_location fails a coordinate beyond two decimals
    | 2252-  ok   and a passing A10 check still keeps its detail
    | 2253-  ok   A5/A8/A9 named escapes are unique E-identifiers
    | --
    | 2260:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 2261-  ok   a5:pages_ok  [39 step(s) save-or-menu]
    | 2262:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 2263-  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    | 2264-  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    | 2265-  ok   option_resubmit posts the sectioned shape the comfort schema validates
    | --
    | 2270:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 2271-  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    | 2272:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 2273-  ok   a5:byte_unchanged names the keys that moved, in all three directions
    | 2274-  ok   the probe marker is emitted as a log record, not appended to the log file
    | 2275-  ok   a5:service_examples  [10 example(s) accepted]
    | 2276:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 2277-  ok   a5:service_examples fails a rejected example and passes the registered catalog
    | 2278-  ok   a5:service_bounds  [98 bound(s) accepted]
    | 2279:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | 2280-  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    | 2281-  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    | 2282:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_schedule__dup', 'diagnose_interval__dup', 'set_mode__dup']; missing=[]]
    | 2283-  ok   a8:register_once fails a doubled catalog and passes the yaml set
    | 2284-  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    | 2285:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 2286:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 2287-  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | 2288-  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    | 2289:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 2290-  ok   a8:already_configured fails a missing abort and passes already_configured
    | 2291-  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    | 2292-  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    | --
    | 2302:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 2303-  ok   a9:reload_loaded fails a short or not-loaded series
    | 2304-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2305:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 2306-  ok   a9:roster_unchanged fails a grown roster
    | 2307-  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    | 2308:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 2309-  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    | 2310-  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    | 2311-  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    | --
    | 2317:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2318-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2319-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2320:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2321-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2322-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2323:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2324-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | 2325-  ok   A9's growth ceiling is the first sample, not a hard zero
    | 2326-  ok   and passing A5/A8/A9 checks still keep their detail
    | --
    | 2338:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2339:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | 2340-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 2341:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | 2342:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2343-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2344:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | 2345-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | 2346-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2347:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2348:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2349:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2350:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2351-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | 2352-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2353:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2354:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | 2355-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | 2356-  ..   hb:positive_control| stall >= 204 ms; loop thread:
    | 2357-  ..   hb:positive_control|   File "<box>/ line 23220, in <module>
    | --
    | 2502:  FAIL hb:positive_control  [a 600 ms spin read as 758.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2503-  ..   hb:positive_control| stall >= 204 ms; loop thread:
    | 2504-  ..   hb:positive_control|   File "<box>/ line 23226, in <module>
    | 2505-  ..   hb:positive_control|   File "<box>/ line 23211, in _hb_spy_run
    | --
    | 2539:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2540-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2541-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2542-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2561:  FAIL a6:list  [raised=True applied=False]
    | 2562:  FAIL a6:list  [raised=False applied=True]
    | 2563-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2564:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2565-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2566-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2567-  ok   a11:invalid  [service raised]
    | 2568:  FAIL a11:invalid  [service no-op]
    | 2569-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2570-  ok   a12:migrates  [after=7 expected=7]
    | 2571:  FAIL a12:migrates  [after=1 expected=7]
    | 2572-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2573-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2574-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2575:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2576-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2577-  ok   A13's instance currency is not the SEK fallback
    | 2578-  ok   write_corrupt_stores emits one HA store file per A6 case
    | --
    | 3156:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
    | 3157-  ok   and the same jobs under a passing run conclusion are still PASSED
    | 3158-  ok   and when no job failed the report names the run's conclusion as the evidence
    | 3159-  ok   pick_runs picks the newest concluded and newest in-flight by created_at, not by listing order
    | 3160:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
    | 3161:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
    | 3162-  ok   a run carrying no created_at is UNREADABLE, not a KeyError and not a verdict
    | 3163-  ok   a jobs page that does not carry every job of the run is UNREADABLE, not a partial answer
    | 3164-  ok   a stale first listing is corroborated before the nightly is called ABSENT, and a nightly every listing agrees is old stays ABSENT
    | --
    | 3567:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
    | 3568-  ok   the coverage lanes' queue runs each script once, longest-timed unit first
    | 3569-  ok   the coverage stage's per/walls.tsv times every measured script and carries each reused script's base wall
    | 3570-  ok   a measured script's late-writing descendant is waited for, not recorded as nodata
    | --
    | 3583:  ok   a red script whose output has no FAIL line still names its reason
    | 3584-  ok   the nightly scope still refuses with exit 1 on the same baseline
    | 3585-  ok   a green baseline takes no verdict at either scope; the table proceeds
    | 3586:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
    | 3587-  ok   and a passing run yields no failing check name
    | 3588-  ok   off CI a mutant's stress.py run waits for the gate lease; on a CI runner it runs at once (null control)
    | 3589-  ok   the baseline drives its drivers over every worker tree at once
    | --
    | 4106:1 of 3335 ENTITY CHECKS FAILED
```

## Last 40 lines of the log
```
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 328 seams (consumer arm 143, mutator arm 119, tripwire 138), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | 1 of 3335 ENTITY CHECKS FAILED
```

reason: entities.py exited rc=1 with footer '1 of 3335 ENTITY CHECKS FAILED'; 69 FAIL-prefixed lines are printed above and the single failing check is not identified in this record

VERDICT: FAIL
