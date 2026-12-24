# RESULT ciproxy-batchd-solver-679dbf48
VERDICT: FAIL
head=679dbf4851ba44084218f91389aeda498a4402e2
target=refs/heads/ciproxy/batchd-solver-679dbf48
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=1c636d072db29aadb73ab10680abd8582f9a84b3
## planned commands and rc
solve-1-group rc=0
solve-3-groups rc=0
physics_metamorphic rc=0
features_surface rc=1
features_actuation rc=0
features_model rc=0
env_drift rc=0
features_plan rc=0
features rc=0
entities rc=1
## physics XPASS lines, in full
## physics FAIL lines, in full
## FAIL lines (3 lines after each) and last 40 lines of each non-zero script log
### entities (rc=1)
    | 56:  FAIL architecture.md's module map lists every module in the package  [missing from the map: ['zone_learning.py']; named but not on disk: []]
    | 57-  ok   architecture.md's HA boundary names exactly the module-level importers
    | 58-  ok   architecture.md's function-level touchers are the tree's
    | 59-  ok   architecture.md's HA-free remainder is the tree's: every module but the named importers and the documented touchers
    | --
    | 2185:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    | 2186-  ok   a3:roster fails when the registered ids are not collect()'s set
    | 2187-  ok   a3:orjson serialises through Home Assistant's json_bytes
    | 2188-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2189:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 2190-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | 2191-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2192-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    | 2193:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 2194-  ok   a3:finite  [0 non-finite]
    | 2195-  ok   a3:finite fails a non-finite attribute and passes a finite one
    | 2196-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    | 2197:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 2198-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | 2199-  ok   a3:device_class_state_class fails a pair the HA table forbids
    | 2200-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    | 2201:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 2202:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 2203:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 2204:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 2205-  ok   a3:no_constructor_defaults fails an empty sweep
    | 2206-  ok   a3:no_constructor_defaults passes unavailable records
    | 2207-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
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
    | 2282:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_schedule__dup', 'set_thermal_parameters__dup', 'simulate_plan__dup']; missing=[]]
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
    | 2318-Task was destroyed but it is pending!
    | 2319-task: <Task pending name='Task-2420' coro=<_a9_never() done, defined at /home/user/heatpump_optimizer/tests/entities.py:22993> wait_for=<Future pending cb=[Task.task_wakeup()]>>
    | 2320-Task was destroyed but it is pending!
    | --
    | 2324:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
    | 2325-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2326-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2327:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2328-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | 2329-  ok   A9's growth ceiling is the first sample, not a hard zero
    | 2330-  ok   and passing A5/A8/A9 checks still keep their detail
    | --
    | 2342:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2343:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | 2344-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 2345:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | 2346:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2347-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2348:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | 2349-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | 2350-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2351:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2352:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2353:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2354:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2355-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | 2356-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2357:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2358:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | 2359-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | 2360-  ..   hb:positive_control| stall >= 204 ms; loop thread:
    | 2361-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23261, in <module>
    | --
    | 2506:  FAIL hb:positive_control  [a 600 ms spin read as 734.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2507-  ..   hb:positive_control| stall >= 208 ms; loop thread:
    | 2508-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23267, in <module>
    | 2509-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23252, in _hb_spy_run
    | --
    | 2543:  FAIL hb:positive_control  [a 600 ms spin read as 602.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2544-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2545-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2546-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2565:  FAIL a6:list  [raised=True applied=False]
    | 2566:  FAIL a6:list  [raised=False applied=True]
    | 2567-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2568:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2569-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2570-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2571-  ok   a11:invalid  [service raised]
    | 2572:  FAIL a11:invalid  [service no-op]
    | 2573-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2574-  ok   a12:migrates  [after=7 expected=7]
    | 2575:  FAIL a12:migrates  [after=1 expected=7]
    | 2576-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2577-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2578-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2579:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2580-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2581-  ok   A13's instance currency is not the SEK fallback
    | 2582-  ok   write_corrupt_stores emits one HA store file per A6 case
    | --
    | 3494:  FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1335 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    | 3495-  ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    | 3496-  ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    | 3497-  ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost
    | --
    | 4055:  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [seam: tests/features_actuation.py holds span 'R12-SEAM-modes-F: what is written and published reads the band in force at its time', whose home is tests/features_model.py; seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py]
    | 4056-  ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
    | 4057-  ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
    | 4058-  ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
    | --
    | 4060:  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:11309 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:66 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:106 binds _ds_split, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/featur]
    | 4061-  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
    | 4062:  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:11314 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py"]]
    | 4063-  ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
    | 4064-  ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a helper written differently stays the script's own when an inner scope shadows it
    | 4065-  ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
    | --
    | 4078:  FAIL R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=330 live=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners']]
    | 4079:  FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone']]
    | 4080:  FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "guard-missing: accuracy.py::heat_loss_refit decides on no 'settled'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'admitted('", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_cop_fold_blocked'", "guard-missing: defrost.py::DefrostDerate.observe decides on no 'delivered_ratio <= 0'", "guard-missing: draw_range.py::_fold_window decides on no 'not ceiling_frozen'", "guard-missing: draw_range.py::_fold_window decides on no 'takes_ceiling'", "guard-missing: draw_range.py::_fold_window decides on no 'not sweep and idle'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'unplanned_charge_rise_k'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'a.observed'"] sneak=['store: .async_persist( writes outside the async_save sink arm', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "unguarded-fold: planted.py::sneak reads the meter or its split and calls ['defrost.py::DefrostDerate.observe']"] reroute=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'route-missing: coordinator.py::_interval_measured_heat_kw never reaches coordinator.py::_planned_split'] seedless=['seed: heat_energy.py::HeatEnergyMeter.attribution not defined', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: heat_energy.py::HeatEnergyMeter.attributed']]
    | 4081-
    | 4082--- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    | 4083-  ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
