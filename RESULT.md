VERDICT: FAIL

head=f2a265ff0c12462354be5b684badbaf74974f538
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
branch-note=handoff-wip/r12-batch-c-work checked at cf85256edc632080ae96b29654ec8a44efe9bd5b (f2a265ff plus dev/audit/config/scopes.json only), per comms NOTE 1

Planned commands:
- first step: PYTHONPATH=tests/hastub python3 -c 'import sys; sys.path.insert(0, "tests"); import layout, homeassistant' -> rc=0
- pinned deps: python3 -m pip install --require-hashes -r tests/requirements-ci.txt -> rc=0
- merge driver: python3 tests/env_drift.py --install-merge-driver -> rc=0 (already-installed)
- tests/entities.py -> rc=1
- tests/harness_headers.py -> rc=0
- tools/audit/check_scopes.py --repo . --self-test (on cf85256) -> rc=0

entities.py rc=1
harness_headers.py rc=0
check_scopes.py --self-test rc=0

Summary of the failing run:
- entities.py end count: "1 of 3336 ENTITY CHECKS FAILED". The one real failure is the unpinned-total ratchet: "1076 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess" (line 3490 of the log).
- The other FAIL lines in the log are the script's own self-test lines (negative controls, "hb:positive_control", "a4:*", "a8:*" and similar). The script's count decides, not those lines.
- ModuleNotFoundError: none in any of the three logs.
- Note: harness_headers.log contains no FAIL line.
- check_scopes.log contains FAIL lines for D1 and D2 (mode=cells); its rc is 0, so they are read as its own self-test output.

FAIL blocks, entities.log (each FAIL line with the 3 lines after it):

[entities.log] line 2185
    | FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=[...the 83 entity ids listed in the log...]; extra=['sensor.not_ours']]
    | ok   a3:roster fails when the registered ids are not collect()'s set
    | ok   a3:orjson serialises through Home Assistant's json_bytes
    | ok   a3:orjson  [0 failed HA json_bytes]

[entities.log] line 2189
    | FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    | ok   a3:orjson  [0 failed HA json_bytes]
    | ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload

[entities.log] line 2193
    | FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | ok   a3:finite  [0 non-finite]
    | ok   a3:finite fails a non-finite attribute and passes a finite one
    | ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES

[entities.log] line 2197
    | FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | ok   a3:device_class_state_class  [0 forbidden pair(s)]
    | ok   a3:device_class_state_class fails a pair the HA table forbids
    | ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]

[entities.log] line 2201
    | FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]

[entities.log] line 2202
    | FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: [...]]
    | FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | ok   a3:no_constructor_defaults fails an empty sweep

[entities.log] line 2203
    | FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: [...]]
    | FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | ok   a3:no_constructor_defaults fails an empty sweep
    | ok   a3:no_constructor_defaults passes unavailable records

[entities.log] line 2204
    | FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | ok   a3:no_constructor_defaults fails an empty sweep
    | ok   a3:no_constructor_defaults passes unavailable records
    | ok   a3:no_constructor_defaults fails available indoor at the constructor default

[entities.log] line 2218
    | FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]

[entities.log] line 2219
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set

[entities.log] line 2220
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | ok   a4:failed  [last_update_success=False]

[entities.log] line 2221
    | FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    | ok   a4:failed  [last_update_success=False]
    | FAIL a4:failed  [last_update_success=True]

[entities.log] line 2224
    | FAIL a4:failed  [last_update_success=True]
    | ok   a4:failed fails when last_update_success stayed True
    | ok   a4:unavailable  [2 unavailable]
    | FAIL a4:unavailable  [0 still published: []]

[entities.log] line 2227
    | FAIL a4:unavailable  [0 still published: []]
    | FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | ok   a4:unavailable fails an empty sweep and a leftover available state
    | ok   a4:buttons  [1 button(s) unavailable]

[entities.log] line 2228
    | FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | ok   a4:unavailable fails an empty sweep and a leftover available state
    | ok   a4:buttons  [1 button(s) unavailable]
    | FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]

[entities.log] line 2231
    | FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | FAIL a4:buttons  [no button entity in the enabled roster]
    | ok   a4:buttons fails a clickable button and a roster with no button
    | ok   a4:no_stale  [2 pre-break value(s) gone]

[entities.log] line 2232
    | FAIL a4:buttons  [no button entity in the enabled roster]
    | ok   a4:buttons fails a clickable button and a roster with no button
    | ok   a4:no_stale  [2 pre-break value(s) gone]
    | FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]

