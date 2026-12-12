head=3576a09334635f82c076698e7246c9ea6204d696
target=HEAD
main=c38f80355b16d7eed3fde351f2dcd49ead5e5519
merged-tree=f40f51f7644122d10ac1417dac58d2ab17edad08
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=1 first pass (corrected pass rc=0, all 84 steps; see NOTES) 84 scripts: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall finder-overlap owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the figure-check pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=1 brief_lint rc=0 (policy_lint rc=1 is the first run, an environment failure: it overlapped the background tag fetch, which finished 19:02:06 UTC; rerun rc=0 with 0 ERROR)
VERDICT: FAIL

NOTES
1. run.sh: rc=0. Its log holds 61 lines beginning FAIL; read as the lanes' own mutant-detection output; I did not check each line individually, and every lane they sit in then printed PASSED (e.g. "ALL 112 HARNESS HEADER CHECKS PASSED"):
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
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'comfort', 'hot_water', 'tuning'] extra=[] not-save-or-menu=['learning:raise']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['debug_collect__dup', 'run_optimization__dup', 'set_thermal_parameters__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan']]
  FAIL a8:deregister  [17 registered after unload; catalog 16; extra=['leftover']; missing=[]]
  FAIL a8:already_configured  [duplicate setup aborted as None]
  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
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
  FAIL hb:positive_control  [a 600 ms spin read as 742.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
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
2. policy_lint first run rc=1 (environment, not the tree): its log shows `fatal: Not a valid object name <tag>` for the citation tags, so the tag-SHA citations reported missing. The background `git fetch --unshallow --tags` was still running until 19:02:06 UTC, and this run started inside that window. Rerun after the fetch: `node tools/policy/policy_lint.mjs` rc=0, 0 ERROR. policy-lint-mutants (selftest) first run rc=1 for the same reason ("the entry point exited 1 on the corpus as it stands"); rerun rc=0 in 196 s.
3. selftests first pass: 6 steps rc=1 caused by this seat's runner, not the tree: it did not stage $RUNNER_TEMP/selftest-scope.txt, which the `launch` step reads, so the five background self-tests (prepr, open-pr, pr-args, beatd, update-pr) were never started and their waiters failed. Corrected pass with the staged scope file: launch rc=0, prepr rc=0 (961 s), open-pr rc=0, pr-args rc=0, beatd rc=0, update-pr rc=0 (305 s), unread rc=0. Together with the policy-lint-mutants rerun, all {len(ids)} steps have rc=0 in the corrected passes.
4. structure rc=0 ("STRUCTURE RATCHET PASSED" in run.log is not the source; tests/structure.py exited 0). merge_train.py owed-reds rc=0 (printed for the record, see owed.log).

--- last 60 lines of policy_lint.log (rc=1, first run) ---
fatal: Not a valid object name audit-round2-evidence
fatal: not a tree object
fatal: Not a valid object name d5d8c4a
fatal: Not a valid object name 757e164
fatal: Not a valid object name c398fc84
fatal: Not a valid object name 8542e51
fatal: Not a valid object name 291ae76
fatal: Not a valid object name 32f309f
fatal: Not a valid object name 613bff1b
  skip     required-contexts     ruleset 23698884 field `bypass_actors` is absent from the live read (this token cannot see it); it is UNCHECKED this run, not confirmed

tools/audit/README.md
  ERROR   [citations] tools/audit/README.md:292: path `wave-1b-groups.json`: not in the tree, and no tag SHA is cited alongside it
  ERROR   [citations] tools/audit/README.md:293: path `wave-2-groups.json`: not in the tree, and no tag SHA is cited alongside it
  ERROR   [citations] tools/audit/README.md:293: path `wave-3-groups.json`: not in the tree, and no tag SHA is cited alongside it
  ERROR   [citations] tools/audit/README.md:293: path `web-phase0.js`: not in the tree, and no tag SHA is cited alongside it
  ERROR   [citations] tools/audit/README.md:294: path `triage-quiet-judges.json`: not in the tree, and no tag SHA is cited alongside it
  ERROR   [citations] tools/audit/README.md:299: path `round2/HARNESSES.md`: not in the tree, and no tag SHA is cited alongside it

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 6 error(s) across 58 policy file(s)

FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/

--- last 60 lines of selftest.log (rc=1, first pass) ---
[body-patch] rc=0 34s
[regret-oracle] rc=0 36s
[self-tests-outside-seat] rc=0 422s
[cloud-dispatcher] rc=0 13s
[cloud-relay] rc=0 229s
[obligations-ledger] rc=0 4s
[post-merge-record-line] rc=0 0s
[post-merge-bookkeeping] rc=0 3s
[roster-queue-runner] rc=0 3s
[topic-grammar] rc=0 0s
[mutant-driver] rc=0 37s
[handover-prompt] rc=0 0s
[pr-merger] rc=0 23s
[moved-path-reader] rc=0 0s
[plan-page] rc=0 1s
[open-driver] rc=0 2s
[ref-pruner] rc=0 2s
[round-closeout] rc=0 1s
[record-row-generator] rc=0 1s
[review-packet] rc=0 5s
[review-carry] rc=0 3s
[roster-editor] rc=0 29s
[roster-library] rc=0 4s
[roster-sync-reconciler] rc=0 2s
[seat-venv-recipe] rc=0 1s
[gh-call-log-shim] rc=0 9s
[state-doc-writer] rc=0 14s
[outside-contract] rc=0 4s
[tick-loop] rc=0 120s
[selftest-absorb] rc=0 4s
[hooks-setup] rc=0 166s
[throwaway-git-helper] rc=0 1s
[merge-train] rc=0 79s
[carry-check-and-the] rc=0 1s
[figure-check] rc=0 0s
[pin-rule] rc=0 0s
[ci-prelude] rc=0 0s
[ci-shards] rc=0 1s
[gantt-and-verdict-audit] rc=0 30s
[survivor-list] rc=0 0s
[ci-probe-instrument] rc=0 3s
[ci-predictor] rc=0 108s
[prepr] rc=1 0s
 /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/tmplfb1g720.sh: line 1: /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/bg/lib.sh: No such file or directory

[open-pr] rc=1 0s
 /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/tmpn1ej01m1.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/bg/lib.sh: No such file or directory

[pr-args] rc=1 0s
 /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/tmpkogw376y.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/bg/lib.sh: No such file or directory

[beatd] rc=1 0s
 /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/tmp59n9ewcb.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/bg/lib.sh: No such file or directory

[update-pr] rc=1 0s
 /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/tmpb8hhlne0.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/ea2aaf46-a0ec-54ac-ac48-8d78be27e108/scratchpad/ci4251/rt/bg/lib.sh: No such file or directory

[selftest-scope] rc=0 15s
[selftest-scope-mutants] rc=0 44s
SELFTESTS_RC 1
METER started=2026-12-12T18:57:53Z finished=2026-12-12T20:04:29Z wall_s=3996 logs_bytes=1850330 model=withheld-per-session-policy
