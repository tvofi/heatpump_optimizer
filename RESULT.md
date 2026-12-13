head=ca6512d33d0ca3faa350165d07087c3d5b410d0e
target=HEAD
main=5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
merged-tree=b3cf894fe97a9a5b16d3526dae52b79681f07048
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 133 gated step(s) (selftest_scope select: MODE FULL, .github/workflows/governance.yml changed); beatd update-pr pr-args open-pr prepr re-run after launch
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

## Notes
- Target: LIVE (pull/4261/head) = HEAD = ca6512d3. TESTED=HEAD. Setup check OK (venv-ci python3).
- Merge: origin/main 5c7dbfa9 is already an ancestor of HEAD, so 'git merge origin/main' was a no-op. Merged tree = HEAD tree. No conflicts.
- Gate (step 3a): run.sh exit 0, ALL TEST SCRIPTS PASSED. Its FAIL-prefixed lines, verbatim, all inside harness negative-control cases (the checks deliberately feeding bad input and expecting FAIL):
    12678:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    12682:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    12686:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    12690:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    12694:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    12695:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    12696:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    12697:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    12711:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    12712:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    12713:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    12714:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    12717:  FAIL a4:failed  [last_update_success=True]
    12720:  FAIL a4:unavailable  [0 still published: []]
    12721:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    12724:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    12725:  FAIL a4:buttons  [no button entity in the enabled roster]
    12728:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    12729:  FAIL a4:no_stale  [no available value before the break]
    12732:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    12733:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    12741:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    12743:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    12752:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'find_setting', 'all_settings', 'comfort'] extra=[] not-save-or-menu=['learning:raise']]
    12759:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    12761:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    12765:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    12768:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
    12771:  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['apply_manual_plan__dup', 'factory_reset__dup', 'set_mode__dup']; missing=[]]
    12774:  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan']]
    12775:  FAIL a8:deregister  [17 registered after unload; catalog 16; extra=['leftover']; missing=[]]
    12778:  FAIL a8:already_configured  [duplicate setup aborted as None]
    12791:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    12794:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    12797:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    12813:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    12814:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    12816:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    12817:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    12819:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    12822:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    12823:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    12824:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    12825:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    12828:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    12829:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    12977:  FAIL hb:positive_control  [a 600 ms spin read as 728.7 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    13014:  FAIL hb:positive_control  [a 600 ms spin read as 601.1 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    13036:  FAIL a6:list  [raised=True applied=False]
    13037:  FAIL a6:list  [raised=False applied=True]
    13039:  FAIL a6:loaded  [entry down after corrupt stores]
    13043:  FAIL a11:invalid  [service no-op]
    13046:  FAIL a12:migrates  [after=1 expected=7]
    13050:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
    18365:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
    18366:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
    18367:  FAIL a16:debug_inline  [TypeError('not serializable')]
    18368:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
    18370:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
    18371:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
    18374:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
- Self-tests (step 3b), first pass: 5 waiter steps exited 1 with 'bg/lib.sh: No such file or directory' (beatd, update-pr, pr-args, open-pr, prepr). That was a gap in my runner, not a code failure: lib.sh is written by the ungated 'launch' step, which my runner skipped. I ran 'launch' (rc 0), then re-ran those five waiters: all rc 0. Logs: sst/*.log (first pass), rerun-*.log (second pass).
- owed-reds (step 3e, print only):
    arch-score / arch-score
    budget-raise-gate / budget-raise-gate
    codeql / Analyze (actions)
    codeql / Analyze (javascript-typescript)
    codeql / Analyze (python)
    gate
    governance / env-matrix
    governance / policy-docs
    governance / wave-script
    hassfest / hassfest
    pr-contract / pr-contract
    tests / arch-instrument
    tests / briefs
    tests / browser
    tests / closure-scope
    tests / closures
    tests / coverage
    tests / coverage-ratchet
    tests / fast (3.14)
    tests / mutation
    tests / typing
    validate / validate-hacs
- Comms: seat_comms init ok; this seat did not start the heartbeat loop or ckpt calls.

## Logs (tails of any nonzero rc: none in the final pass)
TOKENS input_tokens=152 output_tokens=31526 cache_creation_input_tokens=88079 cache_read_input_tokens=7230164 turns=76
METER started=2026-12-13T10:08:44Z finished=2026-12-13T11:36:13Z wall_s=5249 logs_bytes=2983478 model=claude-haiku-5-5
