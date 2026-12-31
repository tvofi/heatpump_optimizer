VERDICT: RED (tests/entities.py fails at the head and at origin/main; the rest of the batch is green)

Head a924c3d201867e011103d85e1d71e06a612e1f5f on handoff-wip/r12-brc-on-m2-final. GOLDEN_MODE=drift. GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base with origin/main). Interpreter /opt/hpo/venv-ci/bin/python, PYTHONPATH=tests/hastub, one BLAS thread, PYTHONDONTWRITEBYTECODE=1. tests/entities.py ran in its own clean clone at the head; the others in a clean worktree at the head.

## Batch (run whole, four at a time)

| script | rc | last line | ok lines | seconds |
|---|---|---|---|---|
| entities | 1 | 2 of 3498 ENTITY CHECKS FAILED | 3570 | 1533 |
| features_model | 0 | ALL 1192 FEATURE CHECKS (MODEL SEAM) PASSED | 1230 | 472 |
| features_dhw | 0 | ALL 217 FEATURE CHECKS (DHW SEAM) PASSED | 217 | 124 |
| features_actuation | 0 | ALL 740 FEATURE CHECKS (ACTUATION SEAM) PASSED | 740 | 268 |
| features_surface | 0 | ALL 1474 FEATURE CHECKS (surface) PASSED | 1474 | 140 |
| features_inputs | 0 | ALL 386 FEATURE CHECKS (inputs) PASSED | 386 | 48 |
| config_flow_steps | 0 | ALL 1445 checks PASSED | 1445 | 69 |
| optimality | 0 | ALL 116 OPTIMALITY CHECKS PASSED | 116 | 184 |
| harness_headers | 0 | ALL 120 HARNESS HEADER CHECKS PASSED | 120 | 247 |

Every script ended at its closing line; none stops early.

## Red script run again alone

| run | rc | ok lines | FAIL lines | summary line |
|---|---|---|---|---|
| batch run (in batch) | 1 | 3570 | 73 | 2 of 3498 ENTITY CHECKS FAILED |
| alone, at head | 1 | 3570 | 73 | 2 of 3498 ENTITY CHECKS FAILED |
| alone, at origin/main dfbf802919 (GOLDEN_REF = merge-base of origin/main and dfbf802919, computed in that checkout) | 1 | 3571 | 72 | 1 of 3498 ENTITY CHECKS FAILED |

The two alone runs did not reproduce the batch count exactly (73 FAIL lines in the batch and at the head alone; 72 at origin/main). The summary counts (2 at the head, 1 at main) do not match the FAIL-line counts, and the log does not mark which checks the summary counts. Not established from the log.

## FAIL lines at the head, in full (alone run; line numbers are of entities-alone-head.log)

