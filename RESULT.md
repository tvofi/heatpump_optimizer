# RESULT: batchg-03d37f3a-behaviour

head=03d37f3ab22a3f7335032cec130ba3bd633485ab
target=03d37f3ab22a3f7335032cec130ba3bd633485ab
main=5b44b10d9568a950a21596fb828b72a1576135c3
tree=19d29c373cf002c72ab5a6ea465e54eb511ed947

class_ratchet rc=0 (79 s, logs/000.log)
structure rc=0 (99 s, logs/001.log)
arch_score_head rc=0 (110 s, logs/002.log)
assistant rc=0 (3 s, logs/003.log)
backtest rc=0 (81 s, logs/004.log)
block_duty rc=0 (14 s, logs/005.log)
boost_drift_replay rc=0 (250 s, logs/006.log)
boost_duration rc=0 (0 s, logs/007.log)
config_flow_steps rc=0 (41 s, logs/008.log)
cycle_lane rc=0 (190 s, logs/009.log)
debug_collect rc=0 (2 s, logs/010.log)
deployment_shape rc=0 (3 s, logs/011.log)
doc_claims rc=0 (358 s, logs/012.log)
edge rc=0 (49 s, logs/013.log)
entities rc=1 (1595 s, logs/014.log)
env_drift rc=0 (117 s, logs/015.log)
features rc=0 (1142 s, logs/016.log)
features_actuation rc=0 (129 s, logs/017.log)
features_cycle rc=0 (6 s, logs/018.log)
features_dhw rc=0 (7 s, logs/019.log)
features_inputs rc=0 (68 s, logs/020.log)
features_model rc=0 (146 s, logs/021.log)
features_plan rc=0 (835 s, logs/022.log)
features_surface rc=0 (87 s, logs/023.log)
golden rc=0 (321 s, logs/024.log)
guard_pins rc=0 (11 s, logs/025.log)
harness_headers rc=0 (174 s, logs/026.log)
manual_plan rc=0 (16 s, logs/027.log)
md_tables rc=0 (0 s, logs/028.log)
optimality rc=0 (240 s, logs/029.log)
plan_view rc=0 (2 s, logs/030.log)
card: NOT RUN to its end yet: running for 3 min, last line: ok    process view valves: a diverter on hot water fills its B way and one on heating its A way, each with the common AB
card_drift: NOT RUN
solar_alignment: NOT RUN
typing_ruler: NOT RUN
validate: NOT RUN
wood_advisor: NOT RUN
finite_boundary: NOT RUN

    FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sen
    ok   a3:roster fails when the registered ids are not collect()'s set
    ok   a3:orjson serialises through Home Assistant's json_bytes
    ok   a3:orjson  [0 failed HA json_bytes]
    FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    ok   a3:orjson  [0 failed HA json_bytes]
    ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    ok   a3:finite  [0 non-finite]
    ok   a3:finite fails a non-finite attribute and passes a finite one
    ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    ok   a3:device_class_state_class  [0 forbidden pair(s)]
    ok   a3:device_class_state_class fails a pair the HA table forbids
    ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    ok   a3:no_constructor_defaults fails available indoor at the constructor default
    FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:failed  [last_update_success=True]
    FAIL a4:failed  [last_update_success=True]
    ok   a4:failed fails when last_update_success stayed True
    ok   a4:unavailable  [2 unavailable]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    ok   the nightly demands A10 privacy checks by name
    FAIL a10:no_credential  [token(s) in payload: secret-token]
    ok   a10:no_credential fails a payload that still carries the token
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    ok   and a passing A10 check still keeps its detail
    ok   A5/A8/A9 named escapes are unique E-identifiers
    FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    ok   a5:pages_ok  [39 step(s) save-or-menu]
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    ok   option_resubmit posts the sectioned shape the comfort schema validates
    FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    ok   the probe marker is emitted as a log record, not appended to the log file
    ok   a5:service_examples  [10 example(s) accepted]
    FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    ok   a5:service_examples fails a rejected example and passes the registered catalog
    ok   a5:service_bounds  [98 bound(s) accepted]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'set_mode__dup', 'set_thermal_parameters__dup']; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'set_mode__dup', 'set_thermal_parameters__dup']; missing=[]]
    ok   a8:register_once fails a doubled catalog and passes the yaml set
    ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:already_configured  [duplicate setup aborted as None]
    FAIL a8:already_configured  [duplicate setup aborted as None]
    ok   a8:already_configured fails a missing abort and passes already_configured
    ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    ok   a9:reload_loaded fails a short or not-loaded series
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    ok   a9:roster_unchanged fails a grown roster
    ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    ok   A9's growth ceiling is the first sample, not a hard zero
    ok   and passing A5/A8/A9 checks still keep their detail
    FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23664, in <module>
    FAIL hb:positive_control  [a 600 ms spin read as 759.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23670, in <module>
    ..   hb:positive_control|   File "./tests/entities.py", line 23655, in _hb_spy_run
    FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 31 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:quiet  [no request, no extra solve: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    -- Nightly leftover A6/A11/A12/A13
    FAIL a6:list  [raised=True applied=False]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    ok   A6 stages four corrupt stores, not a carried anecdote
    ok   a11:invalid  [service raised]
    FAIL a11:invalid  [service no-op]
    ok   a11:invalid fails a silent no-op and passes a raise
    ok   a12:migrates  [after=7 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    ok   a12:migrates fails an unstamped older version and passes the current stamp
    ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    ok   a13:currency  [coordinator='EUR' instance='EUR']
    FAIL a13:currency  [coordinator='SEK' instance='EUR']
    ok   a13:currency fails a hardcoded SEK on an EUR instance
    ok   A13's instance currency is not the SEK fallback
    ok   write_corrupt_stores emits one HA store file per A6 case
    FAIL R10 N-no-expiry barrier: every 'entry covering now' lookup goes through plan_step.covering_index or is on the reasoned list with its exact count  [mismatch {('sysid.py', '_probe_waits'): (0, 1)}; read 4 lookups in 144 modules; planted=[('coordinator.py', '_weather_series'), ('plan_step.py', 'co
    ok   R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held
    ok   R12 N-log-flood barrier owners: every latched log call in the package, through any function relaying its owner, names an owner that outlives the cycle
    ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
    FAIL R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 143, mutator arm 119, tripwire 141), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=332 live=['guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accur
    FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_sla
    FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=["guard-missing: accur
    ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
    FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_sla
    FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=["guard-missing: accur
    ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
    
    FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=["guard-missing: accur
    ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
    
    -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    the last lines:
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   FAIL R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 143, mutator arm 119, tripwire 141), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=332 live=['guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_a
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=["guard-missing: a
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
    | 4 of 3401 ENTITY CHECKS FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: entities rc=1: FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breac
VERDICT: INCOMPLETE
