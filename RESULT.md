VERDICT: RED (every planned command ran to the end; the reds are read against base below)
head=e99f8edad0a8fa456d93d75e94181a2c191a00bd (code 081d8b5b646fc96c039445dfc099a344581bb877 + cycle_surface_probe/)
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=6f2a57ea02
tree=42f254fa5bdc586ee8bb42f6e69b1abf9322c857
PYTHONPATH=tests/hastub (no other env); canonical deps from tests/requirements-ci.txt, hash-pinned, Python 3.14.7

## Planned commands and rc
- install (pip --require-hashes -r tests/requirements-ci.txt): rc=0
- cycle_surface_probe/run.sh features: rc=1 (base also rc=1; see below)
- cycle_surface_probe/run.sh cycle: rc=0
- cycle_surface_probe/run.sh suites: rc=1 (base also rc=1)
- cycle_surface_probe/run.sh typing: rc=0 by its own exit, but mypy crashed (exit 2) on head: see FAIL; base run printed 3 FAIL and rc=0 (its rc is the exit of a pipe to tail, so it does not grade)
- cycle_surface_probe/run.sh null 37b1d71 e99f8ed: rc=0
- GOLDEN_MODE=drift tests/env_drift.py --all 37b1d71: rc=0
- tools/audit/fold_ledger.py check (-I): rc=0
- base re-runs of the reds (features, suites, typing) in a worktree at 37b1d71: rc=1, 1, 0

## Reads of the reds against base
features: base 1 FAIL, head 2 FAIL. Head-only: 'the HASTUB_TZ subprocess suite passed' fails with AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_bands' (zone_solver.py _entries, reached from early_cutoff.py threshold). The same AttributeError ends the D16-s2-01 null control at head. This is head code, not the probe folder.
suites: base 47 FAIL lines, head 46. Head-only: P2 owners sensor_trajectory (coordinator.py:2517 in _sim_coldest, owner missing); P2 sibling null-control line; 'every tracked file is measured or deliberately classified' (cycle_surface_probe/run.sh and whole_solves.py force the FULL suite: the probe folder is unclassified); a8:register_once count (21 vs 18). Base-only: a8:register_once with different names, a9:no_growth, hb:changed_save, and a CPU-bound timing check (sysid_estimator_frontier, 243 s against 240 s) that is timing noise.
typing: head mypy crashed with INTERNAL ERROR in scipy-stubs/sparse/_construct.pyi (exit 2), so the typing ruler's census did not run on head. Base ran mypy and printed 3 growth FAILs (errors 8, arg-type 1, no-any-return 7 above recorded 0). Head-only: the crash. Not analysed further.
entities.py (in the suites lane) and dst_checks.py, class_ratchet.py, harness_headers.py: their FAIL lines are in the suites block below.

## Golden drift vs base (GOLDEN_MODE=drift)
NO UNCLAIMED DRIFT: 57 scenarios checked against 37b1d71. NO STALE FIXTURE: 57 committed fixtures still match this tree's capture. No fixture moved. May-drift fixtures that did not move: capacity_tariff_15min, confidence_margins, cycling_cost, direct_flow_carnot, flat_prices, fuse_guard, narrow_band, precip_snow, shoulder.
Null control (base vs head, whole solves): every field identical except solve_time_ms (timing).
fold_ledger: 88 classes, 1232 instances, 0 violation(s).