```
L2320:   FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
L2324:   FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
L2328:   FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
L2332:   FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
L2336:   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
L2337:   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
L2338:   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
L2339:   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
L2358:   FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
L2359:   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
L2360:   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
L2361:   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
L2364:   FAIL a4:failed  [last_update_success=True]
L2367:   FAIL a4:unavailable  [0 still published: []]
L2368:   FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
L2371:   FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
L2372:   FAIL a4:buttons  [no button entity in the enabled roster]
L2375:   FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
L2376:   FAIL a4:no_stale  [no available value before the break]
L2379:   FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
L2380:   FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
L2388:   FAIL a10:no_credential  [token(s) in payload: secret-token]
L2390:   FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
L2400:   FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
L2402:   FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
L2410:   FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
L2412:   FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
L2416:   FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
L2419:   FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
L2422:   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'export_tuning_brief__dup', 'set_boost__dup']; missing=[]]
L2425:   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
L2426:   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
L2429:   FAIL a8:already_configured  [duplicate setup aborted as None]
L2442:   FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
L2445:   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
L2448:   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
L2457:   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
L2460:   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
L2463:   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
L2478:   FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
L2479:   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
L2481:   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
L2482:   FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
L2484:   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
L2487:   FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
L2488:   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
L2489:   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
L2490:   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
L2493:   FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
L2494:   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
L2642:   FAIL hb:positive_control  [a 600 ms spin read as 742.9 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
L2679:   FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
L2706:   FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
L2708:   FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
L2712:   FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
L2713:   FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
L2714:   FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
L2718:   FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
L2720:   FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
L2725:   FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
L2729:   FAIL pub:quiet  [no request, no extra solve: []]
L2730:   FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
L2731:   FAIL pub:before_next_solve  [plans held: []]
L2732:   FAIL pub:before_extra_solve  [plans held: []]
L2733:   FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
L2740:   FAIL a6:list  [raised=True applied=False]
L2741:   FAIL a6:list  [raised=False applied=True]
L2743:   FAIL a6:loaded  [entry down after corrupt stores]
L2747:   FAIL a11:invalid  [service no-op]
L2750:   FAIL a12:migrates  [after=1 expected=7]
L2754:   FAIL a13:currency  [coordinator='SEK' instance='EUR']
L3587:   FAIL a mutant swapped into a worker tree within one mtime second runs as the mutant, and the baseline after its restore runs green, in both orders and through null_edit, the drive and verify_eight.py's worker swapping through it; a bare write of the same sequences reads the cached bytecode  [swapped={'eager': (0, 1, 0), 'lazy': (1, 0), 'null': (1, 0)} bare={'eager': (0, 1, 0), 'lazy': (1, 0)} drive=[(True, ['p.write_text'])] seat=[(True, [])]]
L4242:   FAIL every InputReader key is an options-flow entity field, so the Health card has its label  [52 keys; not options fields: []; reads keyed some other way: ["coordinator.py:3234 Tuple(elts=[Call(func=Attribute(value=Call(func=Attribute(value=Name(id='dt_util', ctx=Load()), attr='utcnow', ctx=Load())), attr='replace', ctx=Load()), keywords=[keyword(arg='second', value=Constant(value=0)), keyword(arg='microsecond', value=Constant(value=0))]), Call(func=Name(id='dict', ctx=Load()), args=[Call(func=Name(id='vars', ctx=Load()), args=[Name(id='st', ctx=Load())])]), Attribute(value=Name(id='tp', ctx=Load()), attr='one_store', ctx=Load()), Attribute(value=Name(id='tp', ctx=Load()), attr='combi_read_lower_probe', ctx=Load()), Name(id='seen', ctx=Load())], ctx=Load())"]]
```

Present at origin/main too (same check-name prefix, FAIL there): every prefix except one. The head-only one is: 'every InputReader key is an options-flow entity field, so the Health card has its label' (line 4242; ok at origin/main). Detail text differs between head and main on many lines, e.g. the hb:positive_control spin readings and pub:* solve counts, which vary between runs.

## Tracebacks at the head (16 blocks, last five lines of each 11-line block)

All 16 sit in the section 'Climate and switch platforms'. Each is an exception logged by store.py save_held, followed by an ok result; none is a FAIL line.

```
== TB@L1390
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    ok   turning the external-heat override on and off moves boost's held flag (#3862)
== TB@L1434
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1446
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1458
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1470
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1482
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    ok   every switch turned off shows off at once, while the published payload still says on
== TB@L1497
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1509
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1521
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1533
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1545
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1557
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1569
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1581
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1593
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
  Could not persist boost state: 'FakeCoordinator' object has no attribute 'entry'
== TB@L1605
    File "<clone>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
      f"{DOMAIN}_{coord.entry.entry_id}_boost",
                  ^^^^^^^^^^^
  AttributeError: 'FakeCoordinator' object has no attribute 'entry'
    ok   every entity action has a row or a stated exemption
```

## Not run / not established
- Nothing beyond the requested reruns; no repair, no pull request, no push but this result.
- Why the FAIL counts differ between runs, and which checks the summary counts, is not established.
- The head-only FAIL and the timing checks (hb:*, pub:*) are not diagnosed here.
