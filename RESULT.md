VERDICT: FAIL
FAIL reason: tests/features.py rc=1 (ImportError: _LEARNER_TRUST_REGION not importable from heatpump_optimizer.coordinator), tests/harness_headers.py rc=1 (4 of 119 header checks), tests/entities.py rc=1 (12 of 3352 entity checks). Each of the three is red at base ef96c477 with the same failure, so all three are inherited, not introduced by dec1f2eb.
head=dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4
base=ef96c477829cbb93eaccacfc363367b79ff21369
base-ancestor-of-head: yes

Planned commands and rc:
  setup: PYTHONPATH=tests/hastub python3 -c 'import sys; sys.path.insert(0,"tests"); import layout, homeassistant' rc=0
  setup: python3 tests/env_drift.py --install-merge-driver rc=0 (MERGE-CLAIM already-installed)
  head: PYTHONPATH=tests/hastub python3 tests/features.py rc=1
  head: PYTHONPATH=tests/hastub python3 tests/entities.py rc=1 (worktree rerun; the first in-checkout run hit a 1500 s cap, rc=124, superseded)
  head: PYTHONPATH=tests/hastub python3 tests/doc_claims.py rc=0
  head: PYTHONPATH=tests/hastub python3 tests/frontend.py rc=0
  head: PYTHONPATH=tests/hastub python3 tests/harness_headers.py rc=1
  base: PYTHONPATH=tests/hastub python3 tests/features.py rc=1 (same ImportError)
  base: PYTHONPATH=tests/hastub python3 tests/harness_headers.py rc=1 (same 4 FAIL lines)
  base: PYTHONPATH=tests/hastub python3 tests/entities.py rc=1 (same summary, 12 of 3352; 70 FAIL-prefixed lines in both)

Base and head give identical FAIL lines for harness_headers.py and identical summaries for entities.py. Base and head features.py give the same ImportError.
Not run: none of the planned commands.

Note, not a test script: the session stop hook reported policy_lint errors in tools/audit/README.md lines 292-299 at dec1f2eb (six unresolvable citations). This run changed no tracked file.

Log extracts. Each line below is behind "    | " and is copied from the run's log; the checkout prefix is shortened to a repository-relative path.

