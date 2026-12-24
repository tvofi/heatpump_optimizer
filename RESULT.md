# RESULT: batchc-18316ac1-r-gate

head=18316ac139aae34ba22847e37cf577de8c60dd02
target=18316ac139aae34ba22847e37cf577de8c60dd02
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=ad05c1d9e6395a1ff173a6980417b41210d36017

fold_ledger check rc=0 (0 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (0 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (24 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (1 s, logs/005.log)
closure no-copies rc=0 (13 s, logs/006.log)
policy_lint rc=0 (70 s, logs/007.log)
structure rc=0 (50 s, logs/008.log)
class_ratchet rc=0 (84 s, logs/009.log)
run.sh rc=1 (5947 s, logs/010.log)
features rc=1 (1109 s, logs/011.log)
features_actuation rc=0 (81 s, logs/012.log)
features_cycle rc=0 (0 s, logs/013.log)
features_dhw rc=0 (6 s, logs/014.log)
features_inputs rc=0 (34 s, logs/015.log)
features_model: NOT RUN
features_plan: NOT RUN
features_surface: NOT RUN
entities: NOT RUN
guard_pins: NOT RUN
wave-script rc=0 (5 of 5 steps)

    >>> FAILED: python3 tests/features.py
    >>> FAILED: python3 tests/entities.py
    >>> FAILED: python3 tests/harness_headers.py
    FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
    FAIL architecture.md's module map lists every module in the package  [missing from the map: ['zone_learning.py']; named but not on disk: []]
    FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sen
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
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'reset_heat_loss_learners__dup', 'set_thermal_parameters__dup']; missing=[]]
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    FAIL a8:already_configured  [duplicate setup aborted as None]
    FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
    and 31 more FAIL lines, all in logs/010.log
    FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
    ok   #1523 class check null control: dropping the experiment's consult re-opens exactly its seam
    
    -- Actuation routing: every accepted domain reaches its consumer (#1526)
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
The script was ended from outside; what is marked NOT RUN did not run.
REASON: run.sh rc=1: FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
REASON: features rc=1: FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
VERDICT: FAIL
