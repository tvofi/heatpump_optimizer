head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
VERDICT: RUNNING start

== env_drift_claims
$ python3 -I tests/env_drift.py --claims-only origin/main
claims hygiene: origin/main ok
RC[env_drift_claims]=0
== env_drift_all
$ env GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main
==========================================================================
DRIFT BASELINE CACHE MISS (no entry for this key) -- capturing origin/main from scratch
  key       cb8649e7982efe8853a33d18e7ca5e969ee11ab5908d7823a48696a3431aae32
  entry     /root/.cache/heatpump_optimizer/drift-baseline/cb8649e7982efe8853a33d18e7ca5e969ee11ab5908d7823a48696a3431aae32.json
    baseline_commit  33cac89baae1
    baseline_tree    ac31285288ab
    cache_format     391552c099c1
    driver_sha256    29e6a4436cb4
    environment      6c0b911d7e89
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         bfa001fc65da
    platform         d18bc0c43a77
    sensitive        541346c5f2b4
==========================================================================
  captured 57 scenarios from branch
  captured 57 scenarios from baseline
  cached   the origin/main baseline under key cb8649e7982efe88 in /root/.cache/heatpump_optimizer/drift-baseline/cb8649e7982efe8853a33d18e7ca5e969ee11ab5908d7823a48696a3431aae32.json