== tests/features.py, head: last 40 lines ==
    |   ok   callers that pass no other channel get the pre-T3b slot, byte for byte
    |   ok   the recorded winter day shares steps and every one respects capacity
    | 
    | -- T4a — insurance and detectors (#42 #26 #11 #12)
    |   ok   centred noise accumulates nothing
    |   ok   a -0.4 °C step trips at exactly the hand-computed fourth sample
    |   ok   recovery releases through hysteresis, not at the trip line
    |   ok   the wrong-side residual never accumulates
    |   ok   the detector's state survives a store round trip
    |   ok   a corrupt payload loads as a QUIET detector, not a latched one
    |   ok   the statistic is capped, so release lag cannot grow with trip length
    |   ok   a tripped detector nothing feeds for hours force-releases as stale
    |   ok   an unknown feed history starts the clock instead of releasing blind
    |   ok   three cold intervals after a clean day are not yet a window
    |   ok   the fourth trips the detector through the real learner
    |   ok   a tripped detector freezes every learner with reason ventilation
    |   ok   while frozen, cold residuals feed the detector but never the model
    |   ok   closing the window releases the freeze through the same path
    |   ok   ten warm intervals never look like a window
    |   ok   the per-sample clip is half the trip threshold
    |   ok   one glitched -10 °C reading cannot trip the detector alone
    |   ok   but a third consecutive one is a window, not a glitch
    |   ok   a steady cold residual from the first sample on is a bias, not a window
    |   ok   and a window opening on top of that bias still trips
    |   ok   a detector latched on a bias releases once the bias is its level
    |   ok   a glitch on the very first sample seeds the reference clipped, not raw
    |   ok   a warm glitch moves the reference no further than the clip allows
    |   ok   a bias scaling with the sun never trips the detector: the feed passes the interval's sun in kWh/m², and the fit learns its slope
    |   ok   an unknown irradiance feeds the detector as no sun
    |   ok   the reference survives a store round trip
    |   ok   the seeding sample folds nothing, and a fit at its seed round-trips
    |   ok   a non-finite residual or regressor feeds nothing, not even the fit
    |   ok   days at one heat input cannot wind any coefficient's variance past its prior
    |   ok   the prior weighs as one sample: a second sample moves the level halfway
    |   ok   a corrupt reference loads as none, to be re-seeded, never as a number
    |   ok   the extracted Newton step leaves the learned scale unchanged
    | Traceback (most recent call last):
    |   File "tests/features.py", line 21776, in <module>
    |     from heatpump_optimizer.coordinator import _LEARNER_TRUST_REGION as _HL_TR
    | ImportError: cannot import name '_LEARNER_TRUST_REGION' from 'heatpump_optimizer.coordinator' (custom_components/heatpump_optimizer/coordinator.py)
== tests/harness_headers.py, head (worktree rerun): FAIL blocks ==
    |   FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    |   FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
    |   ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_stale matches header
    |   ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_unverifiable matches header
    |   ok   dev/audit/rounds/round4/D6/claims.py RESULT config_defaults_compared matches header
    |   FAIL dev/audit/rounds/round4/D6/claims.py RESULT arch_map_missing matches header  [header='0' printed='1']
    |   ok   dev/audit/rounds/round4/D6/claims.py RESULT arch_map_phantom matches header
    |   ok   dev/audit/rounds/round4/D6/claims.py RESULT ha_importers_unnamed matches header
    |   ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py exists
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
== tests/harness_headers.py, head (worktree rerun): last 40 lines ==
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=10.5s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 4 of 119 HARNESS HEADER CHECKS FAILED
== tests/entities.py, head (worktree rerun): FAIL blocks ==
    |   FAIL architecture.md's module map lists every module in the package  [missing from the map: ['zone_learning.py']; named but not on disk: []]
    |   ok   architecture.md's HA boundary names exactly the module-level importers
    |   ok   architecture.md's function-level touchers are the tree's
    |   ok   architecture.md's HA-free remainder is the tree's: every module but the named importers and the documented touchers
    |   FAIL and that commit is reachable from HEAD  [updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of HEAD -- re-point it at the merge this handover reflects (a shallow clone cannot answer this; the gate jobs check out with fetch-depth: 0)]
    |   FAIL and reachable from origin/main, so a squash cannot orphan it  [updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of origin/main. It names the MERGE this handover reflects, and a merge that has happened is on main -- so a SHA from this branch's own history is wrong even while it passes the check above, and a squash then deletes it and turns main red. Name the merge, not the commit that carries the edit.]
    |   ok   probe  [a measurement]
    |   ok   the nightly lane keeps a check's detail when the check PASSES
    |   ok   the nightly A4 check lets an in-flight CancelledError propagate past a failed recovery
    |   FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    |   ok   a3:roster fails when the registered ids are not collect()'s set
    |   ok   a3:orjson serialises through Home Assistant's json_bytes
    |   ok   a3:orjson  [0 failed HA json_bytes]
    |   FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    |   ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    |   ok   a3:orjson  [0 failed HA json_bytes]
    |   ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    |   FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    |   ok   a3:finite  [0 non-finite]
    |   ok   a3:finite fails a non-finite attribute and passes a finite one
    |   ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    |   FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    |   ok   a3:device_class_state_class  [0 forbidden pair(s)]
    |   ok   a3:device_class_state_class fails a pair the HA table forbids
    |   ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    |   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    |   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    |   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    |   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    |   ok   a3:no_constructor_defaults fails an empty sweep
    |   ok   a3:no_constructor_defaults passes unavailable records
    |   ok   a3:no_constructor_defaults fails available indoor at the constructor default
    |   FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    |   ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    |   ok   a4:failed  [last_update_success=False]
    |   FAIL a4:failed  [last_update_success=True]
    |   ok   a4:failed fails when last_update_success stayed True
    |   ok   a4:unavailable  [2 unavailable]
    |   FAIL a4:unavailable  [0 still published: []]
    |   FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   ok   a4:unavailable fails an empty sweep and a leftover available state
    |   ok   a4:buttons  [1 button(s) unavailable]
    |   FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    |   FAIL a4:buttons  [no button entity in the enabled roster]
    |   ok   a4:buttons fails a clickable button and a roster with no button
    |   ok   a4:no_stale  [2 pre-break value(s) gone]
    |   FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   FAIL a4:no_stale  [no available value before the break]
    |   ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    |   ok   a4:recovered  [recovered 2 after last_update_success=True]
    |   FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    |   ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    |   ok   and passing A4 checks still keep their detail
    |   ok   the nightly demands A10 privacy checks by name
    |   FAIL a10:no_credential  [token(s) in payload: secret-token]
    |   ok   a10:no_credential fails a payload that still carries the token
    |   FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    |   ok   a10:no_precise_location fails a coordinate beyond two decimals
    |   ok   and a passing A10 check still keeps its detail
    |   ok   A5/A8/A9 named escapes are unique E-identifiers
    |   FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    |   ok   a5:pages_ok  [39 step(s) save-or-menu]
    |   FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    |   ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    |   ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    |   ok   option_resubmit posts the sectioned shape the comfort schema validates
    |   FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    |   ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    |   FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    |   ok   a5:byte_unchanged names the keys that moved, in all three directions
    |   ok   the probe marker is emitted as a log record, not appended to the log file
    |   ok   a5:service_examples  [10 example(s) accepted]
    |   FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    |   ok   a5:service_examples fails a rejected example and passes the registered catalog
    |   ok   a5:service_bounds  [98 bound(s) accepted]
    |   FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    |   ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    |   ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    |   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'run_optimization__dup', 'set_thermal_parameters__dup']; missing=[]]
    |   ok   a8:register_once fails a doubled catalog and passes the yaml set
    |   ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    |   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    |   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    |   ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    |   ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    |   FAIL a8:already_configured  [duplicate setup aborted as None]
    |   ok   a8:already_configured fails a missing abort and passes already_configured
    |   ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    |   ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    |   FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    |   ok   a9:reload_loaded fails a short or not-loaded series
    |   ok   a9:roster_unchanged  [1 id(s) unchanged]
    |   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    |   ok   a9:roster_unchanged fails a grown roster
    |   ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    |   ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    |   ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    |   ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    | Task was destroyed but it is pending!
    | task: <Task pending name='Task-2399' coro=<_a9_never() done, defined at tests/entities.py:23015> wait_for=<Future pending cb=[Task.task_wakeup()]>>
    | Task was destroyed but it is pending!
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
    |   ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    |   ok   a9:roster_unchanged  [1 id(s) unchanged]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    |   ok   A9's growth ceiling is the first sample, not a hard zero
    |   ok   and passing A5/A8/A9 checks still keep their detail
    |   FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    |   ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    |   ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    |   ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    |   ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    |   ..   hb:positive_control| stall >= 204 ms; loop thread:
    |   ..   hb:positive_control|   File "tests/entities.py", line 23283, in <module>
    |   FAIL hb:positive_control  [a 600 ms spin read as 766.1 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ..   hb:positive_control| stall >= 205 ms; loop thread:
    |   ..   hb:positive_control|   File "tests/entities.py", line 23289, in <module>
    |   ..   hb:positive_control|   File "tests/entities.py", line 23274, in _hb_spy_run
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    |   ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    |   ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    |   FAIL a6:list  [raised=True applied=False]
    |   FAIL a6:list  [raised=False applied=True]
    |   ok   a6:loaded  [entry loaded after corrupt stores]
    |   FAIL a6:loaded  [entry down after corrupt stores]
    |   ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    |   ok   A6 stages four corrupt stores, not a carried anecdote
    |   ok   a11:invalid  [service raised]
    |   FAIL a11:invalid  [service no-op]
    |   ok   a11:invalid fails a silent no-op and passes a raise
    |   ok   a12:migrates  [after=7 expected=7]
    |   FAIL a12:migrates  [after=1 expected=7]
    |   ok   a12:migrates fails an unstamped older version and passes the current stamp
    |   ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    |   ok   a13:currency  [coordinator='EUR' instance='EUR']
    |   FAIL a13:currency  [coordinator='SEK' instance='EUR']
    |   ok   a13:currency fails a hardcoded SEK on an EUR instance
    |   ok   A13's instance currency is not the SEK fallback
    |   ok   write_corrupt_stores emits one HA store file per A6 case
    |   FAIL the template arm turns the acceptance red on a template that fails its own contract (and the real template keeps it green)  [a template missing `## Forward-carry` -> acceptance rc=1 (must be 1); the real template -> rc=1 (must be 0). Without the arm's refusal the acceptance concluded success over a template that fails the contract it states, which is #1195 (D11-05)]
    |   ok   `policy-docs` restores its graders from the base commit before it grades
    |   ok   the release lane's grant is the owner-approved attestation grant and nothing more
    |   ok   release.yml attests both the tag's tree and the integration ZIP with SHA-pinned actions and stages the ZIP's Sigstore bundle before publishing
    |   FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1149 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    |   ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    |   ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    |   ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost
    |   FAIL R12 N-log-flood barrier owners: every latched log call in the package, through any function relaying its owner, names an owner that outlives the cycle  [refused [('price_model.py', 'series_error', 'prices_from_entity_state', '<missing>')]; carriers ['_entity_price_check', '_keep_plausible_rows', '_resolve_entity_price', 'apply_price_adjustments', 'async_call_held', 'entry_live_scenario_state', 'grid_view_bundle', 'log_held', 'pending_scenario_field', 'persist_record', 'prices_from_entity_attributes', 'prices_from_entity_state', 'prices_from_tibber_payload', 'pull_prices', 'read_forecast', 'resolve_live_price', 'save_held']; planted [('planted.py', 'bare', 'rows', '<missing>'), ('planted.py', 'none', 'log_held', 'None'), ('planted.py', 'positional', 'relay', 'None'), ('planted.py', 'defaulted', 'by_entry', '<missing>'), ('planted.py', 'maybe', 'rows', 'self if r else None'), ('planted.py', 'fresh', 'rows', 'object()'), ('planted.py', 'rows')]]
    |   ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
    |   ok   the record job's three modes are all found, so the wiring check below reads something
    |   ok   every record-job invocation of --record, --stats and --sunset passes the same --window-cache file
    |   FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [seam: tests/features_actuation.py holds span 'R12-SEAM-modes-F: what is written and published reads the band in force at its time', whose home is tests/features_model.py; seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py]
    |   ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
    |   ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
    |   ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
    |   FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:10215 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:65 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:105 binds _ds_split, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/featur]
    |   ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
    |   FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py", 'copy: tests/features_plan.py:10220 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ["seam: tests/features_plan.py holds span 'scenario_savings: cutoffs, spreading and backfill gates (#4700)', whose home is tests/features_surface.py"]]
    |   ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
    |   ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a helper written differently stays the script's own when an inner scope shadows it
    |   ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
    |   FAIL R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=330 live=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners']]
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone']]
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "guard-missing: accuracy.py::heat_loss_refit decides on no 'settled'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'admitted('", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_cop_fold_blocked'", "guard-missing: defrost.py::DefrostDerate.observe decides on no 'delivered_ratio <= 0'", "guard-missing: draw_range.py::_fold_window decides on no 'not ceiling_frozen'", "guard-missing: draw_range.py::_fold_window decides on no 'takes_ceiling'", "guard-missing: draw_range.py::_fold_window decides on no 'not sweep and idle'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'unplanned_charge_rise_k'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'a.observed'"] sneak=['store: .async_persist( writes outside the async_save sink arm', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "unguarded-fold: planted.py::sneak reads the meter or its split and calls ['defrost.py::DefrostDerate.observe']"] reroute=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'route-missing: coordinator.py::_interval_measured_heat_kw never reaches coordinator.py::_planned_split'] seedless=['seed: heat_energy.py::HeatEnergyMeter.attribution not defined', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: heat_energy.py::HeatEnergyMeter.attributed']]
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
== tests/entities.py, head (worktree rerun): last 40 lines ==
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   FAIL R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=330 live=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners']]
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone']]
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "guard-missing: accuracy.py::heat_loss_refit decides on no 'settled'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'admitted('", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_cop_fold_blocked'", "guard-missing: defrost.py::DefrostDerate.observe decides on no 'delivered_ratio <= 0'", "guard-missing: draw_range.py::_fold_window decides on no 'not ceiling_frozen'", "guard-missing: draw_range.py::_fold_window decides on no 'takes_ceiling'", "guard-missing: draw_range.py::_fold_window decides on no 'not sweep and idle'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'unplanned_charge_rise_k'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'a.observed'"] sneak=['store: .async_persist( writes outside the async_save sink arm', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', "unguarded-fold: planted.py::sneak reads the meter or its split and calls ['defrost.py::DefrostDerate.observe']"] reroute=['unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'route-missing: coordinator.py::_interval_measured_heat_kw never reaches coordinator.py::_planned_split'] seedless=['seed: heat_energy.py::HeatEnergyMeter.attribution not defined', 'unlisted: coordinator.py::HeatPumpOptimizerCoordinator._load_scalar_learners', 'unlisted: heat_energy.py::HeatEnergyMeter.attributed']]
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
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
    | 12 of 3352 ENTITY CHECKS FAILED
