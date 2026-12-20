head=accff2e5426841c6c29f3bf4c0530cd3ea026a64
target=HEAD (merged 72d86c0282, origin/main merged into PR head)
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=d77448d26210038aeee17336ed503d9000c55614
run.sh rc=1   MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 83 of 134 gated steps selected (driver: RAN 86 SELECTED 83 FAILED []): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Failing script (run.sh)
tests/doc_claims.py FAILED in the gate lane (run.log line 173). Re-run alone: rc=1 (doc_claims_alone.log).
Stress: tests/stress.py passed in the gate (559s); not re-run (the failing script is not stress.py).
Failing check: 'no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)'
  REFUSE tests/features_model.py: long units 0 -> 1; new: "The window is a day of 15-minute cycles, 96 samples: 96 at ..."
  REFUSE scope total: long units 2255 -> 2256

## Last 60 lines of run.log
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 93a8170c3dcef67257f9d7cf7b89527f67badcf8
       7s  python3 tests/closure.py selftest
    1127s  python3 tests/features.py
     647s  python3 tests/features_plan.py
      52s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1053s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     185s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      28s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      52s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      95s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     507s  python3 tests/env_drift.py --all 93a8170c3dcef67257f9d7cf7b89527f67badcf8
      75s  python3 tests/arch_score_head.py
     111s  python3 tests/validate.py
     130s  python3 tests/edge.py
     103s  python3 tests/backtest.py
     293s  python3 tests/boost_drift_replay.py
     260s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     133s  node tests/card.mjs
       5s  node tests/card_drift.mjs 93a8170c3dcef67257f9d7cf7b89527f67badcf8
     559s  python3 tests/stress.py
     139s  python3 tests/harness_headers.py
    4094s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## doc_claims.py alone: failing block (doc_claims_alone.log)
561-  ok   every entry of ADR-002's glue-reached set still needs Home Assistant (a cleared entry leaves the set)
562-  RESULT base=93a8170c3dce files=241 long_units_base=2255 long_units_head=2256
563-  ok   comment ratchet self-test (40-word rule, per-file and total compares, --text-only arms)
564:  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/features_model.py: long units 0 -> 1; new: "The window is a day of 15-minute cycles, 96 samples: 96 at ..."; REFUSE scope total: long units 2255 -> 2256]

## structure.py full output
########## counting-rule self-check ##########
  ok   84 counting rules hold
########## classes over 300 LOC (evidence; max_class_loc is the row) ##########
  custom_components/heatpump_optimizer/coordinator.py:3612-11054  7443 LOC  244 methods  HeatPumpOptimizerCoordinator
  custom_components/heatpump_optimizer/optimizer.py:3710-6881  3172 LOC  56 methods  HeatPumpOptimizer
  custom_components/heatpump_optimizer/dhw_planner.py:389-2194  1806 LOC  23 methods  DhwPlanner
  custom_components/heatpump_optimizer/thermal_model.py:3188-4873  1686 LOC  37 methods  ThermalModel
  custom_components/heatpump_optimizer/sysid.py:1787-2799  1013 LOC  19 methods  SystemIdentification
  custom_components/heatpump_optimizer/thermal_model.py:199-1170  972 LOC  40 methods  ThermalParameters
  custom_components/heatpump_optimizer/config_flow.py:2684-3364  681 LOC  26 methods  HeatPumpOptimizerConfigFlow
  custom_components/heatpump_optimizer/legionella.py:167-821  655 LOC  24 methods  LegionellaGuard
  custom_components/heatpump_optimizer/config_flow.py:3383-4021  639 LOC  31 methods  HeatPumpOptimizerOptionsFlow
  custom_components/heatpump_optimizer/defrost.py:209-661  453 LOC  12 methods  DefrostDerate
  custom_components/heatpump_optimizer/dhw_learning.py:367-781  415 LOC  17 methods  DhwProfileLearner
  custom_components/heatpump_optimizer/accuracy.py:171-545  375 LOC  20 methods  AccuracyTracker
  custom_components/heatpump_optimizer/tariff.py:200-516  317 LOC  10 methods  PeakTracker
  custom_components/heatpump_optimizer/external_heat.py:303-616  314 LOC  13 methods  ExternalHeatDetector
  custom_components/heatpump_optimizer/entry_config.py:137-446  310 LOC  7 methods  EntryConfig
  custom_components/heatpump_optimizer/draw_range.py:437-745  309 LOC  21 methods  DrawRange
  class_excess_loc = 16440 (every class's span past 300, summed; the coordinator's 680 helper lines count in its span)