########## committed fixtures: staleness (#347) ##########
  57 fixture(s) compared against this tree's capture; 1 of them float-free and compared exactly.

  values (reported, never failed): 56 fixture(s), 35938 leaf/leaves differ from the committed files in value alone.
  A float-bearing fixture can only be re-recorded honestly in the environment
  that records them all; a dev box would poison it. Nothing here is failed on.
  no committed fixture is stale
  ok    away_setback is byte-identical to origin/main here
  ok    building_preset is byte-identical to origin/main here
  ok    capacity_curve is byte-identical to origin/main here
  ok    capacity_tariff is byte-identical to origin/main here
  may-drift capacity_tariff_15min: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  may-drift confidence_margins: did not move here (#4183 runner-conditional (SkylakeX kernel), mandate 6893738184, pending owner confirmation)
  ok    config_flow is byte-identical to origin/main here
  ok    cool_rainy_summer is byte-identical to origin/main here
  ok    coord_all_features is byte-identical to origin/main here
  ok    coord_dhw is byte-identical to origin/main here
  ok    coord_grid_fee is byte-identical to origin/main here
  ok    coord_minimal is byte-identical to origin/main here
  ok    coord_pv_forecast_sensor is byte-identical to origin/main here
  ok    coord_two_zone is byte-identical to origin/main here
  ok    cop_scale_learned is byte-identical to origin/main here
  may-drift cycling_cost: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  ok    dhw_cold_tank is byte-identical to origin/main here
  ok    dhw_large_tank is byte-identical to origin/main here
  ok    dhw_learned_windows is byte-identical to origin/main here
  ok    dhw_schedule_off is byte-identical to origin/main here
  ok    direct_flow_carnot is byte-identical to origin/main here
  may-drift everything_on: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  ok    external_heat_active is byte-identical to origin/main here
  ok    extreme_prices is byte-identical to origin/main here
  may-drift flat_prices: did not move here (#1208 polish-every-candidate, owner ruling #1208 comment 208bed25)
  may-drift fuse_guard: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to the)
  ok    horizon_48h is byte-identical to origin/main here
  ok    horizon_6h is byte-identical to origin/main here
  ok    legionella_due is byte-identical to origin/main here
  ok    legionella_due_low_setpoint is byte-identical to origin/main here
  ok    legionella_off is byte-identical to origin/main here
  ok    mild_windy_rain is byte-identical to origin/main here
  may-drift narrow_band: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  ok    negative_prices is byte-identical to origin/main here
  ok    peak_masked is byte-identical to origin/main here
  may-drift precip_snow: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to the)
  ok    price_risk is byte-identical to origin/main here
  may-drift shoulder: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  may-drift shoulder_two_zone: did not move here (#1208 polish-every-candidate, third name)
  ok    start_above_band is byte-identical to origin/main here
  ok    start_below_band is byte-identical to origin/main here
  ok    summer_dhw_only is byte-identical to origin/main here
  may-drift tariff_plus_two_zone: did not move here (#1207 keep-gate (2e-2 -> 2e-5),)
  may-drift valve_storage: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to)
  ok    valve_storage_flat_prices is byte-identical to origin/main here
  ok    valve_storage_low_target is byte-identical to origin/main here
  ok    valve_storage_small_tank is byte-identical to origin/main here
  may-drift valve_storage_smart_write: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift valve_upper_direct_slab: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  ok    wide_band is byte-identical to origin/main here
  ok    winter_single_dhw is byte-identical to origin/main here
  ok    winter_single_no_dhw is byte-identical to origin/main here
  may-drift winter_two_zone_dhw: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  may-drift winter_two_zone_no_dhw: did not move here (#1208 polish-every-candidate, owner)
  may-drift wood_coil: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank_smart_write: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)

NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main
NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes
RC[env_drift_all]=0
== structure
$ python3 tests/structure.py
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
  name_kept_members = 35 live member(s) kept only by an untyped x.name load of a name another class also defines
    custom_components/heatpump_optimizer/accuracy.py  AccuracySample.as_dict
    custom_components/heatpump_optimizer/battery.py  StorageComponent.as_dict
    custom_components/heatpump_optimizer/boost.py  BoostState.as_dict
    custom_components/heatpump_optimizer/boost.py  _BoostCoord.adopt_action
    custom_components/heatpump_optimizer/config_flow.py  _ShowFormParent.async_show_form
    custom_components/heatpump_optimizer/coordinator.py  HeatPumpOptimizerCoordinator.adopt_action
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
    custom_components/heatpump_optimizer/pump_signals.py  PumpSignals.space_heat
    custom_components/heatpump_optimizer/store.py  QuarantiningStore.async_load
    custom_components/heatpump_optimizer/sysid.py  SysIdResult.as_dict
  untyped by design: 13 store(s) through a computed name (setattr(x, name, v), __dict__), which no attribute's type sees
    custom_components/heatpump_optimizer/coordinator.py:2902
    custom_components/heatpump_optimizer/coordinator.py:2904
    custom_components/heatpump_optimizer/coordinator.py:3724
    custom_components/heatpump_optimizer/dhw_learning.py:534
    custom_components/heatpump_optimizer/dhw_learning.py:536
    custom_components/heatpump_optimizer/entity.py:322
    custom_components/heatpump_optimizer/entity.py:336
    custom_components/heatpump_optimizer/thermal_model.py:268
    custom_components/heatpump_optimizer/thermal_model.py:285
    custom_components/heatpump_optimizer/thermal_model.py:2740
    custom_components/heatpump_optimizer/thermal_model.py:2741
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
  custom_components/heatpump_optimizer/optimizer.py:5744 _optimize_space_only  ==  custom_components/heatpump_optimizer/optimizer.py:5959 _optimize_with_dhw
  custom_components/heatpump_optimizer/tariff.py:818 _smooth_topk_sum_batch  ==  custom_components/heatpump_optimizer/tariff.py:1220 peak_cost_batch

########## duplication inside one function (the same window at two places) ##########
  custom_components/heatpump_optimizer/climate.py:214 extra_state_attributes  222-223  ==  224-229  ==  233-238  ==  254-259
  custom_components/heatpump_optimizer/optimizer.py:3830 _comfort_terms_batch  3856-3857  ==  3858-3859  ==  3879-3880
  custom_components/heatpump_optimizer/tariff.py:774 _smooth_topk_sum  803-804  ==  813-814
  custom_components/heatpump_optimizer/tariff.py:818 _smooth_topk_sum_batch  861-862  ==  872-873
  custom_components/heatpump_optimizer/thermal_model.py:4406 simulate_trajectory_batch  4597-4598  ==  4599-4600  ==  4641-4642  ==  4644-4645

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
  internal call occurrences: 607, crossing a seam: 232 (ratio 0.3822, evidence only)
  seam        units  attrs  xattr  xmeth    cut
  dhw            15      3     27      6     33
  learning       57     33     94     30    124
  fetch          27      9     51     14     65
  grid           24     23     75     24     99
  views          19      3     81     10     91
  seam_cut_total = 412

########## RESULT lines ##########
RESULT class_excess_loc=16326 count
RESULT const_modules_over_50=4 count
RESULT coordinator_attrs=132 count
RESULT coordinator_multiassigned_attrs=99 count
RESULT coordinator_private_reach=0 count
RESULT dead_methods=0 count
RESULT dead_top_level_symbols=0 count
RESULT duplication_copies=2 count
RESULT functions_cc_over_15=24 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7410 count
RESULT max_method_loc=361 count
RESULT methods_over_150=13 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21469 count
RESULT name_kept_members=35 count
RESULT seam_cut_total=412 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at 528a8c1ab873) ##########
  ok   class_excess_loc 16326 <= 16326
  ok   const_modules_over_50 4 <= 4
  ok   coordinator_attrs 132 <= 132
  ok   coordinator_multiassigned_attrs 99 <= 99
  ok   coordinator_private_reach 0 <= 0
  ok   dead_methods 0 <= 0
  ok   dead_top_level_symbols 0 <= 0
  ok   duplication_copies 2 <= 2
  ok   functions_cc_over_15 24 <= 24
  ok   functions_cc_over_25 6 <= 6
  ok   import_cycle_modules 0 <= 0
  ok   in_function_copies 10 <= 10
  ok   max_cc 44 <= 44
  ok   max_class_loc 7410 <= 7410
  ok   max_method_loc 361 <= 361
  ok   methods_over_150 13 <= 13
  ok   methods_over_200 6 <= 6
  ok   module_excess_loc 21469 <= 21469
  ok   name_kept_members 35 <= 35
  ok   seam_cut_total 412 <= 412
  ok   unloaded_package_imports 0 <= 0

