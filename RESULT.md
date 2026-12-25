
head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
golden_ref=a99100dcd8408acb9f335891607de08c7db4151e
tree: git status --porcelain (fresh clone) = empty; git update-index --refresh rc=0
inert_reads=12 (tests/entities.py recording; at most 200, so no strace extract)
host_probe rc=0 (21.509 s)
Planned commands:
  tests/entities.py rc=1 seconds=3246.1
  python3 -I tools/audit/fold_ledger.py check: NOT RUN (not in this brief's part-a scope)

Reason for rc=1: the script's own summary line: '3 of 3401 ENTITY CHECKS FAILED'. Failing checks (lines beginning FAIL, with 3 lines after, as '    | '):
    | 302:  FAIL P2 owners: every registry fact has a null-control plant  [unplanted=['dso_product_write']]
    | 303:  FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)  [planted={'two_zone_enabled': {'two_zone_enabled'}, 'wood_furnace_on': {'wood_furnace_on'}, 'dhw_enabled': {'dhw_enabled'}, 'state_age': {'state_age'}, 'on_threshold_kw': {'on_threshold_kw'}, 'plan_running_rule': {'plan_running_rule'}, 'peak_tie_rule': {'peak_tie_rule'}, 'cyclic_range_wrap': {'cyclic_range_wrap'}, 'cop_law_fork': {'cop_law_fork'}, 'zone_setpoint_names': {'zone_setpoint_names'}, 'slot_floor_rule': {'slot_floor_rule'}, 'savings_percentage': {'savings_percentage'}, 'pv_covered_price': {'pv_covered_price'}, 'plan_spend': {'plan_spend'}, 'adopted_currency_passed': {'adopted_currency_passed'}, 'meter_floor_rows': {'meter_floor_rows'}, 'supply_switch_reading': {'supply_switch_reading'}, 'option_reparse': {'option_reparse'}, 'entity_write_domain': {'entity_write_domain'}, 'hour_clock': {'hour_clock'}, 'power_state_kw': {'power_state_kw'}, 'channel_active_kw': {'channel_active_kw'}, 'dhw_window_in_force': {'dhw_window_in_force'}, 'defrost_standoff': {'defrost_standoff'}, 'scenario_currency_mismatch': {'scenario_currency_mismatch'}, 'scenario_stat_unit_scale': {'scenario_stat_unit_scale'}, 'window_overlap': {'window_overlap'}, 'killed_worker_reap': {'killed_worker_reap'}, 'entry_key_placement': {'entry_key_placement'}, 'planned_split': {'planned_split'}, 'loss_residual_gate': {'loss_residual_gate'}, 'sensor_trajectory': {'sensor_trajectory'}, 'billed_window_pad': {'billed_window_pad'}, 'plan_window_count': {'plan_window_count'}, 'evidence_attributes': {'evidence_attributes'}, 'ranked_peak_lists': {'ranked_peak_lists'}, 'window_partition': {'window_partition'}, 'window_starts_walk': {'window_starts_walk'}, 'water_heat_capacity': {'water_heat_capacity'}, 'naive_instant_zone': {'naive_instant_zone'}, 'evidence_cap': {'evidence_cap'}, 'stored_instant_decode': {'stored_instant_decode'}, 'elapsed_seconds_owner': {'elapsed_seconds_owner'}} unfenced={'fenced_cycle_step'} tail={'valve': (set(), set()), 'follow': (set(), set()), 'publish': (set(), set()), 'actuate': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'hand_back': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'answer_dropped': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'tail_bare': ({'fenced_cycle_step', 'dhw_enabled', 'supply_switch_reading', 'elapsed_seconds_owner', 'entity_write_domain', 'channel_active_kw', 'dhw_window_in_force'}, {'fenced_cycle_step'})} step_gone={'fenced_cycle_step'} new_fence=set() new_cycle_fn={'fenced_cycle_step'} renamed={'on_threshold_kw'}]
    | 304-  ok   D17-s3-51: every consumer of the flat every-day hot-water windows, followed from each attribute load through locals, returns and same-module parameters, is a resolver or a dispositioned no-instant read; none stale, and the walk found its two sources (its own precondition)
    | 305-  ok   and the consumers census fails on each planted flat read: the pre-fix countdown, a returned set, a parameter (null controls)
    | 306-
    | --
    | 2228:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    | 2229-  ok   a3:roster fails when the registered ids are not collect()'s set
    | 2230-  ok   a3:orjson serialises through Home Assistant's json_bytes
    | 2231-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2232:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 2233-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | 2234-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2235-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    | 2236:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 2237-  ok   a3:finite  [0 non-finite]
    | 2238-  ok   a3:finite fails a non-finite attribute and passes a finite one
    | 2239-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    | 2240:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 2241-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | 2242-  ok   a3:device_class_state_class fails a pair the HA table forbids
    | 2243-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    | 2244:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 2245:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 2246:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 2247:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 2248-  ok   a3:no_constructor_defaults fails an empty sweep
    | 2249-  ok   a3:no_constructor_defaults passes unavailable records
    | 2250-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
    | --
    | 2266:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 2267:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 2268:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 2269:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 2270-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | 2271-  ok   a4:failed  [last_update_success=False]
    | 2272:  FAIL a4:failed  [last_update_success=True]
    | 2273-  ok   a4:failed fails when last_update_success stayed True
    | 2274-  ok   a4:unavailable  [2 unavailable]
    | 2275:  FAIL a4:unavailable  [0 still published: []]
    | 2276:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2277-  ok   a4:unavailable fails an empty sweep and a leftover available state
    | 2278-  ok   a4:buttons  [1 button(s) unavailable]
    | 2279:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 2280:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 2281-  ok   a4:buttons fails a clickable button and a roster with no button
    | 2282-  ok   a4:no_stale  [2 pre-break value(s) gone]
    | 2283:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2284:  FAIL a4:no_stale  [no available value before the break]
    | 2285-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | 2286-  ok   a4:recovered  [recovered 2 after last_update_success=True]
    | 2287:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2288:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 2289-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | 2290-  ok   and passing A4 checks still keep their detail
    | 2291-  ok   the nightly demands A10 privacy checks by name
    | --
    | 2296:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 2297-  ok   a10:no_credential fails a payload that still carries the token
    | 2298:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 2299-  ok   a10:no_precise_location fails a coordinate beyond two decimals
    | 2300-  ok   and a passing A10 check still keeps its detail
    | 2301-  ok   A5/A8/A9 named escapes are unique E-identifiers
    | --
    | 2308:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 2309-  ok   a5:pages_ok  [39 step(s) save-or-menu]
    | 2310:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 2311-  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    | 2312-  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    | 2313-  ok   option_resubmit posts the sectioned shape the comfort schema validates
    | --
    | 2318:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 2319-  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    | 2320:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 2321-  ok   a5:byte_unchanged names the keys that moved, in all three directions
    | 2322-  ok   the probe marker is emitted as a log record, not appended to the log file
    | 2323-  ok   a5:service_examples  [10 example(s) accepted]
    | 2324:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 2325-  ok   a5:service_examples fails a rejected example and passes the registered catalog
    | 2326-  ok   a5:service_bounds  [98 bound(s) accepted]
    | 2327:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    | 2328-  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    | 2329-  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    | 2330:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'set_away__dup', 'set_mode__dup']; missing=[]]
    | 2331-  ok   a8:register_once fails a doubled catalog and passes the yaml set
    | 2332-  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    | 2333:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 2334:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 2335-  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | 2336-  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    | 2337:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 2338-  ok   a8:already_configured fails a missing abort and passes already_configured
    | 2339-  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    | 2340-  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    | --
    | 2350:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 2351-  ok   a9:reload_loaded fails a short or not-loaded series
    | 2352-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2353:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 2354-  ok   a9:roster_unchanged fails a grown roster
    | 2355-  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    | 2356:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 2357-  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    | 2358-  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    | 2359-  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    | --
    | 2365:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2366-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2367-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2368:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2369-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2370-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2371:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2372-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | 2373-  ok   A9's growth ceiling is the first sample, not a hard zero
    | 2374-  ok   and passing A5/A8/A9 checks still keep their detail
    | --
    | 2386:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2387:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | 2388-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 2389:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | 2390:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2391-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2392:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | 2393-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | 2394-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2395:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2396:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2397:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2398:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2399-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | 2400-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2401:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2402:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | 2403-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | 2404-  ..   hb:positive_control| stall >= 211 ms; loop thread:
    | 2405-  ..   hb:positive_control|   File "<host>/clos-a/tests/closure.py", line 5817, in <module>
    | --
    | 2622:  FAIL hb:positive_control  [a 600 ms spin read as 811.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2623-  ..   hb:positive_control| stall >= 209 ms; loop thread:
    | 2624-  ..   hb:positive_control|   File "<host>/clos-a/tests/closure.py", line 5817, in <module>
    | 2625-  ..   hb:positive_control|   File "<host>/clos-a/tests/closure.py", line 5660, in main
    | --
    | 2677:  FAIL hb:positive_control  [a 600 ms spin read as 601.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2678-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2679-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2680-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2704:  FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
    | 2705-  ok   pub:before_extra_solve  [plans held: []]
    | 2706:  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    | 2707-  ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    | 2708-  ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 31 s]
    | 2709-  ok   pub:before_next_solve  [plans held: []]
    | 2710:  FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
    | 2711:  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    | 2712:  FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    | 2713-  ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    | 2714-  ok   pub:before_next_solve  [plans held: []]
    | 2715-  ok   pub:before_extra_solve  [plans held: []]
    | 2716:  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
    | 2717-  ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    | 2718:  FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    | 2719-  ok   pub:before_next_solve  [plans held: []]
    | 2720-  ok   pub:before_extra_solve  [plans held: []]
    | 2721-  ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    | --
    | 2723:  FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
    | 2724-  ok   pub:before_next_solve  [plans held: []]
    | 2725-  ok   pub:before_extra_solve  [plans held: []]
    | 2726-  ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    | 2727:  FAIL pub:quiet  [no request, no extra solve: []]
    | 2728:  FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    | 2729:  FAIL pub:before_next_solve  [plans held: []]
    | 2730:  FAIL pub:before_extra_solve  [plans held: []]
    | 2731:  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    | 2732-  ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    | 2733-
    | 2734--- Nightly leftover A6/A11/A12/A13
    | --
    | 2738:  FAIL a6:list  [raised=True applied=False]
    | 2739:  FAIL a6:list  [raised=False applied=True]
    | 2740-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2741:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2742-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2743-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2744-  ok   a11:invalid  [service raised]
    | 2745:  FAIL a11:invalid  [service no-op]
    | 2746-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2747-  ok   a12:migrates  [after=7 expected=7]
    | 2748:  FAIL a12:migrates  [after=1 expected=7]
    | 2749-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2750-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2751-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2752:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2753-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2754-  ok   A13's instance currency is not the SEK fallback
    | 2755-  ok   write_corrupt_stores emits one HA store file per A6 case
    | --
    | 4210:  FAIL R10 N-no-expiry barrier: every 'entry covering now' lookup goes through plan_step.covering_index or is on the reasoned list with its exact count  [mismatch {('zone_learning.py', '_rows'): (1, 0)}; read 5 lookups in 139 modules; planted=[('coordinator.py', '_weather_series'), ('plan_step.py', 'covering_index'), ('planted.py', 'count_bool'), ('planted.py', 'count_if'), ('planted.py', 'count_int'), ('planted.py', 'count_sub'), ('planted.py', 'current'), ('planted.py', 'from_alias'), ('planted.py', 'from_bisect'), ('planted.py', 'imp_alias'), ('planted.py', 'max_and_other'), ('planted.py', 'max_gen'), ('planted.py', 'max_list'), ('planted.py', 'max_reversed_cmp'), ('planted.py', 'max_strict_enumerate'), ('planted.py', 'max_strict_range'), ('planted.py', 'mod_alias'), ('planted.py', 'mod_plain'), ('planted.py', 'rev_next'), ('planted.py', 'right_of_any_object'), ('planted.py', 'slice_next'), ('sysid.py', '_probe_waits'), ('sysid.py', 'experiment_interval')]]
    | 4211-  ok   R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held
    | 4212-  ok   R12 N-log-flood barrier owners: every latched log call in the package, through any function relaying its owner, names an owner that outlives the cycle
    | 4213-  ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads

Last 60 lines of the log:
    | -- The per-span table is INERT (R11-CI-CASE-SELECT-P3)
    |   ok   a diff touching only tests/case_closures.json scopes to no script (the table is INERT, no gate file), while the same diff with tests/case_select.py runs every script
    | 
    | -- The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)
    |   ok   tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home
    |   ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
    |   ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
    |   ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
    |   ok   null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused
    |   ok   null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds
    |   ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
    |   ok   null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own
    |   ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
    |   ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a helper written differently stays the script's own when an inner scope shadows it
    |   ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
    |   ok   census (a class body's order against CPython): 7918 class-body reads of X over generated bodies (21 binding forms, 18 read positions), every read the guard decides is the one CPython made, each form is decided as the order rule states, and the guard decides reads both ways
    |   ok   null control (copy, the tree read): a seam script's copy of a binding only tests/plants.py holds is refused once that file is in the tree, and not before
    |   ok   null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, `lines` a cap and `spans` and every `seam_pins` list frozen, so a span appended and the manifest re-recorded in the same diff is a raise on both, a new pin and a dropped span id are raises, `lines` re-recorded down is routine, and an unchanged manifest is none
    |   ok   mutpin: the solver status, next and last optimisation sensors publish the payload's own value
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 144, mutator arm 119, tripwire 140), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    | 3 of 3401 ENTITY CHECKS FAILED
VERDICT: FAIL tests/entities.py rc=1 (3 of 3401 entity checks failed; see the FAIL lines above)
