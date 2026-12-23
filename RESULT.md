head=737178297131261524cbab59dab8ccee152af554
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=68fef4ebb0f520b0d66747a30846b4919c827e7a
run.sh rc=1 MODE: SCOPED -- 4 script(s) run, 40 scoped out.
selftests rc=1 launch=0 policy-lint-mutants=0 fragment-check=0 probe-bridge=0 round-metrics=1 owner-only-launcher=0 owner-only-channel=0 field-coverage=0 push-script-decisions=0 app-push=0 app-approval=0 merge-main-bot=0 dependency-graph-census=0 verdict-bus=0 budget-raise-gate=0 codeql-leg-scope=0 temp-or-machine-path=0 bare-array-expansion=0 push-names-the-host=0 orchestrator-tick=0 selftest-wiring=0 review-strength-enumerator=0 critical-path-and-flow=0 body-patch=0 regret-oracle=0 self-tests-outside-seat=0 cloud-dispatcher=0 cloud-relay=0 record-row-generator=0 review-packet=0 roster-library=0 seat-venv-recipe=0 gh-call-log-shim=0 cloud-setup-profile=0 outside-contract=0 tick-loop=0 beat-job-rows=0 selftest-absorb=0 hooks-setup=0 agy-local-ports=0 throwaway-git-helper=0 merge-train=0 pin-rule=0 ci-shards=0 ci-probe-instrument=0 ci-predictor=0 prepr=0 open-pr=0 pr-args=0 beatd=0 update-pr=0 selftest-scope=0 selftest-scope-mutants=0 unread=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Reading the reds

The verdict is FAIL because two first-run rcs are nonzero. Every rc above is the first complete run's.

1. `run.sh`: one script failed, `tests/harness_headers.py`, on one of its 112 checks: `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` cost 287.5 CPU-s against 240 s (50% of its 480 s bound). The self-tests ran on the same 4-CPU box at the time.
   - Re-run alone under the gate lease, merged tree: rc=1 again, same single check, 255.6 CPU-s.
   - The harness run directly, alone, once per tree: main 177.0 CPU-s, merged 186.5 CPU-s, both under 240.
   - Not run: `harness_headers.py` on plain main, so whether it is red there on this box is unmeasured.
   - Merged differs from main in four files only: dev/programme/delivery/4844.md, tests/requirements-typing.txt, tools/audit/prepare_baseline.sh, tools/audit/seat/cloud-setup.sh.
   - Inference: this box's CPU cost, not the diff.
2. Self-test `round-metrics`: one surviving mutant, `plan incremental`. Repeated once on the merged tree: rc=0. Once on plain main: rc=0. Neither round_metrics.py nor its self-test names a changed code file. Inference: intermittent; the cause was not found.

## How it was run

- GOLDEN_REF was `git merge-base origin/main HEAD` evaluated in the merged worktree, which is main's tip.
- The gate, the self-tests and the static checks each had their own worktree of the same merge commit, as CI's separate jobs do. The gate and the self-tests overlapped in time.
- `brief_lint` was first killed by this seat's own 220 s cap (rc 124); the rc above is the complete, uncapped re-run.
- `tests/stress.py` was scoped out by the gate and did not run.
- The scratch directory's path is shortened to $SCRATCH in the logs below.
- The METER line's model field is withheld: this session's configuration forbids a model identifier in anything pushed.

## run.sh FAIL lines
```
  [08:34:06] FAILED /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py (328s)
  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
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
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'assign_entity__dup', 'factory_reset__dup']; missing=[]]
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
  FAIL hb:positive_control  [a 600 ms spin read as 722.9 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 604.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  FAIL a6:loaded  [entry down after corrupt stores]
  FAIL a11:invalid  [service no-op]
  FAIL a12:migrates  [after=1 expected=7]
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
  ok   a red script whose output has no FAIL line still names its reason
  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=287.5s against 240s (50% of its 480s bound)]
1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
1 TEST SCRIPT(S) FAILED
```

## run.sh, last 60 lines
```
       1s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
       6s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1719s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      29s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       7s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       5s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     281s  node tests/card.mjs
     328s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    2092s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/class_ratchet.py   did NOT run -- no changed file is in its measured closure (closure: 740 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/doc_claims.py      did NOT run -- no changed file is in its measured closure (closure: 349 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 173 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/harness_headers.py ran anyway -- run_always, so no scope skips it
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
```