STRUCTURE RATCHET PASSED
RC[structure]=0
== class_ratchet
$ python3 tests/class_ratchet.py
SEAM N-swallowed-failure custom_components/heatpump_optimizer/slab_keep.py:56 broad SlabKeep.async_first_seed level=10 carried=False awaits=True persist=False life=- local=-
SEAM N-swallowed-failure custom_components/heatpump_optimizer/store.py:951 broad load_mapping level=10 carried=False awaits=True persist=False life=warn0/any38/fired19 local=contained-logged
SEAM N-swallowed-failure custom_components/heatpump_optimizer/whatif.py:233 broad steady_pair level=10 carried=False awaits=True persist=False life=- local=not-reached
ok   N-swallowed-failure: seams_not_carried_not_narrow_parse=54 at its recorded 54
SEAM N-unbudgeted-background coordinator.py:10366 HeatPumpOptimizerCoordinator.async_diagnose_interval unbudgeted _await_process
ok   N-unbudgeted-background: seams=1 at its recorded 1
SEAM N-uncleared-issue $issue_id persistent raises=['issues.py:61:set_issue', 'setpoint_check.py:78:report'] clears=['issues.py:49:set_issue', 'setpoint_check.py:73:report']
SEAM N-uncleared-issue accuracy_drift persistent raises=['coordinator.py:9427:_async_watch_learning_drift'] clears=['coordinator.py:9406:_async_watch_learning_drift']
SEAM N-uncleared-issue cop_degradation persistent raises=['coordinator.py:9247:_raise_cop_issue'] clears=['coordinator.py:9197:_observe_cop_health']
SEAM N-uncleared-issue dhw_disinfection_switch_lost_{} persistent,no_clear raises=['legionella.py:533:_drive_switch'] clears=[]
SEAM N-uncleared-issue dhw_legionella_unreachable persistent raises=['legionella.py:666:raise_unreachable_issue'] clears=['legionella.py:115:check', 'legionella.py:666:raise_unreachable_issue', 'legionella.py:676:clear_unreachable_issue']
SEAM N-uncleared-issue dhw_legionella_unverified persistent raises=['legionella.py:684:raise_unverified_issue'] clears=['legionella.py:694:clear_unverified_issue']
SEAM N-uncleared-issue freq_watchdog persistent,restart_gated raises=['coordinator.py:10518:_observe_frequency'] clears=['coordinator.py:10484:_observe_frequency!gated']
SEAM N-uncleared-issue solve_failures persistent raises=['coordinator.py:678:_note_solve_failure'] clears=['coordinator.py:6357:async_run_optimization']
SEAM N-uncleared-issue solve_worker_fallback persistent raises=['coordinator.py:2309:_note_worker_fallback'] clears=['coordinator.py:2335:_clear_worker_fallback']
SEAM N-uncleared-issue store_version_{} no_clear raises=['store.py:1081:_surface_version'] clears=[]
ok   N-uncleared-issue: seams=10 at its recorded 10
SEAM P1 bool-number custom_components/heatpump_optimizer/assistant.py::_number_widget_spec
SEAM P1 bool-number custom_components/heatpump_optimizer/boost.py::_restore_settle
SEAM P1 bool-number custom_components/heatpump_optimizer/boost.py::_restored_length
SEAM P1 bool-number custom_components/heatpump_optimizer/comfort_learning.py::ComfortLearner.from_dict
SEAM P1 bool-number custom_components/heatpump_optimizer/comfort_learning.py::_readable_row
SEAM P1 bool-number custom_components/heatpump_optimizer/config_flow.py::_on_grid
SEAM P1 bool-number custom_components/heatpump_optimizer/config_flow.py::_same_setting
SEAM P1 bool-number custom_components/heatpump_optimizer/coordinator.py::HeatPumpOptimizerCoordinator._async_load_energy_totals
SEAM P1 bool-number custom_components/heatpump_optimizer/coordinator.py::HeatPumpOptimizerCoordinator._async_load_ledger
SEAM P1 bool-number custom_components/heatpump_optimizer/coordinator.py::_fold_away
SEAM P1 bool-number custom_components/heatpump_optimizer/coordinator.py::_with_sensor_advisor
SEAM P1 bool-number custom_components/heatpump_optimizer/debugger.py::_arbiter_cell
SEAM P1 bool-number custom_components/heatpump_optimizer/dhw_draws.py::DrawStats.from_dict
SEAM P1 bool-number custom_components/heatpump_optimizer/diagnostics.py::_inputs_at.aged
SEAM P1 bool-number custom_components/heatpump_optimizer/diagnostics.py::_over_age
SEAM P1 bool-number custom_components/heatpump_optimizer/entry_config.py::number_repairs
SEAM P1 bool-number custom_components/heatpump_optimizer/legionella.py::LegionellaGuard.async_load
SEAM P1 bool-number custom_components/heatpump_optimizer/notifier.py::_comfort
SEAM P1 bool-number custom_components/heatpump_optimizer/off_restore.py::_entry_of
SEAM P1 bool-number custom_components/heatpump_optimizer/pump_arbiter.py::_flow_command
SEAM P1 bool-number custom_components/heatpump_optimizer/replay_doc.py::_number
SEAM P1 bool-number custom_components/heatpump_optimizer/replay_doc.py::_pv_value
SEAM P1 bool-number custom_components/heatpump_optimizer/tariff.py::_stored_peaks
SEAM P1 bool-number custom_components/heatpump_optimizer/thermal_model.py::ThermalParameters.dhw_inlet_reference
SEAM P1 bool-number custom_components/heatpump_optimizer/topology.py::rank_sensor_advisor
SEAM P1 dyn-timedelta custom_components/heatpump_optimizer/boost.py::_restore_settle
SEAM P1 dyn-timedelta custom_components/heatpump_optimizer/boost.py::_restored_length
SEAM P1 dyn-timedelta custom_components/heatpump_optimizer/services.py::_boost_minutes
SEAM P1 feed-instant custom_components/heatpump_optimizer/drift.py::stored_instant
SEAM P1 feed-instant custom_components/heatpump_optimizer/price_model.py::_entries_by_day
SEAM P1 feed-instant custom_components/heatpump_optimizer/price_model.py::_noon
SEAM P1 feed-instant custom_components/heatpump_optimizer/price_model.py::_raw_start
SEAM P1 feed-instant custom_components/heatpump_optimizer/price_model.py::is_iso_day
SEAM P1 feed-instant custom_components/heatpump_optimizer/replay_doc.py::_pv_time
SEAM P1 feed-instant custom_components/heatpump_optimizer/services.py::handle_apply_manual_plan
SEAM P1 window custom_components/heatpump_optimizer/grid_fee.py::fee_bound
SEAM P1 window custom_components/heatpump_optimizer/grid_fee.py::spec_problem
SEAM P1 window custom_components/heatpump_optimizer/slab_seed.py::judge
ok   P1: seams_flagged=38 below its recorded 39: re-record count=38 in class_ratchet.json
SEAM P11 coordinator.py::HeatPumpOptimizerCoordinator._async_update_data write@5980 record@5983
SEAM P11 coordinator.py::HeatPumpOptimizerCoordinator.async_set_mode write@6418 record@6419
SEAM P11 coordinator.py::HeatPumpOptimizerCoordinator._update_current_state write@6656 record@6659
SEAM P11 coordinator.py::HeatPumpOptimizerCoordinator.async_publish_ecl110_command write@7500 record@7504
SEAM P11 disinfection.py::DisinfectionSwitch.turn_on write@172 record@177
SEAM P11 disinfection.py::DisinfectionSwitch.release write@204 record@216
SEAM P11 disinfection.py::DisinfectionSwitch.release_blind write@226 record@228
SEAM P11 disinfection.py::DisinfectionSwitch._write write@245 record@249
SEAM P11 freq_control.py::FrequencyWatchdog.command write@321 record@324
SEAM P11 heat_curve.py::_write_persistent_target write@595 record@597
SEAM P11 legionella.py::LegionellaGuard.async_track_cycle write@379 record@386
SEAM P11 legionella.py::LegionellaGuard._drive_switch write@524 record@549
SEAM P11 mixing_valve.py::ValveTarget.command write@244 record@246
SEAM P11 off_restore.py::async_arm write@279 record@281
SEAM P11 off_restore.py::_arm_restorer write@299 record@304
SEAM P11 off_restore.py::async_restore write@385 record@388
SEAM P11 off_restore.py::async_unload write@434 record@438
SEAM P11 pump_arbiter.py::_listen write@2335 record@2341
SEAM P11 services.py::handle_run_optimization write@691 record@693
ok   P11: flagged=19 at its recorded 19
SEAM P2 F01_unbounded_reap custom_components/heatpump_optimizer/coordinator.py:1961 _shutdown_process_pool -- wait() with no timeout
SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/coordinator.py:708 _valve_write_problem -- value written as handed in; no entity range in the writer
SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/heat_curve.py:428 _send -- value written as handed in; no entity range in the writer
SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/pump_arbiter.py:1645 _write -- value written as handed in; no entity range in the writer
SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/repairs.py:65 DhwSetpointRepairFlow.async_step_confirm -- value written as handed in; no entity range in the writer
SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/boost.py:816 _restored_length -- refusal drops the whole row/record
SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/coordinator.py:3146 _stored_fuse_advisor -- refusal drops the whole row/record
SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/debugger.py:221 _repair -- refusal drops the whole row/record
SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/debugger.py:408 _blocks -- refusal drops the whole row/record
SEAM P2 F07_domain_refuse custom_components/heatpump_optimizer/fault_log.py:183 loaded -- refusal drops the whole row/record
SEAM P2 F08_seeded_zero custom_components/heatpump_optimizer/coordinator.py:9047 HeatPumpOptimizerCoordinator._fold_capacity_envelope -- count can stay 0 when stored
SEAM P2 F09_boost_branch custom_components/heatpump_optimizer/pump_arbiter.py:575 _space_target:575 -- returns `None` blind to the boost
SEAM P2 F09_boost_branch custom_components/heatpump_optimizer/pump_arbiter.py:597 _level_kw:597 -- returns `kw` blind to the boost
SEAM P2 F09_boost_branch custom_components/heatpump_optimizer/pump_arbiter.py:866 _flow_target:866 -- returns `_bounded(inp, "space_setpoint", hold, _gate_floor_c(inp.conf` blind to the boost
SEAM P2 F09_boost_branch custom_components/heatpump_optimizer/pump_arbiter.py:855 _flow_target:855 -- returns `_gate_c(inp)` blind to the boost
SEAM P2 F09_boost_branch custom_components/heatpump_optimizer/pump_arbiter.py:1327 _pass_record:1327 -- returns `None` blind to the boost
SEAM P2 F10_record_trust custom_components/heatpump_optimizer/pump_arbiter.py:1065 _note_sent:1065 -- decides from the record against its own value (recorded[0], out)
SEAM P2 F10_record_trust custom_components/heatpump_optimizer/pump_arbiter.py:1636 _write:1636 -- decides from the record against its own value (recorded[0], value)
SEAM P2 F12_wood_valve custom_components/heatpump_optimizer/quick_setup.py:206 derive -- stores the wood furnace and its probes, no throttling valve
SEAM P2 F14_flat_windows custom_components/heatpump_optimizer/coordinator.py:4394 HeatPumpOptimizerCoordinator._dhw_plan_fields -- time test over the flat union (`.dhw_demand_windows`)
SEAM P2 F14_flat_windows custom_components/heatpump_optimizer/coordinator.py:5961 HeatPumpOptimizerCoordinator._dhw_in_demand_window -- time test over the flat union (`_dhw_effective_windows(`)
SEAM P2 F14_flat_windows custom_components/heatpump_optimizer/coordinator.py:5967 HeatPumpOptimizerCoordinator._dhw_next_window_in_hours -- time test over the flat union (`_dhw_effective_windows(`)
SEAM P2 F14_flat_windows custom_components/heatpump_optimizer/dhw_learning.py:677 DhwProfileLearner.async_fold_draw_stats -- time test over the flat union (`.dhw_demand_windows`)
SEAM P2 F15_twin_formula custom_components/heatpump_optimizer/thermal_model.py:3345 ThermalModel.flow_lift_factor~_batch_cop -- twins disagree: scalar None vs batch None
SEAM P2 F15_twin_formula custom_components/heatpump_optimizer/mixing_valve.py:145 emitter_delivery~simulate_trajectory_batch -- twins disagree: scalar floored=True vs batch floored=False
SEAM P2 F16_small_rules custom_components/heatpump_optimizer/coordinator.py:520 _refuses_non_finite -- answers `finite number?` without finite_float's NaN/inf/bool refusal
SEAM P2 F16_small_rules custom_components/heatpump_optimizer/entity.py:183 _finite -- answers `finite number?` without finite_float's NaN/inf/bool refusal
SEAM P2 F16_small_rules custom_components/heatpump_optimizer/entity.py:234 _finite_foreign -- answers `finite number?` without finite_float's NaN/inf/bool refusal
SEAM P2 F16_small_rules custom_components/heatpump_optimizer/replay_doc.py:381 _number -- answers `finite number?` without finite_float's NaN/inf/bool refusal
SEAM P2 F16_small_rules custom_components/heatpump_optimizer/sensor.py:92 _as_float -- answers `finite number?` without finite_float's NaN/inf/bool refusal
SEAM P2 F17_gap_feature custom_components/heatpump_optimizer/topology.py:1426 rank_sensor_gaps.CONF_DHW_TEMP_ENTITY -- priced without dhw_enabled
SEAM P2 F18_waiting_key custom_components/heatpump_optimizer/sensor.py:555 MonthlySavingsSensor._waiting_for -- keys on a value native_value does not read
SEAM P2 F18_waiting_key custom_components/heatpump_optimizer/sensor.py:3029 WoodBurnAdvisorSensor._waiting_for -- keys on a value native_value does not read
ok   P2: seams_live=33 at its recorded 33
CONTROL N-dropped-refresh null --null: open=0 rc=0 (want 0)
CONTROL N-dropped-refresh perturb --perturb: open=1 rc=0 (want 1)
CONTROL N-mode-coupled-write null --null: instances=0 rc=0 (want 0)
CONTROL N-mode-coupled-write perturb --perturb: instances=1 rc=0 (want 1)
CONTROL N-order-coupling null --null: seams=0 rc=0 (want 0)
CONTROL N-order-coupling perturb --perturb unrestored-save-return-in-try: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb unrestored-save-return: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb unrestored-save-except: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb unload-order: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb cancel-no-await: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb await-before-cancel: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb eager-task-register: seams=1 rc=0 (want 1)
CONTROL N-order-coupling perturb --perturb eager-task-namesake: seams=1 rc=0 (want 1)
CONTROL N-record-before-send null --null: seams=0 rc=0 (want 0)
CONTROL N-record-before-send perturb --perturb discarded-save-held: seams=1 rc=0 (want 1)
CONTROL N-record-before-send perturb --perturb mutate-before-send-guard: seams=1 rc=0 (want 1)
CONTROL N-record-before-send perturb --perturb mutate-before-send-gated: seams=1 rc=0 (want 1)
CONTROL N-restore-race null --null: seams=0 rc=0 (want 0)
CONTROL N-restore-race perturb --perturb per-call-store-return: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb per-call-store-local: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb load-no-release-guard-assign: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb load-no-release-guard-callback: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb load-then-cleanup-save: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb unlocked-load-assign: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb lookup-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb guard-after-effect: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb tidy-lock-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb note-lock-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-silent-zero null --null: seams=0 rc=0 (want 0)
CONTROL N-silent-zero perturb --plant A: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant B: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant C1: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant C2: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant D1: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant D2: seams=1 rc=0 (want 1)
CONTROL N-solve-recompute null --null: seams=0 rc=0 (want 0)
CONTROL N-solve-recompute perturb --perturb: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation null --null: seams=0 rc=0 (want 0)
CONTROL N-stale-step-actuation perturb --perturb direct: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation perturb --perturb getter: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation perturb --perturb helper: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation perturb --perturb undecided: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation perturb --shapes: shapes=96 rc=0 (want 96)
CONTROL N-staleness null --null: flagged=0 rc=0 (want 0)
CONTROL N-staleness perturb --perturb: flagged=1 rc=0 (want 1)
CONTROL N-step-grid null --null --no-card: seams_total=0 rc=0 (want 0)
CONTROL N-step-grid perturb --perturb --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-dup --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-write --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-freq --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-swallowed-failure null --null: seams_not_carried_not_narrow_parse=0 rc=0 (want 0)
CONTROL N-swallowed-failure perturb --perturb: seams_not_carried_not_narrow_parse=55 rc=0 (want 55)
CONTROL N-swallowed-failure perturb --returning: seams_not_carried_not_narrow_parse=30 rc=0 (want 30)
CONTROL N-swallowed-failure perturb --star: seams_not_carried_not_narrow_parse=4 rc=0 (want 4)
CONTROL N-unbudgeted-background null --null: seams=0 rc=0 (want 0)
CONTROL N-unbudgeted-background perturb --perturb await-process: seams=1 rc=0 (want 1)
CONTROL N-unbudgeted-background perturb --perturb await-optimize: seams=1 rc=0 (want 1)
CONTROL N-unbudgeted-background perturb --perturb guard-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-uncleared-issue null --null: seams=0 rc=0 (want 0)
CONTROL N-uncleared-issue perturb --perturb: seams=11 rc=0 (want 11)
CONTROL P1 null --null: seams_flagged=0 rc=0 (want 0)
CONTROL P1 perturb --perturb num-flag: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb bool-number: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb dyn-timedelta: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb opt-float: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb window: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb feed-instant: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb store-leaf: seams_flagged=1 rc=0 (want 1)
CONTROL P11 null --null: flagged=0 rc=0 (want 0)
CONTROL P11 perturb --perturb direct: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb lambda: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb held-object: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb callback-parameter: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb callable-field: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb sync-field: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb alias: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb services-alias: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb dispatch-table: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb unfollowed: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb outside-callee: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb text-after-write: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb text-before-write: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-elsewhere: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-inverted: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-namesake: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb second-write: flagged=1 rc=0 (want 1)
CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
CONTROL N-step-grid refuse --broken exit --no-card: rc=1 (want non-zero, 'exit status 3')
RESULT classes=18 controls_run=15 void=2 failed=0
RC[class_ratchet]=0
== policy_lint
$ node tools/policy/policy_lint.mjs

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 0 error(s) across 58 policy file(s)

FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/
RC[policy_lint]=0
== brief_lint
$ bash -c if test -f .claude/workflows/brief_lint.mjs; then node .claude/workflows/brief_lint.mjs; else node tools/policy/brief_lint.mjs; fi

== dev/archive/carries/carry-1395.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1398.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1412.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1454.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1459.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1463.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1617.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1644.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-1645.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1646.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1647.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1648.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1649.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1651.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1652.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1653.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1654.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1655.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1659.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1660.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1668.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1686.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1743.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1747.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1757.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1776.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1791.json ==
  -- 0 error(s), 0 warning(s)

== .claude/workflows/carry-1921.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-3529.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-3885.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-4239.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-681.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-752.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-932.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-962.json ==
  -- 0 error(s), 0 warning(s)

== dev/audit/README.md ==
  -- 0 error(s), 0 warning(s)

CARRY: 42 carry file(s) (dev/programme/carries/carry-<issue>.json)

TOTAL: 0 error(s) across 43 file(s)

== tools/policy/fixtures/wave-1b-931dffe.json ==
  ERROR   [W1-G2] counts: states 22 for metrics in tests/structure_budgets.json; derived 21. Derive the count, do not carry one. (brief line 5)
  ERROR   [W1-G11] path: tools/audit/round2/D3/verify3-assertions.patch: not in the tree, and no tag SHA is cited alongside it
  ERROR   [W1-G5] path: tools/audit/round2/HARNESSES.md: not in the tree, and not present at its cited tag ref(s) [c398fc8, de668be, 757e164, audit-round2-evidence]
  ERROR   [W1-G5] path: HARNESSES.md: not in the tree, and not present at its cited tag ref(s) [c398fc8, de668be, 757e164, audit-round2-evidence]
  WARNING [W1-G5] path:line: tools/audit/README.md:244-255: no anchor text extracted near the citation; line range only
  WARNING [W1-G5] path:line: tests/stress.py:1024: no anchor text extracted near the citation; line range only
  ERROR   [W1-G6] path:line: optimizer.py:366-373: '_multi_start_minimize' not found near custom_components/heatpump_optimizer/optimizer.py:366-373; found at 12 places instead (lines 263, 269, 1629, 1663, 1680, ...), so the pin is ambiguous
  ERROR   [W1-G8] metric: 'methods 255 <= 255' cites a literal value for dead_methods; #411 rule 4: a fixer must re-measure at their own merge base, a literal is always an error
  ERROR   [W1-G8] metric: 'attrs 176 <= 176' cites a literal value for coordinator_attrs; #411 rule 4: a fixer must re-measure at their own merge base, a literal is always an error
  ERROR   [W1-G13] path: tools/audit/round2/D4/card_geometry.mjs: not in the tree, and not present at its cited tag ref(s) [291ae76, 2385df6]
  WARNING [W1-G14] path:line: tests/entities.py:6042-6062: 'does not run ahead' moved from tests/entities.py:6042-6062 to line 27190-27210, its one place in the file; re-pin with `brief_lint.mjs --repin`
  ERROR   [W1-G14] version: VERSION 6.3.9 cited; live VERSION is 11.0.5
  WARNING [W1-G15] path:line: env_drift.py:934-948: no anchor text extracted near the citation; line range only
  ERROR   [W1-G9] path: model_sanity.py: not in the tree, and no tag SHA is cited alongside it
  ERROR   [W1-G9] path:line (anchored): thermal_model.wood_share:1152 (custom_components/heatpump_optimizer/thermal_model.py): none of [break] found near custom_components/heatpump_optimizer/thermal_model.py:1152, or anywhere else in the file
  ERROR   [W1-G9] symbol: 'wood_share_vec_parity': not found in the tracked tree (no tag cited either)
  -- 12 error(s), 4 warning(s)