########## monster methods: top 10 of 13 over 150 LOC ##########
  custom_components/heatpump_optimizer/sysid.py:2268-2628  361 LOC  identify
  custom_components/heatpump_optimizer/optimizer.py:4665-4999  335 LOC  optimize
  custom_components/heatpump_optimizer/dhw_planner.py:984-1313  330 LOC  _build_dhw_requirements
  custom_components/heatpump_optimizer/thermal_model.py:4417-4666  250 LOC  simulate_trajectory_batch
  custom_components/heatpump_optimizer/optimizer.py:5951-6195  245 LOC  _optimize_with_dhw
  custom_components/heatpump_optimizer/coordinator.py:6542-6753  212 LOC  _update_current_state
  custom_components/heatpump_optimizer/dhw_planner.py:1333-1527  195 LOC  _plan_dhw_min_cost
  custom_components/heatpump_optimizer/dhw_planner.py:1620-1799  180 LOC  _repair_dhw_floor
  custom_components/heatpump_optimizer/thermal_model.py:3830-4004  175 LOC  _simulate_step_two_zone
  custom_components/heatpump_optimizer/battery.py:219-392  174 LOC  build
  max_method_loc = 361 (the worst one, budgeted; a count over a threshold stops pricing growth)

########## worst 5 cyclomatic (of 25 over 15) ##########
  custom_components/heatpump_optimizer/sysid.py:2268  cc=44  identify
  custom_components/heatpump_optimizer/thermal_model.py:4417  cc=40  simulate_trajectory_batch
  custom_components/heatpump_optimizer/optimizer.py:4665  cc=40  optimize
  custom_components/heatpump_optimizer/coordinator.py:6542  cc=34  _update_current_state
  custom_components/heatpump_optimizer/optimizer.py:6771  cc=31  get_current_action
  max_cc = 44 (the worst one, budgeted; sum_cc is refused -- see the module docstring)

