VERDICT: INCOMPLETE (stopped)

head=f2af59f1f91d7da1d55335eae35f699adf68cf78
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=f011a9de240ad6601bf2ca7e86de59c5adc91233

Planned commands:
entities.py rc=NOT-FINISHED (stopped by STOP: 'Replaced by a newer head'; process ended before its last line)

Stop note: the run was ended by the orchestrator STOP; the entities.py exit code was never written. The log was cut at line 4079.
Of the checks in the log, 3365 passed and 63 FAIL lines were recorded. Several FAIL groups (hb:positive_control, a9:no_growth, a4:*) were NOT re-run and are not classified here.

FAIL lines (each with the 3 lines after it):
  FAIL R11-HOTFIX-10416 class barrier: every on_unload registration returns None (or is an unsubscribe factory's result)  [coordinator.py:5590 unknown unsubscribe factory async_call_later]
  ok   R11-HOTFIX-10416 census positive control: the classifier flags a tuple-returning lambda
  ok   R11-HOTFIX-10416 census negative control: the classifier passes a None-returning callback

--
  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
  ok   a3:roster fails when the registered ids are not collect()'s set
  ok   a3:orjson serialises through Home Assistant's json_bytes
  ok   a3:orjson  [0 failed HA json_bytes]
--
  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
  ok   a3:orjson fails a payload orjson rejects, and passes a finite one
  ok   a3:orjson  [0 failed HA json_bytes]
  ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
--
  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
  ok   a3:finite  [0 non-finite]
  ok   a3:finite fails a non-finite attribute and passes a finite one
  ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
--
  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
  ok   a3:device_class_state_class  [0 forbidden pair(s)]
  ok   a3:device_class_state_class fails a pair the HA table forbids
  ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
--
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
  ok   a3:no_constructor_defaults fails an empty sweep
  ok   a3:no_constructor_defaults passes unavailable records
  ok   a3:no_constructor_defaults fails available indoor at the constructor default
--
  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
  ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
  ok   a4:failed  [last_update_success=False]
  FAIL a4:failed  [last_update_success=True]
  ok   a4:failed fails when last_update_success stayed True
  ok   a4:unavailable  [2 unavailable]
  FAIL a4:unavailable  [0 still published: []]
  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
  ok   a4:unavailable fails an empty sweep and a leftover available state
  ok   a4:buttons  [1 button(s) unavailable]
  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
  FAIL a4:buttons  [no button entity in the enabled roster]
  ok   a4:buttons fails a clickable button and a roster with no button
  ok   a4:no_stale  [2 pre-break value(s) gone]
  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
  FAIL a4:no_stale  [no available value before the break]
  ok   a4:no_stale fails a leftover pre-break value and an empty before-set
  ok   a4:recovered  [recovered 2 after last_update_success=True]
  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
  ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
  ok   and passing A4 checks still keep their detail
  ok   the nightly demands A10 privacy checks by name
--
  FAIL a10:no_credential  [token(s) in payload: secret-token]
  ok   a10:no_credential fails a payload that still carries the token
  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
  ok   a10:no_precise_location fails a coordinate beyond two decimals
  ok   and a passing A10 check still keeps its detail
  ok   A5/A8/A9 named escapes are unique E-identifiers
--
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
  ok   a5:pages_ok  [39 step(s) save-or-menu]
  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
  ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
  ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
  ok   option_resubmit posts the sectioned shape the comfort schema validates
--
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  ok   a5:byte_unchanged names the keys that moved, in all three directions
  ok   the probe marker is emitted as a log record, not appended to the log file
  ok   a5:service_examples  [10 example(s) accepted]
--
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  ok   a5:service_examples fails a rejected example and passes the registered catalog
  ok   a5:service_bounds  [98 bound(s) accepted]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
  ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
  ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'assign_entity__dup', 'simulate_plan__dup']; missing=[]]
  ok   a8:register_once fails a doubled catalog and passes the yaml set
  ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
  ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
  ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
  FAIL a8:already_configured  [duplicate setup aborted as None]
  ok   a8:already_configured fails a missing abort and passes already_configured
  ok   A8's ConfigEntry construction names discovery_keys and subentries_data
  ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
--
  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
  ok   a9:reload_loaded fails a short or not-loaded series
  ok   a9:roster_unchanged  [1 id(s) unchanged]
  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
  ok   a9:roster_unchanged fails a grown roster
  ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
  ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
  ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
  ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
--
  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
  ok   a9:roster_unchanged  [1 id(s) unchanged]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
  ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
  ok   a9:roster_unchanged  [1 id(s) unchanged]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
  ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
  ok   A9's growth ceiling is the first sample, not a hard zero
  ok   and passing A5/A8/A9 checks still keep their detail
--
  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
  ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
  ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
  ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
  ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
  ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
  ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
  ..   hb:positive_control| stall >= 203 ms; loop thread:
  ..   hb:positive_control|   File "<host-path> line 23342, in <module>
--
  FAIL hb:positive_control  [a 600 ms spin read as 742.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  ..   hb:positive_control| stall >= 203 ms; loop thread:
  ..   hb:positive_control|   File "<host-path> line 23348, in <module>
  ..   hb:positive_control|   File "<host-path> line 23333, in _hb_spy_run
--
  FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
  ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
  ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
--
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  ok   a6:loaded  [entry loaded after corrupt stores]
  FAIL a6:loaded  [entry down after corrupt stores]
  ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
  ok   A6 stages four corrupt stores, not a carried anecdote
  ok   a11:invalid  [service raised]
--
  FAIL a11:invalid  [service no-op]
  ok   a11:invalid fails a silent no-op and passes a raise
  ok   a12:migrates  [after=7 expected=7]
  FAIL a12:migrates  [after=1 expected=7]
  ok   a12:migrates fails an unstamped older version and passes the current stamp
  ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
  ok   a13:currency  [coordinator='EUR' instance='EUR']
--
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  ok   a13:currency fails a hardcoded SEK on an EUR instance
  ok   A13's instance currency is not the SEK fallback
  ok   write_corrupt_stores emits one HA store file per A6 case
--
  FAIL and main() passes the committed table at its own recorded count (the null control)  [the recorded value must grade green at the tree it was recorded on]
  ok   a derived metric with no budget row is a growth, not a pass
ci-ratchet: not counted: 3 row(s) carried by another lane's artifact (a child that inherited HPO_CI_METRICS)
  ok   the CI ratchet counts a lane's rows only from that lane's own artifact
--
  FAIL P10: the fuse advisor's what-if prices its reference days in the process worker, never on the loop (D14-s3-03)  [{'worker': 3166, 'worker:simulate_trajectory_with_dhw': 9, 'worker:simulate_dhw_only': 50, 'worker:simulate_dhw_step': 1645, 'worker:simulate_step': 96, 'worker:simulate_trajectory': 50, 'worker:simulate_trajectory_batch': 1316} {}]

-- The debugger harness: ingest, store seed, week generator
Accuracy store: ignoring non-list 'samples' field (str); the other learned fields are unaffected
--
  FAIL R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held  [mismatch {('solve_gate.py', 'async_warn_unplanned'): (1, 0)}; read 81 sites]
  ok   R12 N-log-flood barrier owners: every latched log call in the package, through any function relaying its owner, names an owner that outlives the cycle
  ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
  ok   the record job's three modes are all found, so the wiring check below reads something
--
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [["seam: tests/features_plan.py holds span 'R12 hotfix: a finished plan is published before anything else solves', whose home is tests/features_inputs.py", 'copy: tests/features_plan.py:10553 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['copy: tests/features_plan.py:233 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:273 binds _ds_split, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] []]
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
