VERDICT: INCOMPLETE

Preview tree d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc; merge base (GOLDEN_REF) a5b4956115a9a399e00bf0a157b2f22779569653. Mode: GATE_SCOPE=full, GOLDEN_MODE=strict. tests/stress.py excluded; tests/rolling.py not run (SLOW unset, as run.sh full mode skips it). tests/entities.py ran alone in a clean clone.
Per-script comparison only: the FAIL column says whether the script fails at the merge base; individual FAIL lines were not matched one by one. entities: in the full run it hit the 3600 s timeout (rc 124); run alone it ended rc 1 at 2477 s, and at the merge base rc 1 at 2461 s. No repairs were made.

## Table

| script | rc | last line | seconds | stops after |
|---|---|---|---|---|
| closure_selftest | 0 | ALL 137 closure shrink pins PASSED | 7 |  |
| env_drift_claims | 0 | claims hygiene: a5b4956115a9a399e00bf0a157b2f22779569653 ok | 1 |  |
| validate | 0 | NO ISSUES | 46 |  |
| edge | 0 | ALL EDGE CASES PASS | 77 |  |
| backtest | 0 | ALL 25 BACKTEST CHECKS PASSED | 139 |  |
| golden | 1 | commit message; `--record` is meant to be a decision, not a reflex. | 269 |  |
| env_drift | 0 | NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes | 215 |  |
| boost_drift_replay | 0 | ALL 46 BOOST DRIFT CHECKS PASSED | 418 |  |
| optimality | 0 | ALL 116 OPTIMALITY CHECKS PASSED | 589 |  |
| plan_view | 0 | plan reason codes, price provenance and slot energy OK | 10 |  |
| frontend | 0 | ALL FRONTEND CHECKS PASSED | 0 |  |
| features | 1 | AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store' | 1688 |  |
| features_plan | 1 | AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store' | 4 |  |
| card | 0 | ALL CARD CHECKS PASSED | 765 |  |
| setup_qa_render | 0 | QA RENDERS WRITTEN | 1 |  |
| card_drift | 0 | card_drift: identical in all 50 states | 20 |  |
| features_surface | 1 | 1 of 1474 FEATURE CHECKS (surface) FAILED | 415 |  |
| features_inputs | 1 | AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c' | 20 |  |
| features_model | 1 | 4 of 1186 FEATURE CHECKS (MODEL SEAM) FAILED | 915 |  |
| entities | 124 |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT | 3600 | stops after 3541 checks |
| arch_score | 0 | ALL 660 ARCHITECTURE SCORE CHECKS PASSED | 3161 |  |
| features_actuation | 0 | ALL 738 FEATURE CHECKS (ACTUATION SEAM) PASSED | 727 |  |
| features_cycle | 0 | ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED | 13 |  |
| arch_score_head | 1 | 1 of 18 ARCHITECTURE SCORE HEAD CHECKS FAILED | 208 |  |
| features_dhw | 0 | ALL 209 FEATURE CHECKS (DHW SEAM) PASSED | 191 |  |
| setup_check | 0 | ALL 395 SETUP CHECK CHECKS PASSED | 76 |  |
| block_duty | 0 | ALL 286 BLOCK DUTY CHECKS PASSED | 25 |  |
| boost_duration | 0 | ALL 75 BOOST DURATION CHECKS PASSED | 1 |  |
| doc_claims | 0 | ALL 493 checks PASSED | 628 |  |
| wood_advisor | 0 | ALL 38 wood-advisor checks PASSED | 1 |  |
| config_flow_steps | 1 | 2 of 1445 checks FAILED | 92 |  |
| assistant | 0 | ALL 217 assistant checks PASSED | 17 |  |
| cycle_lane | 0 | ALL 30 checks PASSED | 214 |  |
| structure | 1 | message: main's history keeps it and never a pull-request body. | 79 |  |
| typing_ruler | 1 | 1 of 12 typing-ruler source checks FAILED | 41 |  |
| ha_contract | 0 | ALL 4 convention checks PASSED | 1 |  |
| manual_plan | 0 | ALL 187 manual plan checks PASSED | 22 |  |
| open_meteo | 0 | ALL OPEN-METEO CHECKS PASSED | 0 |  |
| solar_alignment | 0 | ALL SOLAR ALIGNMENT CHECKS PASSED | 1 |  |
| guard_pins | 1 | IndexError: tuple index out of range | 44 |  |
| debug_collect | 0 | ALL 237 DEBUG COLLECT CHECKS PASSED | 3 |  |
| finite_boundary | 0 | ALL 167 FINITE BOUNDARY CHECKS PASSED | 272 |  |
| class_ratchet | 0 | RESULT classes=27 controls_run=25 void=1 failed=0 | 122 |  |
| layout | 0 | layout self-test: ok | 18 |  |
| deployment_shape | 0 | ALL DEPLOYMENT SHAPE CHECKS PASSED | 4 |  |
| md_tables | 0 | RESULT doc_misrendered_lines=0 count | 1 |  |
| harness_headers | 1 | 2 of 120 HARNESS HEADER CHECKS FAILED | 359 |  |