[entities.log] line 2235
    | FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | FAIL a4:no_stale  [no available value before the break]
    | ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | ok   a4:recovered  [recovered 2 after last_update_success=True]

[entities.log] line 2236
    | FAIL a4:no_stale  [no available value before the break]
    | ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    | ok   a4:recovered  [recovered 2 after last_update_success=True]
    | FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]

[entities.log] line 2239
    | FAIL a4:recovered  [last_update_success=True stuck=[...]]
    | FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | ok   and passing A4 checks still keep their detail

[entities.log] line 2240
    | FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    | ok   and passing A4 checks still keep their detail
    | ok   the nightly demands A10 privacy checks by name

[entities.log] line 2248
    | FAIL a10:no_credential  [token(s) in payload: secret-token]
    | ok   a10:no_credential fails a payload that still carries the token
    | FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | ok   a10:no_precise_location fails a coordinate beyond two decimals

[entities.log] line 2250
    | FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | ok   a10:no_precise_location fails a coordinate beyond two decimals
    | ok   and a passing A10 check still keeps its detail
    | ok   A5/A8/A9 named escapes are unique E-identifiers

[entities.log] line 2260
    | FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | ok   a5:pages_ok  [39 step(s) save-or-menu]
    | FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error

[entities.log] line 2262
    | FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    | ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    | ok   option_resubmit posts the sectioned shape the comfort schema validates

[entities.log] line 2270
    | FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    | FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | ok   a5:byte_unchanged names the keys that moved, in all three directions

[entities.log] line 2272
    | FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | ok   a5:byte_unchanged names the keys that moved, in all three directions
    | ok   the probe marker is emitted as a log record, not appended to the log file
    | ok   a5:service_examples  [10 example(s) accepted]

[entities.log] line 2276
    | FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | ok   a5:service_examples fails a rejected example and passes the registered catalog
    | ok   a5:service_bounds  [98 bound(s) accepted]
    | FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]

[entities.log] line 2279
    | FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    | ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    | FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'set_thermal_parameters__dup', 'simulate_plan__dup']; missing=[]]

[entities.log] line 2282
    | FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'set_thermal_parameters__dup', 'simulate_plan__dup']; missing=[]]
    | ok   a8:register_once fails a doubled catalog and passes the yaml set
    | ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    | FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=[18 names]]

[entities.log] line 2285
    | FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=[18 names]]
    | FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | ok   a8:already_configured  [duplicate setup aborted as 'already_configured']

[entities.log] line 2286
    | FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    | ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    | FAIL a8:already_configured  [duplicate setup aborted as None]

[entities.log] line 2289
    | FAIL a8:already_configured  [duplicate setup aborted as None]
    | ok   a8:already_configured fails a missing abort and passes already_configured
    | ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    | ok   A8 surfaces InvalidData.schema_errors instead of the path-only message

[entities.log] line 2302
    | FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | ok   a9:reload_loaded fails a short or not-loaded series
    | ok   a9:roster_unchanged  [1 id(s) unchanged]
    | FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]

[entities.log] line 2305
    | FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | ok   a9:roster_unchanged fails a grown roster
    | ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]

[entities.log] line 2308
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    | ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    | ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds

[entities.log] line 2317
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | ok   a9:roster_unchanged  [1 id(s) unchanged]
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]

[entities.log] line 2320
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    | ok   a9:roster_unchanged  [1 id(s) unchanged]
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]

[entities.log] line 2323
    | FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    | ok   A9's growth ceiling is the first sample, not a hard zero
    | ok   and passing A5/A8/A9 checks still keep their detail

[entities.log] line 2338
    | FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]

[entities.log] line 2339
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    | ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]

[entities.log] line 2341
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]

[entities.log] line 2342
    | FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise

[entities.log] line 2344
    | FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    | ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    | ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]

[entities.log] line 2347
    | FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]

[entities.log] line 2348
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it

[entities.log] line 2349
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]

[entities.log] line 2350
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    | ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    | ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]

[entities.log] line 2353
    | FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | ..   hb:positive_control| stall >= 204 ms; loop thread: [frames omitted]

[entities.log] line 2354
    | FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    | ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    | ..   hb:positive_control| stall >= 204 ms; loop thread: [frames omitted]
    | ..   hb:positive_control|   File "tests/entities.py", line 23239, in <module>

