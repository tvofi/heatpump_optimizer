# ciproxy-4782-da0af879 result

head=da0af879aff715bdaaa1bde8ac81a7a55f14ddb0
target=da0af879aff715bdaaa1bde8ac81a7a55f14ddb0
main=a25b8599e5b369f8d153ed2f0b2366cc19d80680
merged-tree=555ad78539d1e3dfdf5d85155737c48876f55b01
merge-commit=832d33e6db19e1b76d4eb04c8be30ee1c7e0738b
merge: git merge --no-edit origin/main, clean (no conflict)

## Commands and rc
- GATE_SCOPE=full GOLDEN_MODE=drift ./tests/run.sh -> rc=0 (log ends "ALL TEST SCRIPTS PASSED")
- python3 tests/structure.py -> rc=0 ("STRUCTURE RATCHET PASSED")
- node tools/policy/policy_lint.mjs -> rc=0
- node tools/policy/brief_lint.mjs -> rc=0
- python3 tests/closure.py no-copies -> rc=0

## FAIL lines in tests/run.sh output (65; all inside scripts whose aggregate returned rc=0)
Not verified individually as expected negative-control output; the run.sh aggregate passed. Not checked against origin/main alone, since no check returned nonzero.
      FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_
      FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
      FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
      FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
      FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
      FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
      FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='2
      FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
      FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
      FAIL a4:failed  [last_update_success=True]
      FAIL a4:unavailable  [0 still published: []]
      FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
      FAIL a4:buttons  [no button entity in the enabled roster]
      FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:no_stale  [no available value before the break]
      FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
      FAIL a10:no_credential  [token(s) in payload: secret-token]
      FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
      FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:rai
      FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
      FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
      FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
      FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
      FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
      FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'debug_collect__dup', 'factory_reset__dup']; missing=[]]
      FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'expor
      FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
      FAIL a8:already_configured  [duplicate setup aborted as None]
      FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
      FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
      FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
      FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
      FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
      FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
      FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
      FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
      FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 743.7 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
      FAIL a6:list  [raised=True applied=False]
      FAIL a6:list  [raised=False applied=True]
      FAIL a6:loaded  [entry down after corrupt stores]
      FAIL a11:invalid  [service no-op]
      FAIL a12:migrates  [after=1 expected=7]
      FAIL a13:currency  [coordinator='SEK' instance='EUR']
      FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
      FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
      FAIL a16:debug_inline  [TypeError('not serializable')]
      FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
      FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
      FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
      FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]

VERDICT: PASS
