VERDICT: FAIL derive_closures.sh exited 1 before its merge step (see the run.log); tests/closures.json is unchanged

head=4804da1f5e767f46774ad7a61462bbf782362320
target=4804da1f5e767f46774ad7a61462bbf782362320
main=4230235afb
tree=4a6be2340e452fe68b82c3824f8d911a690f9e72

Planned commands and rc:
- tests/derive_closures.sh (45 scripts, 4 lanes): RC=1
- tests/entities.py: rc in tests.summary below
- tests/features.py, tests/features_surface.py, tests/harness_headers.py, tests/class_ratchet.py: rc in tests.summary below

Closure entries that would change: none written. The derivation stops with rc=1 before the merge, so closures.diff is empty (0 lines: 0). Which entries would change is not measured here.
Restored after derivation: dev/audit/rounds/round4/D6/claims.json and claims.md (rewritten as a side effect, reverted).

Scripts recorded with rc other than 0 (derive_closures.sh):
    |   [16:53:25] done   tests/features.py (exit 1)
    |   [17:00:17] done   tests/harness_headers.py (exit 1)
    |   [17:04:14] done   tests/features_surface.py (exit 1)
    |   [17:12:20] done   tests/entities.py (exit 1)
    |   [17:14:32] done   tests/class_ratchet.py (exit 1)
    |   tests/class_ratchet.py (exit 1) -- see the run output
    |   tests/entities.py (exit 1) -- see the run output
    |   tests/features.py (exit 1) -- see the run output
    |   tests/features_surface.py (exit 1) -- see the run output
    |   tests/harness_headers.py (exit 1) -- see the run output

Direct runs (tests.summary):
    | === tests/entities.py
    | rc=124
    | === tests/features.py
    | rc=1
    | === tests/features_surface.py
    | rc=1
    | === tests/harness_headers.py
    | rc=1
    | === tests/class_ratchet.py
    | rc=1

