VERDICT: FAIL (suites rc=1, cycle rc=1; red expected: tests/entities.py, untracked probe files)

head=1309758f18d6f9f7f609129e4bcd0d4b2c1208fb (probe tip named by the brief)
checkout=a579d2beec116991d9356a93e0fcd77e6eeb6150
tree=f92685827656283c9acf6e9f71c42681c52dbc39
commands:
  bash nzone_learner_probe/run.sh suites  rc=1
  bash nzone_learner_probe/run.sh cycle   rc=1

## FAIL lines (3 lines after each)
    | 10:  FAIL every tracked file is either measured or deliberately classified  [these force the FULL suite when touched: nzone_learner_probe/mut_p2.py, nzone_learner_probe/run.sh]
    | 11:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimiz
    | 12:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 13:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 14:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 15:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 16:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 17:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 18:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 19:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 20:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 21:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 22:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 23:  FAIL a4:failed  [last_update_success=True]
    | 24:  FAIL a4:unavailable  [0 still published: []]
    | 25:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 26:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 27:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 28:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 29:  FAIL a4:no_stale  [no available value before the break]
    | 30:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 31:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 32:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 33:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 34:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 35:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 36:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 37:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 38:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 39:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | 40:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'set_boost__dup', 'suggest_settings__dup']; missing=[]]
    | 41:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 42:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 43:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 44:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 45:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 46:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 47:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 48:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 49:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 50-
    | 51--- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    | 52-  ok   const.PLATFORMS is absent from production

## Last 40 lines of console
    |   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'set_boost__dup', 'suggest_settings__dup']; missing=[]]
    |   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    |   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    |   FAIL a8:already_configured  [duplicate setup aborted as None]
    |   FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    |   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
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
    | 10 of 3336 ENTITY CHECKS FAILED
    | tests/guard_pins.py rc 0 ok 647 fail 0 15 s
    | tests/dst_checks.py rc 0 ok 162 fail 0 73 s
    | tests/env_drift.py rc 0 ok 0 fail 0 182 s
    | tests/structure.py rc 0 ok 29 fail 0 107 s
    | tests/doc_claims.py rc 0 ok 487 fail 0 484 s
    | tests/typing_ruler.py rc 0 ok 21 fail 0 29 s
    | tests/class_ratchet.py rc 0 ok 27 fail 0 128 s
    | tests/finite_boundary.py rc 0 ok 164 fail 0 205 s
    | tests/assistant.py rc 0 ok 184 fail 0 6 s
    | tests/harness_headers.py rc 0 ok 119 fail 0 291 s
    | == command: bash nzone_learner_probe/run.sh suites rc=1
    | tree a579d2beec116991d9356a93e0fcd77e6eeb6150
    | tests/features_cycle.py rc 0 ok 44 fail 0 23 s
    | tests/features_model.py rc 0 ok 672 fail 0 204 s
    | == command: bash nzone_learner_probe/run.sh cycle rc=1

DONE