## self-test round-metrics rc=1, last 60 lines
```
ok   plan history: a round with no state ref keeps its cached history
ok   producer: groups.json carries each roster group's kind, resume.stage and round
ok   producer: plans.json caches rounds N-1 and N from their state refs
ok   report --round: a set ceiling is read from objective.json's value
ok   report --round: a null ceiling is undecided
ok   unexamined: the baselines are origin/main's, not the checkout's
ok   plan history: a register first added on a branch is no register
ok   mutant killed: rank index (by 'rank: nearest rank')
ok   mutant killed: lead latest per group (by 'lead_time: the latest merge')
ok   mutant killed: lead unknowable kept (by 'lead_time: the latest merge')
ok   mutant killed: lead class filter (by 'lead_time: each class')
ok   mutant killed: green concluded (by 'product_green: concluded runs')
ok   mutant killed: green gate (by 'product_green: a run failing outside')
ok   mutant killed: green partial ledger (by 'product_green: a concluded run with no job listing')
ok   mutant killed: gate latest attempt (by 'product_green: concluded runs')
ok   mutant killed: restore window (by 'restore: a spell closed before')
ok   mutant killed: restore start kept (by 'restore: median')
ok   mutant killed: runner attempt (by 'runner_s: a run whose listing is of an older')
ok   mutant killed: runner window (by 'runner_s: job seconds')
ok   mutant killed: tokens class (by 'tokens: a seat class')
ok   mutant killed: tokens production (by 'tokens: the ledger')
ok   mutant killed: roster first add (by 'roster clock: a group's entry')
ok   mutant killed: roster incremental (by 'roster clock: an incremental')
ok   mutant killed: group part suffix (by 'group_of:')
ok   mutant killed: group by pr (by 'merges: classes')
ok   mutant killed: merge cached class (by 'merges: a cached class')
ok   mutant killed: producer main filter (by 'producer: main push runs')
ok   mutant killed: producer narrow runs.json (by 'producer: a runs.json row holds exactly')
ok   mutant killed: producer first pull request (by 'producer: ci_runs.json keeps')
ok   mutant killed: producer cache (by 'producer: a listing cached')
ok   mutant killed: window open (by 'window: a closed round')
ok   mutant killed: week span (by 'weeks:')
ok   mutant killed: slip later only (by 'closure_slip: later moves only')
ok   mutant killed: slip register (by 'closure_slip: later moves only')
ok   mutant killed: slip window (by 'closure_slip: the window cuts')
ok   mutant killed: slip blank page (by 'closure_slip: later moves only')
ok   mutant killed: slip two pages (by 'closure_slip: one page')
ok   mutant killed: slip daily cadence (by 'closure_slip: read at a fixed daily cadence')
ok   mutant killed: slip net daily (by 'closure_slip: the net move is over the daily samples')
ok   mutant killed: ceiling value key (by 'report --round: a null ceiling')
ok   mutant killed: produce prior round (by 'producer: plans.json')
ok   mutant killed: groups json round (by 'producer: groups.json')
ok   mutant killed: groups json stage (by 'producer: groups.json')
ok   mutant killed: groups json kind (by 'producer: groups.json')
ok   mutant killed: groups json write (by 'producer: groups.json')
ok   mutant killed: plans json write (by 'producer: plans.json')
ok   mutant killed: baselines ref (by 'unexamined: the baselines are origin/main's')
ok   mutant killed: register ref (by 'plan history: a register first added on a branch')
ok   mutant killed: slip ceiling (by 'closure_slip: later moves only')
ok   mutant killed: slip closed round (by 'closure_slip: a closed round')
ok   mutant killed: slip deferred round (by 'closure_slip: later moves only')
ok   mutant killed: unexamined ancestry (by 'unexamined: production merges')
ok   mutant killed: unexamined production (by 'unexamined: production merges')
ok   mutant killed: unexamined partial (by 'unexamined: a baseline that resolves')
ok   mutant killed: unexamined none (by 'unexamined: a round with no baseline')
ok   mutant killed: unexamined kind (by 'unexamined: production merges')
ok   mutant killed: plan register first add (by 'plan history: one forecast')
FAIL mutant killed: plan incremental (by 'plan history: an incremental')
ok   mutant killed: plan cache on a gone ref (by 'plan history: a round with no state ref')
round_metrics self-test: FAIL mutant plan incremental
```

## merge_train.py owed-reds (for the record)
```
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
```

TOKENS input_tokens=93 output_tokens=38495 cache_creation_input_tokens=187559 cache_read_input_tokens=3632008 turns=48
METER started=2026-12-23T07:55:33Z finished=2026-12-23T08:55:08Z wall_s=3575 logs_bytes=1363712 model=withheld
