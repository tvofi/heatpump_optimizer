VERDICT: RED (not PASS: run.sh suites exited 0 only because it reports its last suite; per-suite rcs below show 6 red suites)
head=82c4876480094461c7fe0432fe6ee866000b2a0e
brief-head=b8a33ef92862fc386d3c36a20d2d00ad4a8163c5 (the brief's head= value; the probe was checked out at 82c4876480094461c7fe0432fe6ee866000b2a0e)
target=refs/heads/ciproxy/job-nzone-learner-p2-step4-suites
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=edadff98c0f498cb2c61b8e3f8fd67d0d09d206c

Planned commands (rc or NOT RUN):
- run.sh suites: rc=0
- features_cycle.py at b8a33ef92862fc386d3c36a20d2d00ad4a8163c5: rc=0 wall=83.42 s
- features_cycle.py at 18316ac139aae34ba22847e37cf577de8c60dd02: rc=0 wall=1.98 s

FAIL lines (each with the 3 lines after it), from the suites run:
23:  FAIL architecture.md's module map lists every module in the package  [missing from the map: ['zone_learning.py']; named but not on disk: []]
24:  FAIL coordinator methods read those hubs through _ctx, not raw self  [left as self._X: _init_thermal_learning:3652]
25:  FAIL P2 owners: elapsed_seconds_owner is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live  [SEAM ['zone_learning.py:170 in GroupWatch._rows'] OWNER-MISSING [] STALE-DISPOSITION [] DEAD-RULE False (hits=10)]
26:  FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)  [planted={'two_zone_enabled': {'two_zone_enabled', 'elapsed_seconds_owner'}, 'wood_furnace_on': {'elapsed_seconds_owner', 'wood_furnace_on'}, 'dhw_enabled': {'elapsed_seconds_owner', 'dhw_enabled'}, 'state_age': {'elapsed_seconds_owner', 'state_age'}, 'on_threshold_kw': {'on_threshold_kw', 'elapsed_seconds_owner'}, 'plan_running_rule': {'elapsed_seconds_owner', 'plan_running_rule'}, 'peak_tie_rule': {'peak_tie_rule', 'elapsed_seconds_owner'}, 'cyclic_range_wrap': {'elap
27:  FAIL no migrated module reads a key off a mapping outside a dispositioned site; every module with a mapping read is migrated, residual or not an entry reader; no entry is stale  [STRAY [] STALE [] UNCLASSIFIED ['zone_learning.py'] RESIDUAL-STALE [] (hits=312)]
28:  FAIL every tracked file is either measured or deliberately classified  [these force the FULL suite when touched: nzone_learner_probe/mut_p2.py, nzone_learner_probe/run.sh]
29:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimiz
30:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
31:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
32:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
33:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
34:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
35:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
36:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
37:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
38:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
39:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
40:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
41:  FAIL a4:failed  [last_update_success=True]
42:  FAIL a4:unavailable  [0 still published: []]
43:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
44:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
45:  FAIL a4:buttons  [no button entity in the enabled roster]
46:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
47:  FAIL a4:no_stale  [no available value before the break]
48:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
49:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
50:  FAIL a10:no_credential  [token(s) in payload: secret-token]
51:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
52:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
53:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
54:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
55:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
56:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
57:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
58:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'set_away__dup', 'set_thermal_parameters__dup']; missing=[]]
59:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
60:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
61:  FAIL a8:already_configured  [duplicate setup aborted as None]
62:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
63-
64--- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
65-  ok   const.PLATFORMS is absent from production
--
80:  FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
81:  FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
82:  FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
83:  FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
84:  FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
85:  FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
86:  FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
87:  FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
88-  ok   wood_fuel.detected_wood_slots: true UTC step width across autumn fold and spring gap
89-  ok   wood_fuel.cheaper_windows: contiguous runs stay merged with true UTC endpoints across DST
90-  ok   wood_fuel._scan_wood_night: autumn fold compares instants, skipping past fold=0 step
--
107:  FAIL errors did not grow  [recorded 0, measured 6 (+6)]
108:  FAIL by_code[assignment] did not grow  [recorded 0, measured 1 (+1)]
109:  FAIL by_code[call-overload] did not grow  [recorded 0, measured 1 (+1)]
110:  FAIL by_code[no-any-return] did not grow  [recorded 0, measured 2 (+2)]
111:  FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
112:  FAIL by_code[var-annotated] did not grow  [recorded 0, measured 1 (+1)]
113:  FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
114-  coordinator.py                      1
115-  learner_progress.py                 1
116-  zone_groups.py                      1
117:  FAIL errors did not grow  [recorded 0, measured 6 (+6)]
118:  FAIL by_code[assignment] did not grow  [recorded 0, measured 1 (+1)]
119:  FAIL by_code[call-overload] did not grow  [recorded 0, measured 1 (+1)]
120:  FAIL by_code[no-any-return] did not grow  [recorded 0, measured 2 (+2)]
121:  FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
122:  FAIL by_code[var-annotated] did not grow  [recorded 0, measured 1 (+1)]
123-  ok   type_ignores did not grow
124-
125-6 of 14 typing-ruler checks FAILED
126:  FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
127-
128-1 of 12 typing-ruler source checks FAILED
129-tests/class_ratchet.py rc 1 ok 26 fail 1 101 s
130:FAIL P7: seams=34 above its recorded 31 (#3786): a new seam of the class; close it, or name why it is not one
131-CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
132-CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
133-CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
--
149:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
150:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
151:  FAIL dev/audit/rounds/round4/D6/claims.py RESULT arch_map_missing matches header  [header='0' printed='1']
152:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
153-  ok   an unrecorded run past half its bound still fails the headroom (null control)
154-  ok   and an unrecorded run within it passes
155:  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
156-  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
157-  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
158-  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

Timing (features_cycle.py, nothing else running beside it):
- b8a33ef92862fc386d3c36a20d2d00ad4a8163c5: 83.42 s
- 18316ac139aae34ba22847e37cf577de8c60dd02: 1.98 s

Per-suite rc (from run.log; run.sh suites exits with the rc of its last suite, so the top-level rc=0 is not a pass):
- features_surface rc 1 (fail 0 counted; traceback AttributeError nzone_active at fabric_learning.py:167 is in run.log)
- entities rc 1 (fail 73; expected red on the base until its pins are in)
- dst_checks rc 1 (fail 8)
- typing_ruler rc 1 (fail 7)
- class_ratchet rc 1 (fail 1)
- harness_headers rc 1 (fail 4)
- all others rc 0: features_actuation, features_inputs, features_plan, guard_pins, env_drift, structure, doc_claims, finite_boundary, assistant
Timings: one run each, same box, nothing else running beside features_cycle.py; the 83.42 s run at b8a33ef and 1.98 s at 18316ac are single measurements, not medians.
Brief head= discrepancy: the brief's head= value is b8a33ef; the probe head checked out and run was 82c4876.

Run log: run.log (sanitized of box paths).
DONE