FAIL lines for entities (with the 3 lines after each):
    | 56:  FAIL architecture.md's module map lists every module in the package  [missing from the map: ['zone_learning.py']; named but not on disk: []]
    | 57-  ok   architecture.md's HA boundary names exactly the module-level importers
    | 58-  ok   architecture.md's function-level touchers are the tree's
    | 59-  ok   architecture.md's HA-free remainder is the tree's: every module but the named importers and the documented touchers
    | --
    | 196:  FAIL coordinator methods read those hubs through _ctx, not raw self  [left as self._X: _init_thermal_learning:3652]
    | 197-  ok   facade symbols stay importable from heatpump_optimizer.coordinator
    | 198-
    | 199--- S2 zero-state helpers at module level (#193)
    | --
    | 287:  FAIL P2 owners: elapsed_seconds_owner is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live  [SEAM ['zone_learning.py:170 in GroupWatch._rows'] OWNER-MISSING [] STALE-DISPOSITION [] DEAD-RULE False (hits=10)]
    | 288-  ok   P2 owners: scenario_currency_mismatch is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    | 289-  ok   P2 owners: scenario_stat_unit_scale is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    | 290-  ok   P2 owners: supply_switch_reading is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live
    | --
    | 300:  FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)  [planted={'two_zone_enabled': {'elapsed_seconds_owner', 'two_zone_enabled'}, 'wood_furnace_on': {'elapsed_seconds_owner', 'wood_furnace_on'}, 'dhw_enabled': {'elapsed_seconds_owner', 'dhw_enabled'}, 'state_age': {'elapsed_seconds_owner', 'state_age'}, 'on_threshold_kw': {'elapsed_seconds_owner', 'on_threshold_kw'}, 'plan_running_rule': {'plan_running_rule', 'elapsed_seconds_owner'}, 'peak_tie_rule': {'elapsed_seconds_owner', 'peak_tie_rule'}, 'cyclic_range_wrap': {'cyclic_range_wrap', 'elapsed_seconds_owner'}, 'cop_law_fork': {'elapsed_seconds_owner', 'cop_law_fork'}, 'zone_setpoint_names': {'elapsed_seconds_owner', 'zone_setpoint_names'}, 'slot_floor_rule': {'slot_floor_rule', 'elapsed_seconds_owner'}, 'savings_percentage': {'savings_percentage', 'elapsed_seconds_owner'}, 'pv_covered_price': {'pv_covered_price', 'elapsed_seconds_owner'}, 'plan_spend': {'elapsed_seconds_owner', 'plan_spend'}, 'adopted_currency_passed': {'adopted_currency_passed', 'elapsed_seconds_owner'}, 'meter_floor_rows': {'elapsed_seconds_owner', 'meter_floor_rows'}, 'supply_switch_reading': {'supply_switch_reading', 'elapsed_seconds_owner'}, 'option_reparse': {'elapsed_seconds_owner', 'option_reparse'}, 'entity_write_domain': {'elapsed_seconds_owner', 'entity_write_domain'}, 'hour_clock': {'hour_clock', 'elapsed_seconds_owner'}, 'power_state_kw': {'elapsed_seconds_owner', 'power_state_kw'}, 'channel_active_kw': {'elapsed_seconds_owner', 'channel_active_kw'}, 'dhw_window_in_force': {'elapsed_seconds_owner', 'dhw_window_in_force'}, 'defrost_standoff': {'elapsed_seconds_owner', 'defrost_standoff'}, 'scenario_currency_mismatch': {'elapsed_seconds_owner', 'scenario_currency_mismatch'}, 'scenario_stat_unit_scale': {'elapsed_seconds_owner', 'scenario_stat_unit_scale'}} unfenced={'elapsed_seconds_owner', 'fenced_cycle_step'} renamed={'elapsed_seconds_owner', 'on_threshold_kw'}]
    | 301-  ok   D17-s3-51: every consumer of the flat every-day hot-water windows, followed from each attribute load through locals, returns and same-module parameters, is a resolver or a dispositioned no-instant read; none stale, and the walk found its two sources (its own precondition)
    | 302-  ok   and the consumers census fails on each planted flat read: the pre-fix countdown, a returned set, a parameter (null controls)
    | 303-
    | --
    | 319:  FAIL no migrated module reads a key off a mapping outside a dispositioned site; every module with a mapping read is migrated, residual or not an entry reader; no entry is stale  [STRAY [] STALE [] UNCLASSIFIED ['zone_learning.py'] RESIDUAL-STALE [] (hits=312)]
    | 320-
    | 321--- P6: every read has a producer (round-9 class barrier)
    | 322-  ok   the payload carries the optimizer's own horizon, so the plan sensors publish 12 h for a 12 h plan rather than a constant 24 (D14-s1-02)
    | --
    | 1986:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    | 1987-  ok   R11-HOTFIX-10416: scenario-savings entry reload: setup schedules the backfill (precondition)
    | 1988-  ok   #4469: scenario-savings entry reload: nothing is held under the entry id in hass.data
    | 1989:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    | 1990:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
    | 1991-  ok   R11-HOTFIX-10416 harness fidelity control: a None return unloads, every callback runs
    | 1992-  ok   R11-HOTFIX-10416 harness fidelity control: a coroutine return is awaited and unloads
    | 1993-  ok   R11-HOTFIX-10416 census precondition: every 'async_on_unload' string is a getattr(entry, ..) assigned to on_unload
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
    | 2282:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'reset_heat_loss_learners__dup', 'set_boost__dup']; missing=[]]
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
    | 2357-  ..   hb:positive_control|   File "tests/entities.py", line 23239, in <module>
    | --
    | 2502:  FAIL hb:positive_control  [a 600 ms spin read as 770.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2503-  ..   hb:positive_control| stall >= 204 ms; loop thread:
    | 2504-  ..   hb:positive_control|   File "tests/entities.py", line 23245, in <module>
    | 2505-  ..   hb:positive_control|   File "tests/entities.py", line 23230, in _hb_spy_run
    | --
    | 2539:  FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2540-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2541-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2542-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2560:  FAIL a6:list  [raised=True applied=False]
    | 2561:  FAIL a6:list  [raised=False applied=True]
    | 2562-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2563:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2564-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2565-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2566-  ok   a11:invalid  [service raised]
    | 2567:  FAIL a11:invalid  [service no-op]
    | 2568-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2569-  ok   a12:migrates  [after=7 expected=7]
    | 2570:  FAIL a12:migrates  [after=1 expected=7]
    | 2571-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2572-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2573-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2574:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2575-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2576-  ok   A13's instance currency is not the SEK fallback
    | 2577-  ok   write_corrupt_stores emits one HA store file per A6 case
    | --
    | 3155:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
    | 3156-  ok   and the same jobs under a passing run conclusion are still PASSED
    | 3157-  ok   and when no job failed the report names the run's conclusion as the evidence
    | 3158-  ok   pick_runs picks the newest concluded and newest in-flight by created_at, not by listing order
    | 3159:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
last 40 lines of entities:
    |   ok   replay mask:entities_list_ids_take_their_numbered_role
    |   ok   replay mask:a_payload_that_is_no_document_has_no_violation
    |   ok   replay mask:id_under_key_off_the_allowlist_seals_masked
    |   ok   replay mask:id_under_list_beside_a_non_id_seals_masked
    |   ok   replay mask:id_in_list_under_a_kept_key_beside_a_non_id_seals_masked
    |   ok   replay mask:id_in_list_under_an_entities_key_beside_a_non_id_seals_masked
    |   ok   replay mask:build_export_passes_conf_to_document
    |   ok   replay mask:debugger_replay_document_passes_conf_to_document
    |   ok   replay mask:clean_export_writes_a_non_empty_replay
    |   ok   replay mask:planted_unmasked_id_still_refused
    |   ok   replay leak_copy:bool_under_a_credential_key_is_no_credential
    |   ok   replay leak_copy:copy_inside_a_list_dropped
    |   ok   replay leak_copy:string_copy_in_attribute_dropped
    |   ok   replay leak_copy:number_copy_refused_naming_its_place_not_its_value
    |   ok   replay leak_copy:null_number_inside_a_longer_one_sealed
    |   ok   replay leak_copy:dropped_text_inside_timestamps_keeps_them
    |   ok   replay leak_copy:credential_text_inside_timestamps_keeps_them
    |   ok   replay leak_copy:state_words_under_a_credential_key_not_searched
    |   ok   replay cut_day:every_cycle_instant_reads_as_the_whole_export
    |   ok   replay cut_day:price_series_kept_to_the_export_end
    |   ok   replay cut_day:no_published_entity_kept
    |   ok   replay cut_day:away_command_from_the_paired_switch_restart_skipped
    |   ok   replay cut_day:reload_is_every_published_entity_gone_and_no_input
    |   ok   replay cut_day:control_times_on_the_lane_grid
    |   ok   replay cut_day:null_restart_with_inputs_gone_is_no_reload
    |   ok   replay cut_day:null_day_without_a_command_has_none
    |   ok   replay cut_day:two_paired_switches_refused
    |   ok   replay pv_forecast:roundtrip_detailedForecast
    |   ok   replay pv_forecast:roundtrip_detailedHourly
    |   ok   replay pv_forecast:roundtrip_watts
    |   ok   replay pv_forecast:roundtrip_canonical_wh
    |   ok   replay pv_forecast:bypath_replay_doc
    |   ok   replay pv_forecast:r3c_tuple_entities_redacted
    |   ok   replay synthetic_reproduces
    |   ok   the nightly slow job runs the replay lane as its own step
    |   ok   the nightly slow job is the unique scripts, not a second full suite (#1930 (c))
    |   ok   replay reach: the rule reads the lane's own COST_FILES
    |   ok   replay reach: every cost file, the optimizer, the lane and a fixture run the timed lane; nothing beside them does
    |   ok   replay reach: a lane source naming no COST_FILES runs the lane, never skips it
    |   ok   the timed replay runs on a pull request whose diff reaches it, and on nothing else in tests.yml (nightly runs it in full)

FAIL lines for features (with the 3 lines after each):
    | 2619:  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
    | 2620-  ok   recorded_at_sha prefers the upstream merge base and falls back to HEAD (#361)
    | 2621-
    | 2622--- v4.0.3 — stale-plan guards, billed peaks, boundary clamps
    | --
    | 4094:  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
    | 4095-  ok   and the improvement block names all three, so the author knows what to write down
    | 4096-  ok   and prints the exact runnable command, not just the numbers
    | 4097-  ok   and frames it as 'you made this better, write it down', not as a breach
    | --
    | 5055:  ok   a pump command that FAILED is not remembered as done
    | 5056-  ok   the space pump follows a solved plan, indexed from the plan's own clock
    | 5057-  ok   comfort and boost publish an action the optimizer never solved for
    | 5058-  ok   boost commands more power than comfort, which is the whole difference
    | --
    | 6021:  FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
    | 6022-  ok   #1523 class check null control: dropping the experiment's consult re-opens exactly its seam
    | 6023-
    | 6024--- Actuation routing: every accepted domain reaches its consumer (#1526)
    | --
    | 7997:1 of 6488 FEATURE CHECKS FAILED
last 40 lines of features:
    |   ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
    |   ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
    |   ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
    |   ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
    |   ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
    |   ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
    |   ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
    |   ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running floor, so a 0 kW draw under it is not ceiling-frozen (zero-floor null arm); a draw exactly AGREE_TOLERANCE above the learned floor is still at it (the band is closed)
    |   ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
    |   ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
    |   ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
    |   ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
    |   ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
    |   ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan asks hot water (review of fab2d371ed, class E3)
    |   ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
    |   ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
    |   ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
    |   ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)
    | 
    | -- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
    |   ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 comfort_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
    |   ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and today's comfort push
    |   ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
    |   ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
    |   ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
    |   ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band unclipped (22.8 under 23.0); null control, the held floor is the same array with and without room_lifts, and a zero margin clips the 22.8 floor to 22.5
    |   ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
    |   ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both
    | 
    | -- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
    |   ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
    |   ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
    |   ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
    |   ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
    |   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)
    | 
    | 1 of 6488 FEATURE CHECKS FAILED

FAIL lines for features_surface (with the 3 lines after each):
last 40 lines of features_surface:
    | 
    | -- R11-SEAM-cycle-reporting: how a failure is reported (D1-s3-05, D1-s3-06, D1-s3-07, D10-s1-01, D7-s2-03)
    |   ok   D1-s3-05: a save failing on three passes logs one ERROR with its traceback, DEBUG while it holds, Resolved on the save that lands, and ERROR again when it recurs; it never raises; null control, a save that lands logs nothing above DEBUG
    |   ok   D1-s3-05: a payload builder that raises is held as the store's failure (ERROR with its traceback), not raised into the caller, and nothing is saved
    |   ok   D1-s3-05: the coordinator's ledger save failing on three cycles logs one ERROR (it was DEBUG on every cycle), and the save that lands logs Resolved and stores the ledger
    |   ok   D1-s3-05 census: every store save in the package is held through save_held or propagates to its caller, none swallowed under a broad handler; precondition, the census finds the 18 persist handlers persist_seams.py enumerated at the merge base, each now held
    |   ok   D1-s3-06 / #4468: an unexpected failure logs its traceback at DEBUG and emits no WARNING/ERROR before raising translated UpdateFailed (Home Assistant logs the failure once and recovery once)
    |   ok   #4468: an outage the published prices bridge never fails the refresh, so the integration itself logs one WARNING and one recovery INFO, and the repair it raised is gone with the outage
    |   ok   #4468: through DataUpdateCoordinator.async_refresh(), two cycles lost to an unexpected error, or to a price source with nothing published, log one ERROR, and the recovery one INFO
    |   ok   D1-s3-07: the L-BFGS-B restart, a learner summary and a diagnostics view that raise keep their fallbacks (the start's point, 'summary unavailable', 'unavailable') and now each leave a DEBUG record carrying the traceback; nothing above DEBUG
    |   ok   D1-s3-07: diagnosis inputs whose state cannot be copied are None, and a weather read that raises records the plan's wind as 0.0; each leaves a DEBUG record with its traceback
    |   ok   D1-s3-07 seam rule: a diagnosis whose baseline cannot be simulated is no report (None), and leaves a DEBUG record with its traceback
    |   ok   D1-s3-07 census: each named handler's function holds a broad handler (precondition: the seam is where the census reads it) and none of them is silent
    |   ok   D10-s1-01: set_away refuses each of six return times that neither clear nor parse with the translated away_invalid_return_time, before any write; null control, the clearing values and two parseable times reach the coordinator unchanged
    |   ok   set_away's schema refuses a call carrying neither active nor return_time; null control, each field alone passes through unchanged
    |   ok   set_away hands the coordinator exactly the fields the call carried: active alone (False and True), return_time alone, and both
    |   ok   apply_topology writes the default tank volume only when the call enables hot water and no volume is configured in options or data; disabling hot water writes no volume, and a call without a dhw field touches neither key
    |   ok   D7-s2-03: a target change and a comfort-weight change each publish a new context; a holder of the old context keeps the values it was handed (it saw both edits through the shared config)
    |   ok   ADR-003 stale holder: after the cutoff is armed, a published configuration change is what the held cutoff reads at the next reading (its threshold rises by the 3.0 K the comfort target rose); null control, the threshold read before the change is the old target's
    | 
    | -- fabric_learning: the fabric folds as functions of interval values
    |   ok   fabric: the buffer envelope adopts a lower observation fast and a higher one slowly
    |   ok   fabric: each buffer gate refuses past its edge and folds on it
    |   ok   fabric: the gains fold seeds 24 hours at the configured gain and moves the interval's hour
    |   ok   fabric: a zero residual leaves a learned hour where it is, and a non-finite one folds nothing
    |   ok   fabric: the gains fold returns a new list and never writes the one it was handed
    |   ok   fabric: the gains fold clips an hour to [0, three times the configured gain], floored at 0.05 kW
    | Traceback (most recent call last):
    |   File "tests/features_surface.py", line 1341, in <module>
    |     and _fab.fold_internal_gains(None, _FAB_MASSLESS, _FAB_T3, 0.01, 0.25) is None,
    |         ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "custom_components/heatpump_optimizer/fabric_learning.py", line 299, in fold_internal_gains
    |     capacity = zone_capacity(params)
    |   File "custom_components/heatpump_optimizer/fabric_learning.py", line 232, in zone_capacity
    |     return house_loss_terms(params)[1]
    |            ~~~~~~~~~~~~~~~~^^^^^^^^
    |   File "custom_components/heatpump_optimizer/fabric_learning.py", line 167, in house_loss_terms
    |     if params.nzone_active:
    |        ^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'nzone_active'

FAIL lines for harness_headers (with the 3 lines after each):
    | 53:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    | 54:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    | 55-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_stale matches header
    | 56-  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_unverifiable matches header
    | 57-  ok   dev/audit/rounds/round4/D6/claims.py RESULT config_defaults_compared matches header
    | --
    | 59:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT arch_map_missing matches header  [header='0' printed='1']
    | 60-  ok   dev/audit/rounds/round4/D6/claims.py RESULT arch_map_phantom matches header
    | 61-  ok   dev/audit/rounds/round4/D6/claims.py RESULT ha_importers_unnamed matches header
    | 62-  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py exists
    | --
    | 120:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 121-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    | 122-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    | 123-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    | --
    | 132:4 of 119 HARNESS HEADER CHECKS FAILED
last 40 lines of harness_headers:
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=13.5s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 4 of 119 HARNESS HEADER CHECKS FAILED

FAIL lines for class_ratchet (with the 3 lines after each):
    | 383:FAIL P7: seams=33 above its recorded 31 (#3786): a new seam of the class; close it, or name why it is not one
    | 384-CONTROL I2 null --null: seams=0 rc=0 (want 0)
    | 385-CONTROL I2 perturb --perturb: seams=1 rc=0 (want 1)
    | 386-CONTROL N-dropped-refresh null --null: open=0 rc=0 (want 0)
    | --
    | 596:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | 597-CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | 598-CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | 599-CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
last 40 lines of class_ratchet:
    | CONTROL P11 perturb --perturb outside-callee: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-after-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-before-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-elsewhere: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-inverted: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-namesake: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb second-write: flagged=1 rc=0 (want 1)
    | CONTROL P7 null --null: seams=0 rc=0 (want 0)
    | CONTROL P7 perturb --perturb lt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb lte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb helper-return: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript-span: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb attribute: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-elements: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sorted-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb max-args: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb untyped: untyped=1 rc=0 (want 1)
    | CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
    | CONTROL N-step-grid refuse --broken exit --no-card: rc=1 (want non-zero, 'exit status 3')
    | CONTROL N-untracked-task refuse --pkg custom_components/no_such_package: rc=1 (want non-zero, 'missing package directory')
    | CONTROL N-untracked-task refuse --pkg custom_components/heatpump_optimizer/translations: rc=1 (want non-zero, 'empty package directory')
    | CONTROL N-vocabulary-drift refuse --broken STAGE_KIND: rc=1 (want non-zero, 'STAGE_KIND not found')
    | CONTROL N-vocabulary-drift refuse --broken KNOWN_STAGES: rc=1 (want non-zero, 'KNOWN_STAGES not found')
    | CONTROL N-vocabulary-drift refuse --broken MECHANICAL_CLASSES: rc=1 (want non-zero, 'MECHANICAL_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken VERDICT_CLASSES: rc=1 (want non-zero, 'VERDICT_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken checkPrBody: rc=1 (want non-zero, 'checkPrBody not found')
    | CONTROL N-vocabulary-drift refuse --broken empty: rc=1 (want non-zero, 'MECHANICAL_CLASSES holds no word')
    | CONTROL P7 refuse --misread: rc=1 (want non-zero, 'misreads')
    | RESULT classes=27 controls_run=24 void=1 failed=1

DONE