--- last 40 lines
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   FAIL R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=330 live=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners']]
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone']]
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "guard-missing: accuracy.py::heat_loss_refit decides on no 'settled'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'admitted('", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_cop_fold_blocked'", "guard-missing: defrost.py::DefrostDerate.observe decides on no 'delivered_ratio <= 0'", "guard-missing: draw_range.py::_fold_window decides on no 'not ceiling_frozen'", "guard-missing: draw_range.py::_fold_window decides on no 'takes_ceiling'", "guard-missing: draw_range.py::_fold_window decides on no 'not sweep and idle'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'unplanned_charge_rise_k'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'a.observed'"] sneak=['store: .async_persist( writes outside the async_save sink arm', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "unguarded-fold: planted.py::sneak reads the meter or its split and calls ['defrost.py::DefrostDerate.observe']"] reroute=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'route-missing: coordinator.py::_interval_measured_heat_kw never reaches coordinator.py::_planned_split'] seedless=['seed: heat_energy.py::HeatEnergyMeter.attribution not defined', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: heat_energy.py::HeatEnergyMeter.attributed']]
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
    | 8 of 3336 ENTITY CHECKS FAILED
### features_surface (rc=1)
    | 1521:  FAIL the start gap of (-10.0, -6.0, 2.0, 1.0, 0.0) is -2.0  ['AttributeError("\'types.SimpleNamespace\' object has no attribute \'target\'")']
    | 1522:  FAIL the start gap of (-6.0, -10.0, 20.0, 1.0, 0.0) is -10.0  ['AttributeError("\'types.SimpleNamespace\' object has no attribute \'target\'")']
    | 1523:  FAIL the start gap of (-10.0, -10.0, 20.0, 1.0, -7.0) is -3.0  ['AttributeError("\'types.SimpleNamespace\' object has no attribute \'target\'")']
    | 1524:  FAIL the start gap of (-10.0, -10.0, 0.0, -3.0, 0.0) is -3.0  ['AttributeError("\'types.SimpleNamespace\' object has no attribute \'target\'")']
    | 1525:  FAIL the start gap of (-10.0, -10.0, 20.0, -3.0, -10.0) is -3.0  ['AttributeError("\'types.SimpleNamespace\' object has no attribute \'target\'")']
    | 1526-  ok   a step priced exactly at the cheap cut, under a dearer one, is cheap, not pre-heating
    | 1527-  ok   harsher weather ahead is a rise over the larger of this step's need and the horizon's mean, warm steps needing 0
    | 1528-
--- last 40 lines
    | lc: cause 166 (first occurrence; repeats log at DEBUG)
    | lc: cause 167 (first occurrence; repeats log at DEBUG)
    | lc: cause 168 (first occurrence; repeats log at DEBUG)
    | lc: cause 169 (first occurrence; repeats log at DEBUG)
    | lc: cause 170 (first occurrence; repeats log at DEBUG)
    | lc: cause 171 (first occurrence; repeats log at DEBUG)
    | lc: cause 172 (first occurrence; repeats log at DEBUG)
    | lc: cause 173 (first occurrence; repeats log at DEBUG)
    | lc: cause 174 (first occurrence; repeats log at DEBUG)
    | lc: cause 175 (first occurrence; repeats log at DEBUG)
    | lc: cause 176 (first occurrence; repeats log at DEBUG)
    | lc: cause 177 (first occurrence; repeats log at DEBUG)
    | lc: cause 178 (first occurrence; repeats log at DEBUG)
    | lc: cause 179 (first occurrence; repeats log at DEBUG)
    | lc: cause 180 (first occurrence; repeats log at DEBUG)
    | lc: cause 181 (first occurrence; repeats log at DEBUG)
    | lc: cause 182 (first occurrence; repeats log at DEBUG)
    | lc: cause 183 (first occurrence; repeats log at DEBUG)
    | lc: cause 184 (first occurrence; repeats log at DEBUG)
    | lc: cause 185 (first occurrence; repeats log at DEBUG)
    | lc: cause 186 (first occurrence; repeats log at DEBUG)
    | lc: cause 187 (first occurrence; repeats log at DEBUG)
    | lc: cause 188 (first occurrence; repeats log at DEBUG)
    | lc: cause 189 (first occurrence; repeats log at DEBUG)
    | lc: cause 190 (first occurrence; repeats log at DEBUG)
    | lc: cause 191 (first occurrence; repeats log at DEBUG)
    | lc: cause 192 (first occurrence; repeats log at DEBUG)
    | lc: cause 193 (first occurrence; repeats log at DEBUG)
    | lc: cause 194 (first occurrence; repeats log at DEBUG)
    | lc: cause 195 (first occurrence; repeats log at DEBUG)
    | lc: cause 196 (first occurrence; repeats log at DEBUG)
    | lc: cause 197 (first occurrence; repeats log at DEBUG)
    | lc: cause 198 (first occurrence; repeats log at DEBUG)
    | lc: cause 199 (first occurrence; repeats log at DEBUG)
    |   ok   only the newest 64 fenced causes are kept
    |   ok   a job whose worker Home Assistant's stop killed is not rerun; control: any other lost worker is
    |   ok   a write in flight is marked until it ends, and the last one takes its key along
    |   ok   a 2 MiB job to a worker that reads nothing times out; control: one that reads gets it whole
    | 
    | 5 of 1122 FEATURE CHECKS (surface) FAILED
### solve-check (rc=)
--- last 40 lines
    | 1 OptimizationResult
    | 3 OptimizationResult
