# RESULT: ciproxy-4892-5aa7dd1b

head=5aa7dd1b23f32eafc4ce96364d096e94687d94e0
main=d92805c868dc0cd558f0b95c643a9781fc9f41a7
tree=9b273cfd437db047ef5b47d6f4cf930b46b350bb

## Commands and return codes
- git merge --no-edit origin/main: rc=0 (clean, no conflict; merge-driver MERGE-CLAIM already-installed rc=0)
- GATE_SCOPE=auto ./tests/run.sh (GATE_SCOPE_BASE=origin/main): rc=0
- python3 tests/structure.py: rc=0
- node tools/policy/policy_lint.mjs: rc=0
- node tools/policy/brief_lint.mjs: rc=0
- python3 tests/closure.py no-copies: rc=0

Gate scope: 7 test script(s) ran and passed; 39 scoped out (closure, no changed file in measured closure).

## FAIL lines in gate.log (all, verbatim)
2218:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
2220:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
2221:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
2421:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheape
2425:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
2429:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
2433:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
2437:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
2438:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
2439:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
2440:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
2454:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
2455:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
2456:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
2457:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
2460:  FAIL a4:failed  [last_update_success=True]
2463:  FAIL a4:unavailable  [0 still published: []]
2464:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2467:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
2468:  FAIL a4:buttons  [no button entity in the enabled roster]
2471:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2472:  FAIL a4:no_stale  [no available value before the break]
2475:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
2476:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
2484:  FAIL a10:no_credential  [token(s) in payload: secret-token]
2486:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
2496:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
2498:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
2506:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
2508:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
2512:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
2515:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
2518:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'assign_entity__dup', 'export_tuning_brief__dup']; missing=[]]
2521:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 's
2522:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
2525:  FAIL a8:already_configured  [duplicate setup aborted as None]
2538:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
2541:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
2544:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
2553:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2556:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2559:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
2574:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2575:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
2577:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
2578:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
2580:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
2583:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
2584:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2585:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2586:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
2589:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
2590:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
2738:  FAIL hb:positive_control  [a 600 ms spin read as 752.7 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2775:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
2797:  FAIL a6:list  [raised=True applied=False]
2798:  FAIL a6:list  [raised=False applied=True]
2800:  FAIL a6:loaded  [entry down after corrupt stores]
2804:  FAIL a11:invalid  [service no-op]
2807:  FAIL a12:migrates  [after=1 expected=7]
2811:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
3383:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
3387:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
3388:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
3789:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
3805:  ok   a red script whose output has no FAIL line still names its reason
3808:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
4335:  ok   the build exits 0 with no FAIL line
4369:  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
4371:  ok   a build that dies without a FAIL line is red, naming its exit
5402:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')

## Tracebacks in gate.log (first line of each)
count: 17

VERDICT: PASS

Note: every return code is 0, so the verdict is PASS by rule. The FAIL lines above are interleaved with per-case ok lines of self-check harnesses (e.g. a3:orjson, a4:bridged, a9:no_growth, hb:changed_save); whether each is an intended negative probe has not been verified here.
