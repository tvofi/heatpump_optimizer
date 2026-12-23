head=0d9819c0206757b6561388f8e7946adba78b0258
target=0d9819c0206757b6561388f8e7946adba78b0258
main=352b31b694022c01ad6bd86f11ead7f905a88638
merged-tree=19f34f8625d992ab7d8e9748ae00273865789a4f
run.sh rc=1 MODE: SCOPED -- 41 script(s) run, 3 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

owed-reds (print only) rc=0:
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

NOTES (this seat)
- The one failed gate script is tests/class_ratchet.py: `FAIL N-stale-step-actuation: seams=31 above its recorded 30 (#3764): a new seam of the class; close it, or name why it is not one`
- Re-run alone on the merged tree: rerun rc=1. At the unmerged HEAD: head rc=1, same FAIL line. Null control, origin/main at 352b31b69402: main rc=0. So the red is the pull request's own, not the merge's or the environment's.
- N-stale-step-actuation seams, main (<) against merged (>), line numbers removed:
```
> SEAM N-stale-step-actuation custom_components/heatpump_optimizer/coordinator.py	_freq_view	step_keyed=0
```
- Every other FAIL line listed under the gate is printed by a script whose own exit was 0 (the gate names one failed script).
- The gate and the self-tests ran side by side in two worktrees of the same merge commit, because some self-tests write into their checkout. tests/stress.py ran after the self-tests had finished, and passed.
- A container restart killed the first attempt of both at about 05:28 UTC; both were re-run whole, and only the second attempt is reported. wall_s includes the lost attempt.
- self-test replay: launch first, one RUNNER_TEMP, 85 selected steps, then unread; regret-oracle's PY was left empty, so it ran on the seat's python3.
- The METER line's model field is withheld: this seat's session rules bar a model id from anything pushed.

class_ratchet section of the gate log, last 25 lines:
```
CONTROL N-solve-recompute perturb --perturb: seams=1 (want 1)
CONTROL N-stale-step-actuation null --null: seams=0 (want 0)
CONTROL N-stale-step-actuation perturb --perturb: seams=1 (want 1)
CONTROL N-staleness null --null: flagged=0 (want 0)
CONTROL N-staleness perturb --perturb: flagged=1 (want 1)
CONTROL N-step-grid null --null --no-card: seams_total=0 (want 0)
CONTROL N-step-grid perturb --perturb --no-card: seams_total=4 (want 4)
CONTROL N-swallowed-failure null --null: seams_not_carried_not_narrow_parse=0 (want 0)
CONTROL N-swallowed-failure perturb --perturb: seams_not_carried_not_narrow_parse=55 (want 55)
CONTROL N-uncleared-issue null --null: seams=0 (want 0)
CONTROL N-uncleared-issue perturb --perturb: seams=12 (want 12)
CONTROL P1 null --null: seams_flagged=0 (want 0)
CONTROL P1 perturb --perturb num-flag: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb bool-number: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb dyn-timedelta: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb opt-float: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb window: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb feed-instant: seams_flagged=1 (want 1)
CONTROL P1 perturb --perturb store-leaf: seams_flagged=1 (want 1)
CONTROL P11 null --null: flagged=0 (want 0)
CONTROL P11 perturb --perturb: flagged=1 (want 1)
RESULT classes=14 controls_run=11 void=2 failed=1
>>> ENDED BEFORE ITS SUMMARY: python3 tests/class_ratchet.py (exit 1; last line reached: RESULT classes=14 controls_run=11 void=2 failed=1)

########## python3 tests/layout.py ##########
```

## gate FAIL lines
13559:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
13563:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
13567:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13571:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13575:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13576:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13577:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
13578:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13592:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13593:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13594:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13595:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13598:  FAIL a4:failed  [last_update_success=True]
13601:  FAIL a4:unavailable  [0 still published: []]
13602:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13605:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13606:  FAIL a4:buttons  [no button entity in the enabled roster]
13609:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13610:  FAIL a4:no_stale  [no available value before the break]
13613:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13614:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13622:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13624:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13634:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
13636:  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
13644:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
13646:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
13650:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
13653:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
13656:  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'clear_manual_plan__dup', 'factory_reset__dup']; missing=[]]
13659:  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
13660:  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
13663:  FAIL a8:already_configured  [duplicate setup aborted as None]
13676:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
13679:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
13682:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
13691:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13694:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13697:  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
13712:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13713:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
13715:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
13716:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13718:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
13721:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
13722:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13723:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13724:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13727:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
13728:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
13876:  FAIL hb:positive_control  [a 600 ms spin read as 753.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13913:  FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13935:  FAIL a6:list  [raised=True applied=False]
13936:  FAIL a6:list  [raised=False applied=True]
13938:  FAIL a6:loaded  [entry down after corrupt stores]
13942:  FAIL a11:invalid  [service no-op]
13945:  FAIL a12:migrates  [after=1 expected=7]
13949:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
19508:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
19509:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
19510:  FAIL a16:debug_inline  [TypeError('not serializable')]
19511:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
19513:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
19514:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
19517:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
20132:FAIL N-stale-step-actuation: seams=31 above its recorded 30 (#3764): a new seam of the class; close it, or name why it is not one
## gate last 60 lines

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 352b31b694022c01ad6bd86f11ead7f905a88638
       8s  python3 tests/closure.py selftest
    1182s  python3 tests/features.py
     856s  python3 tests/features_plan.py
      58s  python3 tests/features_surface.py
      39s  python3 tests/features_inputs.py
      28s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1320s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     285s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      37s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
     166s  python3 tests/cycle_lane.py
      32s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     159s  python3 tests/finite_boundary.py
      74s  python3 tests/class_ratchet.py
       9s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     229s  python3 tests/env_drift.py --all 352b31b694022c01ad6bd86f11ead7f905a88638
      86s  python3 tests/arch_score_head.py
      51s  python3 tests/validate.py
      69s  python3 tests/edge.py
     101s  python3 tests/backtest.py
     284s  python3 tests/boost_drift_replay.py
     266s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     187s  node tests/card.mjs
       7s  node tests/card_drift.mjs 352b31b694022c01ad6bd86f11ead7f905a88638
     817s  python3 tests/stress.py
     195s  python3 tests/harness_headers.py
    5353s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=181 output_tokens=44930 cache_creation_input_tokens=167836 cache_read_input_tokens=6325342 turns=93
METER started=2026-12-23T05:08:21Z finished=2026-12-23T07:02:00Z wall_s=6819 logs_bytes=3208132 model=withheld