## FAIL lines (full)

### features
```
  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
  ok   a pump command that FAILED is not remembered as done
```

### features_surface
```
  FAIL without a valve one step serves any house, however stiff; behind one a light room's own circuit counts
1 of 1474 FEATURE CHECKS (surface) FAILED
```

### features_model
```
  FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('zone_physics', 'simulate_nzone')]]
  FAIL the probe-following readers are the AST's readers of buffer_room_temp  [[('zone_physics', 'simulate_nzone')]]
  FAIL active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)  [mig=unasked share=0.0 sum=530.0]
  FAIL every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)  [['comfort_band.py:combi_store_needs:163']]
4 of 1186 FEATURE CHECKS (MODEL SEAM) FAILED
```

### entities
```
  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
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
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'export_tuning_brief__dup', 'suggest_settings__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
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
  FAIL hb:positive_control  [a 600 ms spin read as 729.8 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
  FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
  FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
  FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
  FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
  FAIL pub:quiet  [no request, no extra solve: []]
  FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
  FAIL pub:before_next_solve  [plans held: []]
  FAIL pub:before_extra_solve  [plans held: []]
  FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  FAIL a6:loaded  [entry down after corrupt stores]
  FAIL a11:invalid  [service no-op]
  FAIL a12:migrates  [after=1 expected=7]
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
  FAIL the window reader asks the reviews endpoint and joins what it answers into its map (#1471)  [ledger has a reviews request=False; fetchWindow returned {'error': 'no github remote on origin', 'reviews': [], 'comments': 0} -- the endpoint the reviewer contract allows a verdict to arrive on is the one a reader that never asks for it cannot see, and the map is what the walk counts]
  FAIL and it asks whether or not the window posted a review, with the body and comment reads as the ledger's null control (#1471)  [empty window: {'error': 'no github remote on origin', 'reviews': [], 'comments': 0}; ledger body=False comments=False reviews=False -- a zero on the reviews row must be a read that answered nothing, not a read that was never made, which is what the other two rows are here to say]
  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
  ok   a red script whose output has no FAIL line still names its reason
  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [seam: tests/features_model.py holds span 'R12-SEAM-plant-laws', whose home is tests/features_surface.py]
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['copy: tests/features_plan.py:12322 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['copy: tests/features_plan.py:315 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:355 binds _ds_split, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ["seam: tests/features_model.py holds span 'R12-SEAM-plant-laws', whose home is tests/features_surface.py"]]
```

### arch_score_head
```
  FAIL every function over ten parameters is a dispositioned row (#1776)  [unlisted: ['running_cycle.judge']: take the horizon, the weather series or a frozen record of the related arrays, or row the function here with why it stays over the line]
1 of 18 ARCHITECTURE SCORE HEAD CHECKS FAILED
```

### config_flow_steps
```
  FAIL an install from the full initial walk: no untouched page reloads  [reloaded ['building']]
  FAIL null control: one changed value on one page reloads exactly that page  [reloaded ['tuning', 'building']]
2 of 1445 checks FAILED
```

### structure
```
FAIL functions_cc_over_15 25 > 23 (+2)
FAIL module_excess_loc 16725 > 16700 (+25)
```

### typing_ruler
```
  FAIL errors did not grow  [recorded 0, measured 2 (+2)]
  FAIL by_code[no-untyped-call] did not grow  [recorded 0, measured 2 (+2)]
2 of 10 typing-ruler checks FAILED
  FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
1 of 12 typing-ruler source checks FAILED
```

### harness_headers
```
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=315.8s against 240s (50% of its 480s bound)]
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
2 of 120 HARNESS HEADER CHECKS FAILED
```