########## .const fan-out (distinct names read per module, either spelling) ##########
  custom_components/heatpump_optimizer/config_flow.py: 492  > 50
  custom_components/heatpump_optimizer/entry_config.py: 192  > 50
  custom_components/heatpump_optimizer/thermal_model.py: 146  > 50
  custom_components/heatpump_optimizer/coordinator.py: 98  > 50
  custom_components/heatpump_optimizer/services.py: 50
  custom_components/heatpump_optimizer/setup_slots.py: 42
  custom_components/heatpump_optimizer/room_source.py: 32
  custom_components/heatpump_optimizer/comfort_band.py: 29
  custom_components/heatpump_optimizer/topology.py: 26
  custom_components/heatpump_optimizer/inputs.py: 22
  custom_components/heatpump_optimizer/quick_setup.py: 22
  custom_components/heatpump_optimizer/store.py: 21
  custom_components/heatpump_optimizer/assistant.py: 20
  custom_components/heatpump_optimizer/modbus_prefill.py: 20
  custom_components/heatpump_optimizer/flow_meter.py: 17
  custom_components/heatpump_optimizer/process_plant.py: 17
  custom_components/heatpump_optimizer/pump_arbiter.py: 17
  custom_components/heatpump_optimizer/grid_fee.py: 16
  custom_components/heatpump_optimizer/hybrid_source.py: 16
  custom_components/heatpump_optimizer/scenario_offer.py: 16
  custom_components/heatpump_optimizer/sensor.py: 16
  custom_components/heatpump_optimizer/quiet_windows.py: 14
  custom_components/heatpump_optimizer/wood_fuel.py: 14
  custom_components/heatpump_optimizer/away.py: 11
  custom_components/heatpump_optimizer/presets.py: 10
  custom_components/heatpump_optimizer/pump_signals.py: 9
  custom_components/heatpump_optimizer/boost.py: 8
  custom_components/heatpump_optimizer/diagnostics.py: 8
  custom_components/heatpump_optimizer/fabric_learning.py: 8
  custom_components/heatpump_optimizer/price_model.py: 8
  custom_components/heatpump_optimizer/valve_store.py: 8
  custom_components/heatpump_optimizer/accuracy.py: 7
  custom_components/heatpump_optimizer/device_prefill.py: 7
  custom_components/heatpump_optimizer/repairs.py: 7
  custom_components/heatpump_optimizer/dhw_learning.py: 6
  custom_components/heatpump_optimizer/open_meteo.py: 6
  custom_components/heatpump_optimizer/scenario_savings.py: 6
  custom_components/heatpump_optimizer/climate.py: 5
  custom_components/heatpump_optimizer/debugger.py: 5
  custom_components/heatpump_optimizer/legionella.py: 5
  custom_components/heatpump_optimizer/name_match.py: 5
  custom_components/heatpump_optimizer/optimizer.py: 5
  custom_components/heatpump_optimizer/external_heat.py: 4
  custom_components/heatpump_optimizer/flow_anchor.py: 4
  custom_components/heatpump_optimizer/__init__.py: 3
  custom_components/heatpump_optimizer/assistant_flow.py: 3
  custom_components/heatpump_optimizer/duty_switch.py: 3
  custom_components/heatpump_optimizer/early_cutoff.py: 3
  custom_components/heatpump_optimizer/flow_limit.py: 3
  custom_components/heatpump_optimizer/freq_control.py: 3
  custom_components/heatpump_optimizer/power_guard.py: 3
  custom_components/heatpump_optimizer/pv_forecast.py: 3
  custom_components/heatpump_optimizer/room_history.py: 3
  custom_components/heatpump_optimizer/solve_gate.py: 3
  custom_components/heatpump_optimizer/supply_hold.py: 3
  custom_components/heatpump_optimizer/sysid.py: 3
  custom_components/heatpump_optimizer/dhw_schedule.py: 2
  custom_components/heatpump_optimizer/disinfection.py: 2
  custom_components/heatpump_optimizer/driving_grade.py: 2
  custom_components/heatpump_optimizer/fault_hold.py: 2
  custom_components/heatpump_optimizer/fault_log.py: 2
  custom_components/heatpump_optimizer/flow_lift.py: 2
  custom_components/heatpump_optimizer/frost_hold.py: 2
  custom_components/heatpump_optimizer/heat_curve.py: 2
  custom_components/heatpump_optimizer/ledger.py: 2
  custom_components/heatpump_optimizer/notifier.py: 2
  custom_components/heatpump_optimizer/off_restore.py: 2
  custom_components/heatpump_optimizer/settings_index.py: 2
  custom_components/heatpump_optimizer/slab_seed.py: 2
  custom_components/heatpump_optimizer/switch.py: 2
  custom_components/heatpump_optimizer/approach.py: 1
  custom_components/heatpump_optimizer/arbiter_record.py: 1
  custom_components/heatpump_optimizer/battery.py: 1
  custom_components/heatpump_optimizer/binary_sensor.py: 1
  custom_components/heatpump_optimizer/button.py: 1
  custom_components/heatpump_optimizer/dhw_planner.py: 1
  custom_components/heatpump_optimizer/duty_legs.py: 1
  custom_components/heatpump_optimizer/entity.py: 1
  custom_components/heatpump_optimizer/frontend.py: 1
  custom_components/heatpump_optimizer/heat_energy.py: 1
  custom_components/heatpump_optimizer/heat_price.py: 1
  custom_components/heatpump_optimizer/issues.py: 1
  custom_components/heatpump_optimizer/manual_plan.py: 1
  custom_components/heatpump_optimizer/price_tiles.py: 1
  custom_components/heatpump_optimizer/pump_schedule.py: 1
  custom_components/heatpump_optimizer/room_record.py: 1
  custom_components/heatpump_optimizer/setpoint_check.py: 1
  custom_components/heatpump_optimizer/silent_mode.py: 1
  custom_components/heatpump_optimizer/slab_keep.py: 1
  custom_components/heatpump_optimizer/snapshots.py: 1
  custom_components/heatpump_optimizer/tariff.py: 1
  custom_components/heatpump_optimizer/whatif.py: 1

########## import cycles (function-scope imports in, TYPE_CHECKING out) ##########

########## dead top-level symbols ##########

