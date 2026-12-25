# RESULT: batchf-0bb87ad2-gate-3of4

head=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
target=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
main=659aa761a9d82437857193287e2270798c9fe431
tree=e1f1190ec4e6c3d5f3765ee6df28afd206274698

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=0 (1633 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=0 (193 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py rc=-9 (2206 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (250 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (20 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (2 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (3 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (49 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=0 (368 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (1246 s, logs/010.log)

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
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'clear_manual_plan__dup', 'export_tuning_brief__dup']; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'clear_manual_plan__dup', 'export_tuning_brief__dup']; missing=[]]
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
    ..   hb:positive_control| stall >= 203 ms; loop thread:
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 203 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23382, in <module>
    FAIL hb:positive_control  [a 600 ms spin read as 742.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ..   hb:positive_control| stall >= 202 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23388, in <module>
    ..   hb:positive_control|   File "./tests/entities.py", line 23373, in _hb_spy_run
    FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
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
    the last lines:
    |   ok   the ledger writer may only add killed_by rows, and its job reddens a slice that did not land
    |   ok   --drain is wired: its slice from drain_pool, its pins written out, the ledger here untouched
    |   ok   mutation-ledger measures without a write grant and mutation-ledger-push writes only rows
    |   ok   a branch-ref dispatch reaches neither mutation-ledger nor mutation-ledger-push; main's schedule and dispatch reach both
    |   ok   one schedule cron, nightly.yml's; required lanes share that run (#1930 (d))
    |   ok   nightly-ha runs on schedule, on dispatch, and on a pull request whose diff touches its driver's reads, and on nothing else
    |   ok   every file nightly-ha's driver stages from outside the package is a path whose change runs nightly-ha on the pull request
    |   ok   the ledger writer's secrets are read by mutation-ledger-push alone, in the ledger environment
    |   ok   mutation-ledger-push sends one row commit on main's tip, and its diff of the measured head fails closed
    |   ok   --drain draws every unmeasured anchor before a recorded survivor on unchanged line text
    |   ok   a night's survivors are recorded by anchor and line text, and leave once pinned or edited
    |   ok   the ledger writer may also rewrite the survivor record in place, and nothing beside it
    |   ok   the nightly drain reads the survivor record and the ledger push writes it
    |   ok   every accepted gap and survivor row is owned and dated, graded offline on every lane and by date nightly
    |   ok   the nightly writer keeps a routed row's owner and since, and dates a new row unowned
    |   ok   the nightly routing step's live roster list is the newest round's live groups, red when unreadable or empty
    |   ok   the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date
    |   ok   the nightly ledger push grades survivor routing on main after its report
    |   ok   the ledger writer's token and auth header are masked before their first use
    |   ok   a mutant is driven only by the scripts whose closure reaches its file
    |   ok   the default driver list can reach tests/manual_plan.py's module (#1225)
    |   ok   and the default list still drives nothing into a file no closure reaches
    |   ok   the driver net is the recorded gate set minus named exclusions (#1211)
    |   ok   the differential golden step is drivable as the gate drives it (#1211)
    |   ok   the ref-driven pair skips by the gate's own rule, not a vacuous run (#1211)
    |   ok   and ref-driven drivers get run.sh's own resolution (#1211)
    |   ok   a survivor triaged equivalent is off the fraction; an unmarked one stays (#1217)
    |   ok   survivor_gaps unpacks equivalent beside gaps (#1885)
    |   ok   and only an `equivalent` verdict applies, pinned line text and all (#1217)
    |   ok   a triage entry without a verdict, reason or line pin is refused (#1217)
    |   ok   the recorded triage marks the D3-07 equivalent, verdict and reason (#1217)
    |   ok   and every mark still names a mutant this tree generates, pin and all (#1217)
    |   ok   both instruments are classified: NOT_A_TEST, and not on INERT
    |   ok   the CI ratchet is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe's work is the recorded work (one round's checksum)
    |   ok   every heavy tests job runs the host probe once, named for the python it installs, with a reference the ratchet prices it by
    |   ok   and the probe rule finds no step where none runs (ci-ratchet, its null control)
    |   ok   the CI ratchet is wired into a push-to-main job that never --records
    |   ok   the CI ratchet refuses a non-finite, mistyped or unknown budget row
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 331.0x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 285.4x over 3 re-solves (min 277.8x, max 307.8x); winter/tariff+pv+cycle at 360.5x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 192.9 s of solver CPU against 2.2 s of reference CPU = 86.32x; same-host sweep CPU: 192.9 s vs baseline 180.5 s = 1.0686x over 54 scenario(s); factor is 1.414x (reference ratio 86.32x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.03x (352x x 1.1 wobble), sweep budget 0.79x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 1 of 136 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py rc=-9: FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_prob
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 331.0x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 285.4x over 3 re-solves (min 277.8x, max 307.8x); 
VERDICT: INCOMPLETE