FIXTURE ok: 12 error(s) pin the 931dffe acceptance (9 required)

== tools/policy/fixtures/shape-defects.json ==
  ERROR   [(index 0)] shape: group entry is not an object
  ERROR   [(index 1)] shape: `group` is missing or is not a non-empty string
  ERROR   [no-brief] shape: `brief` is missing or is not a non-empty string, so no citation in it can be checked
  ERROR   [no-resume] shape: `resume` is missing or is not an object; the lane cannot be picked up cold without one
  ERROR   [no-stage] shape: `resume.stage` is missing or is not a non-empty string
  ERROR   [after-not-array] shape: `after` is present but is not an array
  ERROR   [gates-not-bool] shape: `gates_finders` is present but is not true or false
  ERROR   [twin] shape: duplicate group id; an `after` edge and a resume both become ambiguous
  ERROR   [edge-probe] after: after: 'no-such-group' names no group in this file
  ERROR   [no-resume] path: tests/no_such_probe_file.py: not in the tree, and no tag SHA is cited alongside it
  -- 10 error(s), 0 warning(s)

FIXTURE ok: 10 error(s) pin the shape-defects acceptance (10 required)

== tools/policy/fixtures/count-drift.json ==
  ERROR   [stale-count] counts: states 999 for metrics in tests/structure_budgets.json; derived 21. Derive the count, do not carry one. (brief line 1)
  -- 1 error(s), 0 warning(s)

COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief

GUARD ok: an unexpected throw is reported as that roster's own error

EXCLUDE ok: 1 symbol-search exclusion(s), each naming a prefix the tree has, none of the load-bearing ones dropped

LOCATE ok: tools/audit/briefs/COMMON.md is read there beside a copy at dev/governance/roles/COMMON.md; a moved file and a directory resolve to the new path

ISSUELESS ok: a live group with no issue warns; one with an issue, a done group and another schema do not

ROSTER ok: rosterIssues indexes one int and two numeric-string issues by value, nothing for a non-numeric one, nothing a done group alone covers, and the live group where a done one also covers

== tools/policy/fixtures/carry-990001.json ==
  -- 0 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990002.json ==
  ERROR   [carry-990002.json] carry: `issue` is 990009 but the filename says 990002; a seat looking for its own stage opens the filename
  ERROR   [carry-990002.json] carry: `stage` is missing or is not a non-empty string; the issue number alone does not say what the stage is
  ERROR   [carry-990002.json] carry: carry 0: `from` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `control` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `remeasure` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `effect` is "worth knowing", not one of narrows/invalidates/removes. The rule carries a finding on those three effects and refuses a threshold of importance; free text here is that threshold.
  ERROR   [carry-990002.json] carry: carry 1: `brief` is missing or is not a non-empty string
  ERROR   [carry-990002.json carry 0] path: tests/no_such_carry_probe.py: not in the tree, and no tag SHA is cited alongside it
  -- 8 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990003.json ==
  ERROR   [carry-990003.json] carry: `carries` is empty; a destination that exists and holds nothing reads exactly like a carry that was never written
  -- 1 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990004.json ==
  ERROR   [carry-990004.json] carry: issue 990004 already has a live roster group (wave-probe-groups.json PROBE-G1), whose `brief` is that stage's destination. Two destinations is the failure this file replaces: carry it to the group instead.
  -- 1 error(s), 0 warning(s)