########## dead members (no live attribute load reaches them) ##########
  dead_methods = 0 (methods and properties; receiver-resolved, reachability from live code)
  name_kept_members = 37 live member(s) kept only by an untyped x.name load of a name another class also defines
    custom_components/heatpump_optimizer/accuracy.py  AccuracySample.as_dict
    custom_components/heatpump_optimizer/battery.py  StorageComponent.as_dict
    custom_components/heatpump_optimizer/boost.py  BoostState.as_dict
    custom_components/heatpump_optimizer/boost.py  _BoostCoord.adopt_action
    custom_components/heatpump_optimizer/config_flow.py  _ShowFormParent.async_show_form
    custom_components/heatpump_optimizer/coordinator.py  HeatPumpOptimizerCoordinator.adopt_action
    custom_components/heatpump_optimizer/coordinator.py  HeatPumpOptimizerCoordinator.dhw_temperature
    custom_components/heatpump_optimizer/coordinator.py  HeatPumpOptimizerCoordinator.prices
    custom_components/heatpump_optimizer/device_prefill.py  EntityRecord.domain
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.dhw_pins
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.dt
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.external_heat_kw
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.holiday_flags
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.humidity
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.initial_state
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.n_steps
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.outdoor_temps
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.precipitation
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.prices
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.solar_radiation
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.start_time
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.step_hours
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.step_weekdays
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.valve_targets
    custom_components/heatpump_optimizer/dhw_planner.py  _Horizon.wind_speeds
    custom_components/heatpump_optimizer/flow_lift.py  FlowCurveBias.observe
    custom_components/heatpump_optimizer/name_match.py  Named.device_class
    custom_components/heatpump_optimizer/name_match.py  Named.domain
    custom_components/heatpump_optimizer/name_match.py  Named.entity_id
    custom_components/heatpump_optimizer/name_match.py  Named.original_name
    custom_components/heatpump_optimizer/name_match.py  Named.translation_key
    custom_components/heatpump_optimizer/name_match.py  Named.unit
    custom_components/heatpump_optimizer/pump_signals.py  PumpSignals.as_dict
    custom_components/heatpump_optimizer/pump_signals.py  PumpSignals.dhw
    custom_components/heatpump_optimizer/pump_signals.py  PumpSignals.space_heat
    custom_components/heatpump_optimizer/store.py  QuarantiningStore.async_load
    custom_components/heatpump_optimizer/sysid.py  SysIdResult.as_dict
  untyped by design: 13 store(s) through a computed name (setattr(x, name, v), __dict__), which no attribute's type sees
    custom_components/heatpump_optimizer/coordinator.py:2908
    custom_components/heatpump_optimizer/coordinator.py:2910
    custom_components/heatpump_optimizer/coordinator.py:3733
    custom_components/heatpump_optimizer/dhw_learning.py:534
    custom_components/heatpump_optimizer/dhw_learning.py:536
    custom_components/heatpump_optimizer/entity.py:322
    custom_components/heatpump_optimizer/entity.py:336
    custom_components/heatpump_optimizer/thermal_model.py:271
    custom_components/heatpump_optimizer/thermal_model.py:288
    custom_components/heatpump_optimizer/thermal_model.py:2749
    custom_components/heatpump_optimizer/thermal_model.py:2750
    custom_components/heatpump_optimizer/whatif.py:117
    custom_components/heatpump_optimizer/whatif.py:123

########## dynamic-reference allowlist (not counted above) ##########
  ok   custom_components/heatpump_optimizer/const.py  CONF_BUFFER_TANK_LOSS
         reached by thermal_model.py: getattr(x, f"CONF_{..}") off the literal 'BUFFER_TANK_LOSS'
         #338: _tabled_values row buffer_tank_heat_loss, sentinel-proven alive
  ok   custom_components/heatpump_optimizer/const.py  CONF_HOUSE_HEAT_LOSS_SCALE
         reached by thermal_model.py: getattr(x, f"CONF_{..}") off the literal 'HOUSE_HEAT_LOSS_SCALE'
         #338: _tabled_values row house_heat_loss_scale, sentinel-proven alive
  ok   custom_components/heatpump_optimizer/const.py  CONF_LOWER_FLOOR_LOSS_RATIO
         reached by thermal_model.py: getattr(x, f"CONF_{..}") off the literal 'LOWER_FLOOR_LOSS_RATIO'
         #338: _tabled_values row lower_floor_loss_ratio, sentinel-proven alive
  ok   custom_components/heatpump_optimizer/const.py  CONF_SOLAR_UPPER_FRACTION
         reached by thermal_model.py: getattr(x, f"CONF_{..}") off the literal 'SOLAR_UPPER_FRACTION'
         #338: _tabled_values row solar_upper_fraction, sentinel-proven alive

