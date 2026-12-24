head=3db5c27dde338ad4fa7e4c32113418c36024cbb9
target=refs/heads/handoff-wip/r12-batch-d-solver
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=afb9410501eb6bc994485636e3bae8ee9eef78ec
commands:
  git fetch --unshallow (history) rc=0
  git checkout --detach 3db5c27dde338ad4fa7e4c32113418c36024cbb9 rc=0
  PYTHONPATH=tests/hastub python3 tests/entities.py rc=1
VERDICT: FAIL
reason: tests/entities.py rc=1 (expected red: unpinned total over cap; 1405 unpinned sites against max_unpinned_sites=779)

FAIL lines (with 3 following lines):
    | 2186:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    | 2187-  ok   a3:roster fails when the registered ids are not collect()'s set
    | 2188-  ok   a3:orjson serialises through Home Assistant's json_bytes
    | 2189-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2190:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 2191-  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | 2192-  ok   a3:orjson  [0 failed HA json_bytes]
    | 2193-  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    | 2194:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 2195-  ok   a3:finite  [0 non-finite]
    | 2196-  ok   a3:finite fails a non-finite attribute and passes a finite one
    | 2197-  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    | 2198:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 2199-  ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | 2200-  ok   a3:device_class_state_class fails a pair the HA table forbids
    | 2201-  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    | 2202:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 2203:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 2204:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 2205:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 2206-  ok   a3:no_constructor_defaults fails an empty sweep
    | 2207-  ok   a3:no_constructor_defaults passes unavailable records
    | 2208-  ok   a3:no_constructor_defaults fails available indoor at the constructor default
    | --
    | 2219:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 2220:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 2221:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 2222:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 2223-  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | 2224-  ok   a4:failed  [last_update_success=False]
    | 2225:  FAIL a4:failed  [last_update_success=True]
    | 2226-  ok   a4:failed fails when last_update_success stayed True
    | 2227-  ok   a4:unavailable  [2 unavailable]
    | 2228:  FAIL a4:unavailable  [0 still published: []]
    | 2229:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2230-  ok   a4:unavailable fails an empty sweep and a leftover available state
    | 2231-  ok   a4:buttons  [1 button(s) unavailable]
    | 2232:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 2233:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 2234-  ok   a4:buttons fails a clickable button and a roster with no button
    | 2235-  ok   a4:no_stale  [2 pre-break value(s) gone]
    | 2236:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2237:  FAIL a4:no_stale  [no available value before the break]
    | 2238-  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | 2239-  ok   a4:recovered  [recovered 2 after last_update_success=True]
    | 2240:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 2241:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 2242-  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | 2243-  ok   and passing A4 checks still keep their detail
    | 2244-  ok   the nightly demands A10 privacy checks by name
    | --
    | 2249:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 2250-  ok   a10:no_credential fails a payload that still carries the token
    | 2251:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 2252-  ok   a10:no_precise_location fails a coordinate beyond two decimals
    | 2253-  ok   and a passing A10 check still keeps its detail
    | 2254-  ok   A5/A8/A9 named escapes are unique E-identifiers
    | --
    | 2261:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 2262-  ok   a5:pages_ok  [39 step(s) save-or-menu]
    | 2263:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 2264-  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    | 2265-  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    | 2266-  ok   option_resubmit posts the sectioned shape the comfort schema validates
    | --
    | 2271:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 2272-  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    | 2273:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 2274-  ok   a5:byte_unchanged names the keys that moved, in all three directions
    | 2275-  ok   the probe marker is emitted as a log record, not appended to the log file
    | 2276-  ok   a5:service_examples  [10 example(s) accepted]
    | 2277:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 2278-  ok   a5:service_examples fails a rejected example and passes the registered catalog
    | 2279-  ok   a5:service_bounds  [98 bound(s) accepted]
    | 2280:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    | 2281-  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    | 2282-  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    | 2283:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['export_tuning_brief__dup', 'set_boost__dup', 'set_thermal_parameters__dup']; missing=[]]
    | 2284-  ok   a8:register_once fails a doubled catalog and passes the yaml set
    | 2285-  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    | 2286:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 2287:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 2288-  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | 2289-  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    | 2290:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 2291-  ok   a8:already_configured fails a missing abort and passes already_configured
    | 2292-  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    | 2293-  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    | --
    | 2303:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 2304-  ok   a9:reload_loaded fails a short or not-loaded series
    | 2305-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2306:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 2307-  ok   a9:roster_unchanged fails a grown roster
    | 2308-  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    | 2309:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 2310-  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    | 2311-  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    | 2312-  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    | --
    | 2318:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2319-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2320-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2321:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2322-  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | 2323-  ok   a9:roster_unchanged  [1 id(s) unchanged]
    | 2324:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 2325-  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | 2326-  ok   A9's growth ceiling is the first sample, not a hard zero
    | 2327-  ok   and passing A5/A8/A9 checks still keep their detail
    | --
    | 2339:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2340:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | 2341-  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 2342:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | 2343:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2344-  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 2345:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | 2346-  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | 2347-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2348:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | 2349:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2350:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2351:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | 2352-  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | 2353-  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2354:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | 2355:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | 2356-  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | 2357-  ..   hb:positive_control| stall >= 203 ms; loop thread:
    | 2358-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23272, in <module>
    | --
    | 2503:  FAIL hb:positive_control  [a 600 ms spin read as 738.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2504-  ..   hb:positive_control| stall >= 203 ms; loop thread:
    | 2505-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23278, in <module>
    | 2506-  ..   hb:positive_control|   File "/home/user/heatpump_optimizer/tests/entities.py", line 23263, in _hb_spy_run
    | --
    | 2540:  FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 2541-  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | 2542-  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | 2543-  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    | --
    | 2562:  FAIL a6:list  [raised=True applied=False]
    | 2563:  FAIL a6:list  [raised=False applied=True]
    | 2564-  ok   a6:loaded  [entry loaded after corrupt stores]
    | 2565:  FAIL a6:loaded  [entry down after corrupt stores]
    | 2566-  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | 2567-  ok   A6 stages four corrupt stores, not a carried anecdote
    | 2568-  ok   a11:invalid  [service raised]
    | 2569:  FAIL a11:invalid  [service no-op]
    | 2570-  ok   a11:invalid fails a silent no-op and passes a raise
    | 2571-  ok   a12:migrates  [after=7 expected=7]
    | 2572:  FAIL a12:migrates  [after=1 expected=7]
    | 2573-  ok   a12:migrates fails an unstamped older version and passes the current stamp
    | 2574-  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | 2575-  ok   a13:currency  [coordinator='EUR' instance='EUR']
    | 2576:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | 2577-  ok   a13:currency fails a hardcoded SEK on an EUR instance
    | 2578-  ok   A13's instance currency is not the SEK fallback
    | 2579-  ok   write_corrupt_stores emits one HA store file per A6 case
    | --
    | 3492:  FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1405 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    | 3493-  ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    | 3494-  ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    | 3495-  ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost

last 40 lines of entities.log:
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
    | 1 of 3338 ENTITY CHECKS FAILED