CARRY ok: 10 error(s) pin the carry acceptance across three malformed fixtures, and the correct one produces no finding of any severity

CONTROL ok: a carry control with no path, or an unresolvable one, is refused; one naming an existing harness is not; the legacy files are left out

LEGACY-CONTROL ok: the default roster refuses a live-group collision and accepts an uncovered carry; the legacy set is within its cap and each member still needs the exemption

LEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, so is one held only by a stale path:line citation, one that needs the exemption otherwise is not, and the vacuous check is told apart

TREEREV ok: treeListing lists the named revision (adds and deletes), differs from the checkout, and throws on an unresolvable one

PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments and the null fixture lints clean

REPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin in place is untouched
RC[brief_lint]=0
== closure_no_copies
$ python tests/closure.py no-copies
closure: no test file defines a symbol production also defines
RC[closure_no_copies]=0
== golden
$ python3 tests/golden.py
=== Golden characterization ===

  GOLDEN_MODE=drift (unset, defaulting to drift)   GOLDEN_REF=origin/main (unset, defaulting to the fork point)

  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all origin/main

==========================================================================
DRIFT BASELINE CACHE HIT -- the baseline was REUSED, not recomputed
  key       cb8649e7982efe8853a33d18e7ca5e969ee11ab5908d7823a48696a3431aae32
  entry     /root/.cache/heatpump_optimizer/drift-baseline/cb8649e7982efe8853a33d18e7ca5e969ee11ab5908d7823a48696a3431aae32.json
  ref       origin/main -> 0bd38e01a5251f362eaae2743c6cb3df727f6787
  tree      eac262f8f6df9f48b1f35111b14a8c7e66342fa6
  mode      all
  captured  5 min ago
  key covers:
    baseline_commit  33cac89baae1
    baseline_tree    ac31285288ab
    cache_format     391552c099c1
    driver_sha256    29e6a4436cb4
    environment      6c0b911d7e89
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         bfa001fc65da
    platform         d18bc0c43a77
    sensitive        541346c5f2b4
  bypass    DRIFT_NO_CACHE=1 to capture the baseline from scratch