[entities.log] line 2502
    | FAIL hb:positive_control  [a 600 ms spin read as 753.7 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | ..   hb:positive_control| stall >= 203 ms; loop thread: [frames omitted]
    | ..   hb:positive_control|   File "tests/entities.py", line 23245, in <module>
    | ..   hb:positive_control|   File "tests/entities.py", line 23230, in _hb_spy_run

[entities.log] line 2539
    | FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    | ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    | ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins

[entities.log] line 2561
    | FAIL a6:list  [raised=True applied=False]
    | FAIL a6:list  [raised=False applied=True]
    | ok   a6:loaded  [entry loaded after corrupt stores]
    | FAIL a6:loaded  [entry down after corrupt stores]

[entities.log] line 2562
    | FAIL a6:list  [raised=False applied=True]
    | ok   a6:loaded  [entry loaded after corrupt stores]
    | FAIL a6:loaded  [entry down after corrupt stores]
    | ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry

[entities.log] line 2564
    | FAIL a6:loaded  [entry down after corrupt stores]
    | ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    | ok   A6 stages four corrupt stores, not a carried anecdote
    | ok   a11:invalid  [service raised]

[entities.log] line 2568
    | FAIL a11:invalid  [service no-op]
    | ok   a11:invalid fails a silent no-op and passes a raise
    | ok   a12:migrates  [after=7 expected=7]
    | FAIL a12:migrates  [after=1 expected=7]

[entities.log] line 2571
    | FAIL a12:migrates  [after=1 expected=7]
    | ok   a12:migrates fails an unstamped older version and passes the current stamp
    | ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    | ok   a13:currency  [coordinator='EUR' instance='EUR']

[entities.log] line 2575
    | FAIL a13:currency  [coordinator='SEK' instance='EUR']
    | ok   a13:currency fails a hardcoded SEK on an EUR instance
    | ok   A13's instance currency is not the SEK fallback
    | ok   write_corrupt_stores emits one HA store file per A6 case

[entities.log] line 3490  (the real failure: counts the ratchet)
    | FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1076 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    | ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    | ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    | ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost

[entities.log] line 4105
    | 1 of 3336 ENTITY CHECKS FAILED

FAIL blocks, check_scopes.log (rc=0, self-test output):

[check_scopes.log] line 3
    | FAIL D1 mode=cells seats=3 universe=138 [s1:138f/98923loc, s2:138f/98923loc, s3:138f/98923loc]
    |  owned twice ('custom_components/heatpump_optimizer/__init__.py', 'M1', None) by ['s1', 's2']
    |  owned twice ('custom_components/heatpump_optimizer/__init__.py', 'M4', None) by ['s1', 's2']
    |  owned twice ('custom_components/heatpump_optimizer/accuracy.py', 'M1', None) by ['s1', 's2']

[check_scopes.log] line 33
    | FAIL D2 mode=cells seats=3 universe=138 [s1:138f/98923loc, s2:138f/98923loc, s3:138f/98923loc]
    |  unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
    |  unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
    |  unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)

harness_headers.log: 133 lines, no FAIL line.

Last 40 lines of entities.log (rc=1):

    | 4066:   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    | 4067:   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    | 4068:   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    | 4069:   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    | 4070:   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    | 4071:   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 4072:
    | 4073: -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    | 4074:   ok   R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    | 4075:   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    | 4076:   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 4077:
    | 4078: -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    | 4079:   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    | 4080:   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 4081:
    | 4082: -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    | 4083:   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    | 4084:   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    | 4085:   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    | 4086:   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    | 4087:   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    | 4088:   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    | 4089:   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    | 4090:   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 4091:
    | 4092: -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    | 4093:   ok   const.PLATFORMS is absent from production
    | 4094:   ok   __init__._LAZY_ATTRS is absent from production
    | 4095:   ok   __init__._lazy is absent from production
    | 4096:   ok   __init__.__getattr__ is absent from production
    | 4097:   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    | 4098:   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    | 4099:   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    | 4100:   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    | 4101:   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    | 4102:   ok   pump_signals.PumpSignals.dhw is absent from production
    | 4103:   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 4104:
    | 4105: 1 of 3336 ENTITY CHECKS FAILED

ModuleNotFoundError: none in any of the three logs.

CHECKS-RUN note: the three logs were read by a read-only extraction pass, not by grep or wc; line numbers come from the viewer and may be off by one. The FAIL blocks above are the extraction's copy, with some lists shortened to [...] where marked. The authoritative logs are on the box, not in this record.