########## duplication: clone classes (2-statement AST windows, package-wide) ##########
  custom_components/heatpump_optimizer/inputs.py:1236 read  ==  custom_components/heatpump_optimizer/inputs.py:1278 read_state
  custom_components/heatpump_optimizer/optimizer.py:5737 _optimize_space_only  ==  custom_components/heatpump_optimizer/optimizer.py:5951 _optimize_with_dhw
  custom_components/heatpump_optimizer/tariff.py:817 _smooth_topk_sum_batch  ==  custom_components/heatpump_optimizer/tariff.py:1219 peak_cost_batch

########## duplication inside one function (the same window at two places) ##########
  custom_components/heatpump_optimizer/climate.py:215 extra_state_attributes  223-224  ==  225-230  ==  234-239  ==  255-260
  custom_components/heatpump_optimizer/optimizer.py:3825 _comfort_terms_batch  3851-3852  ==  3853-3854  ==  3874-3875
  custom_components/heatpump_optimizer/tariff.py:773 _smooth_topk_sum  802-803  ==  812-813
  custom_components/heatpump_optimizer/tariff.py:817 _smooth_topk_sum_batch  860-861  ==  871-872
  custom_components/heatpump_optimizer/thermal_model.py:4417 simulate_trajectory_batch  4608-4609  ==  4610-4611  ==  4652-4653  ==  4655-4656

########## package from-imports nothing reads ##########

########## coordinator private reach (outside its methods and helpers) ##########
  coordinator_private_reach = 0 (reads + 3 x writes)

########## coordinator attributes written outside its methods ##########
  _last_diagnosis: coordinator:_store_diagnosis
  _last_house_sample: coordinator:_closed_carrying_lower_zone
  _last_interval_record: coordinator:_settle_interval_diag
  _last_optimization: coordinator:_republish_handover_ages
  _solve_failures: coordinator:_note_solve_failure
  _thermal_params: coordinator:_publish_params
  data: coordinator:_publish_uncycled
  integration_version: __init__:async_setup_entry

########## coordinator seam table (helpers charged: 41) ##########
  internal call occurrences: 598, crossing a seam: 232 (ratio 0.3880, evidence only)
  seam        units  attrs  xattr  xmeth    cut
  dhw            16      3     27      6     33
  learning       57     33     96     30    126
  fetch          27      9     52     14     66
  grid           24     23     76     24    100
  views          19      3     81     10     91
  seam_cut_total = 416

########## RESULT lines ##########
RESULT class_excess_loc=16440 count
RESULT const_modules_over_50=4 count
RESULT coordinator_attrs=132 count
RESULT coordinator_multiassigned_attrs=99 count
RESULT coordinator_private_reach=0 count
RESULT dead_methods=0 count
RESULT dead_top_level_symbols=0 count
RESULT duplication_copies=3 count
RESULT functions_cc_over_15=25 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7443 count
RESULT max_method_loc=361 count
RESULT methods_over_150=13 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21587 count
RESULT name_kept_members=37 count
RESULT seam_cut_total=416 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at 82fd691f5474) ##########
  ok   class_excess_loc 16440 <= 16440
  ok   const_modules_over_50 4 <= 4
  ok   coordinator_attrs 132 <= 132
  ok   coordinator_multiassigned_attrs 99 <= 99
  ok   coordinator_private_reach 0 <= 0
  ok   dead_methods 0 <= 0
  ok   dead_top_level_symbols 0 <= 0
  ok   duplication_copies 3 <= 3
  ok   functions_cc_over_15 25 <= 25
  ok   functions_cc_over_25 6 <= 6
  ok   import_cycle_modules 0 <= 0
  ok   in_function_copies 10 <= 10
  ok   max_cc 44 <= 44
  ok   max_class_loc 7443 <= 7443
  ok   max_method_loc 361 <= 361
  ok   methods_over_150 13 <= 13
  ok   methods_over_200 6 <= 6
  ok   module_excess_loc 21587 <= 21587
  ok   name_kept_members 37 <= 37
  ok   seam_cut_total 416 <= 416
  ok   unloaded_package_imports 0 <= 0

STRUCTURE RATCHET PASSED

## owed-reds (print only)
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

METER started=2026-12-20T19:49:33Z finished=2026-12-20T21:03:44Z wall_s=4451 logs_bytes=3153606 model=claude-haiku-5-5