==========================================================================
  captured 57 scenarios from branch
  reused   57 scenarios for baseline from cache key cb8649e7982efe88 (see the banner above)

########## committed fixtures: staleness (#347) ##########
  57 fixture(s) compared against this tree's capture; 1 of them float-free and compared exactly.

  values (reported, never failed): 56 fixture(s), 35938 leaf/leaves differ from the committed files in value alone.
  A float-bearing fixture can only be re-recorded honestly in the environment
  that records them all; a dev box would poison it. Nothing here is failed on.
  no committed fixture is stale
  ok    away_setback is byte-identical to origin/main here
  ok    building_preset is byte-identical to origin/main here
  ok    capacity_curve is byte-identical to origin/main here
  ok    capacity_tariff is byte-identical to origin/main here
  may-drift capacity_tariff_15min: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  may-drift confidence_margins: did not move here (#4183 runner-conditional (SkylakeX kernel), mandate 6893738184, pending owner confirmation)
  ok    config_flow is byte-identical to origin/main here
  ok    cool_rainy_summer is byte-identical to origin/main here
  ok    coord_all_features is byte-identical to origin/main here
  ok    coord_dhw is byte-identical to origin/main here
  ok    coord_grid_fee is byte-identical to origin/main here
  ok    coord_minimal is byte-identical to origin/main here
  ok    coord_pv_forecast_sensor is byte-identical to origin/main here
  ok    coord_two_zone is byte-identical to origin/main here
  ok    cop_scale_learned is byte-identical to origin/main here
  may-drift cycling_cost: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  ok    dhw_cold_tank is byte-identical to origin/main here
  ok    dhw_large_tank is byte-identical to origin/main here
  ok    dhw_learned_windows is byte-identical to origin/main here
  ok    dhw_schedule_off is byte-identical to origin/main here
  ok    direct_flow_carnot is byte-identical to origin/main here
  may-drift everything_on: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  ok    external_heat_active is byte-identical to origin/main here
  ok    extreme_prices is byte-identical to origin/main here
  may-drift flat_prices: did not move here (#1208 polish-every-candidate, owner ruling #1208 comment 208bed25)
  may-drift fuse_guard: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to the)
  ok    horizon_48h is byte-identical to origin/main here
  ok    horizon_6h is byte-identical to origin/main here
  ok    legionella_due is byte-identical to origin/main here
  ok    legionella_due_low_setpoint is byte-identical to origin/main here
  ok    legionella_off is byte-identical to origin/main here
  ok    mild_windy_rain is byte-identical to origin/main here
  may-drift narrow_band: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  ok    negative_prices is byte-identical to origin/main here
  ok    peak_masked is byte-identical to origin/main here
  may-drift precip_snow: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to the)
  ok    price_risk is byte-identical to origin/main here
  may-drift shoulder: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner directive)
  may-drift shoulder_two_zone: did not move here (#1208 polish-every-candidate, third name)
  ok    start_above_band is byte-identical to origin/main here
  ok    start_below_band is byte-identical to origin/main here
  ok    summer_dhw_only is byte-identical to origin/main here
  may-drift tariff_plus_two_zone: did not move here (#1207 keep-gate (2e-2 -> 2e-5),)
  may-drift valve_storage: did not move here (#1207 keep-gate (2e-2 -> 2e-5), widened to)
  ok    valve_storage_flat_prices is byte-identical to origin/main here
  ok    valve_storage_low_target is byte-identical to origin/main here
  ok    valve_storage_small_tank is byte-identical to origin/main here
  may-drift valve_storage_smart_write: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift valve_upper_direct_slab: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  ok    wide_band is byte-identical to origin/main here
  ok    winter_single_dhw is byte-identical to origin/main here
  ok    winter_single_no_dhw is byte-identical to origin/main here
  may-drift winter_two_zone_dhw: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  may-drift winter_two_zone_no_dhw: did not move here (#1208 polish-every-candidate, owner)
  may-drift wood_coil: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank_smart_write: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)

NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main
NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes
RC[golden]=0

== summary
env_drift_claims rc=0
env_drift_all rc=0
structure rc=0
class_ratchet rc=0
policy_lint rc=0
brief_lint rc=0
closure_no_copies rc=0
golden rc=0
FAIL-LINE: CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
VERDICT: PASS