## Tracebacks (last five lines of each block)

### features (23 traceback block(s); last one shown)
```
                       ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<box>/brc-preview/custom_components/heatpump_optimizer/pump_arbiter.py", line 1834, in _effective
    inp.params.one_store and inp.params.combi_read_lower_probe,
    ^^^^^^^^^^^^^^^^^^^^
AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store'
```

### features_plan (1 traceback block(s); last one shown)
```
                       ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<box>/brc-preview/custom_components/heatpump_optimizer/pump_arbiter.py", line 1834, in _effective
    inp.params.one_store and inp.params.combi_read_lower_probe,
    ^^^^^^^^^^^^^^^^^^^^
AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store'
```

### features_surface (1 traceback block(s); last one shown)
```
  ok   a stored floor and a stored drift reference take finite numbers only; null: 2.5 and [1, 2.5] are read
-- R12 survivor checks: surface seam (ledger, valve_store)
  ok   freeze_month_report excludes both reason and scenario lines from billed lines
  ok   wood_share stays finite for scalars and arrays when flow_set == floor_temp or margin == 0
1 of 1474 FEATURE CHECKS (surface) FAILED
```

### features_inputs (1 traceback block(s); last one shown)
```
    stop_c = _combi_heat_stop_c(inp)
  File "<box>/brc-preview/custom_components/heatpump_optimizer/pump_arbiter.py", line 813, in _combi_heat_stop_c
    return None if inp.params is None or (stop := inp.params.combi_heat_stop_c) is None else _as_target(inp.config, stop)
                                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c'
```

### entities (16 traceback block(s); last one shown)
```
  ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
  ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
  ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
-- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
  ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
```

### features_actuation (50 traceback block(s); last one shown)
```
  ok   boundary killers: FeedbackRun.draw_kw=0.0, OOB index, out=None ask_k=0.0, missing band/step, low limit, served_kw, and kw>s
  ok   rec threading (_arbitrate -> _note_pass -> _pass_record -> _map_inputs), unclamped offset_k, and stopped low-limit clamp (I3 preserved)
  ok   boundary killers: ask_k kept at exact heating floor (level == floor) and negative ask clamped to -FEEDBACK_DOWN_K
  ok   carry audit (#6/#8): disinfection clears closed latch; stale or ahead open dhw_run clears on _effective early return and MODE_OFF drops run
ALL 738 FEATURE CHECKS (ACTUATION SEAM) PASSED
```

### features_cycle (4 traceback block(s); last one shown)
```
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
  ok   an emitter kind this version does not know raises one repair notice naming it, however often it is stored; a known one none
  ok   a fan that reads off stands in the live model and voids the evidence, while the plan takes it as running; on, unread or without an entity it runs
ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED
```

### doc_claims (1 traceback block(s); last one shown)
```
  ok   a new gated field no row names is red (null control)
  ok   every row's gate is still referenced in its owning module
  ok   a gate its module no longer references is red (null control)
  ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration
ALL 493 checks PASSED
```

### guard_pins (1 traceback block(s); last one shown)
```
    result = effect(*args, **kwargs)
  File "<box>/brc-preview/tests/guard_pins.py", line 14580, in <lambda>
    with mock.patch.object(tm, "uncoupled_dhw_tracks", side_effect=lambda *a: (seen_cb.append(a[9][0]) or ("s",))):
                                                                                              ~^^^
IndexError: tuple index out of range
```

## Red scripts rerun alone and at the merge base

| script | alone at preview (rc) | at merge base (rc) | FAIL present at base |
|---|---|---|---|
| golden | 1 | 1 | yes (rc 1) |
| features | 1 | 0 | no (passes at base) |
| features_plan | 1 | 0 | no (passes at base) |
| features_surface | 1 | 0 | no (passes at base) |
| features_inputs | 1 | 0 | no (passes at base) |
| features_model | 1 | 1 | yes (rc 1) |
| entities | 1 | 1 | yes (rc 1) |
| arch_score_head | 1 | 0 | no (passes at base) |
| config_flow_steps | 1 | 0 | no (passes at base) |
| structure | 1 | 2 | yes (rc 2) |
| typing_ruler | 1 | 0 | no (passes at base) |
| guard_pins | 1 | 0 | no (passes at base) |
| harness_headers | 1 | 1 | yes (rc 1) |