## Every FAIL line of the head logs, with the 3 lines after it (each behind '    | ')
### probe-features.log
    | 3:  FAIL the HASTUB_TZ subprocess suite passed  [eatpump_optimizer/custom_components/heatpump_optimizer/zone_solver.py", line 210, in zone_configs
    | 4:  FAIL D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's displace 2); the tick is what carries the newer step  [([], [('switch', 'turn_on', {'entity_id': 'switch.hp'}), ('mqtt', 'publish', {'topic': 'ecl110/displace/set', 'payload': '9', 'qos': 1, 'retain': False}), ('mqtt', 'publish', {'topic': 'ecl110/command', 'payload': '{"source": "heatpump_optimizer", "reason": "scheduled_update", "timestamp": "2026-01-10T06:16:00+00:00", "command": {"type": "ecl110_control", "heat_pump_on": true, "displace": 9}, "context": {"price": 1.0, "mode"
    | 5-  File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 344, in on_room_event
    | 6-    limit = threshold(inp, now)
    | 7-  File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 278, in threshold
### probe-suites.log
    | 7:  FAIL P2 owners: sensor_trajectory is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live  [SEAM ['coordinator.py:2517 in _sim_coldest', 'coordinator.py:2517 in _sim_coldest'] OWNER-MISSING [] STALE-DISPOSITION [] DEAD-RULE False (hits=5)]
    | 8:  FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)  [planted={'two_zone_enabled': {'sensor_trajectory', 'two_zone_enabled'}, 'wood_furnace_on': {'sensor_trajectory', 'wood_furnace_on'}, 'dhw_enabled': {'sensor_trajectory', 'dhw_enabled'}, 'state_age': {'sensor_trajectory', 'state_age'}, 'on_threshold_kw': {'on_threshold_kw', 'sensor_trajectory'}, 'plan_running_rule': {'plan_running_rule', 'sensor_trajectory'}, 'peak_tie_rule': {'sensor_trajectory', 'peak_tie_rule'}, 'cyclic_range_wrap': {'cyclic_range_wrap', 'sensor_traj
    | 9:  FAIL every tracked file is either measured or deliberately classified  [these force the FULL suite when touched: cycle_surface_probe/run.sh, cycle_surface_probe/whole_solves.py]
    | 10:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimiz
    | 11:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 12:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 13:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 14:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 15:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 16:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 17:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 18:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 19:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 20:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 21:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 22:  FAIL a4:failed  [last_update_success=True]
    | 23:  FAIL a4:unavailable  [0 still published: []]
    | 24:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 25:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 26:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 27:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 28:  FAIL a4:no_stale  [no available value before the break]
    | 29:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 30:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 31:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 32:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 33:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 34:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 35:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 36:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 37:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 38:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | 39:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'assign_entity__dup', 'restore_learned_snapshot__dup']; missing=[]]
    | 40:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 41:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 42:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 43:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 44:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 45:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 46:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 47-
    | 48--- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    | 49-  ok   const.PLATFORMS is absent from production
    | --
    | 84:FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
    | 85-CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | 86-CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | 87-CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | --
    | 103:  FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | 104:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    | 105:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    | 106:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 107-  ok   an unrecorded run past half its bound still fails the headroom (null control)
    | 108-  ok   and an unrecorded run within it passes
    | 109:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 110-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    | 111-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    | 112-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
### probe-typing.log
    | 13:  FAIL mypy exited 0 or 1 (clean, or errors found)  [exit 2; a toolchain that dies emits one or two lines and a naive counter reads that as a near-perfect score. First line: <tmp>/v/lib/python3.14/site-packages/scipy-stubs/sparse/_construct.pyi: error: INTERNAL ERROR -- Please try using mypy master on GitHub:]
    | 14-
    | 15-1 of 6 typing-ruler checks FAILED

### base reds (base/features.log, base/suites.log, base/typing.log): FAIL lines with 3 after
### base features.log
    | 3:  FAIL D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's displace 2); the tick is what carries the newer step  [([], [('switch', 'turn_on', {'entity_id': 'switch.hp'}), ('mqtt', 'publish', {'topic': 'ecl110/displace/set', 'payload': '9', 'qos': 1, 'retain': False}), ('mqtt', 'publish', {'topic': 'ecl110/command', 'payload': '{"source": "heatpump_optimizer", "reason": "scheduled_update", "timestamp": "2026-01-10T06:16:00+00:00", "command": {"type": "ecl110_control", "heat_pump_on": true, "displace": 9}, "context": {"price": 1.0, "mode"
    | 4-  ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
    | 5-  ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
    | 6-  ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
### base suites.log
    | 7:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimiz
    | 8:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    | 9:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    | 10:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    | 11:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    | 12:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    | 13:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    | 14:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    | 15:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    | 16:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    | 17:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    | 18:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    | 19:  FAIL a4:failed  [last_update_success=True]
    | 20:  FAIL a4:unavailable  [0 still published: []]
    | 21:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 22:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    | 23:  FAIL a4:buttons  [no button entity in the enabled roster]
    | 24:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 25:  FAIL a4:no_stale  [no available value before the break]
    | 26:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    | 27:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    | 28:  FAIL a10:no_credential  [token(s) in payload: secret-token]
    | 29:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    | 30:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    | 31:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    | 32:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    | 33:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    | 34:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    | 35:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    | 36:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['factory_reset__dup', 'reset_heat_loss_learners__dup', 'set_thermal_parameters__dup']; missing=[]]
    | 37:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    | 38:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    | 39:  FAIL a8:already_configured  [duplicate setup aborted as None]
    | 40:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    | 41:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    | 42:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    | 43:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 44:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
    | 45:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | 46:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 47-
    | 48--- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    | 49-  ok   const.PLATFORMS is absent from production
    | --
    | 84:FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
    | 85-CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | 86-CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | 87-CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | --
    | 103:  FAIL every inlined walk matches the canonical helper and no depth root remains  [FAIL harness contract: dev/audit/harnesses/duty_switch_seeded_descent.py: unexempted ['pin']
    | 104:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    | 105:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    | 106:  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=243.3s against 240s (50% of its 480s bound)]
    | 107:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 108-  ok   an unrecorded run past half its bound still fails the headroom (null control)
    | 109-  ok   and an unrecorded run within it passes
    | 110:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    | 111-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    | 112-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    | 113-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
### base typing.log
    | 25:  FAIL errors did not grow  [recorded 0, measured 8 (+8)]
    | 26:  FAIL by_code[arg-type] did not grow  [recorded 0, measured 1 (+1)]
    | 27:  FAIL by_code[no-any-return] did not grow  [recorded 0, measured 7 (+7)]
    | 28-  ok   type_ignores did not grow
    | 29-
    | 30-3 of 11 typing-ruler checks FAILED

DONE
