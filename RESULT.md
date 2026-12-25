VERDICT: FAIL
head=d4ef592552f0f6e8e7035127ae50e70e5b40e8c4
target=origin/main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=f9c87b66ec7aede1caca49efe081e883fd70fca8

Planned commands:
  tests/entities.py (whole)

Results:
venv-ci install rc=0
tests/entities.py rc=1 seconds=2278

FAIL lines:
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   FAIL R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=330 live=["guard-ambiguous: coordinator.py::HeatPumpOptimizerCoordinator._fold_cop_evidence 'cop_curve_dhw' matches 2 branch tests", 'guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no "pending is not None and pending.get(\'split\') is not None and pairs_interval(_utc_age_seconds(now, pending[\'when\']) / 3600.0)"', "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval(elapsed)'", "guard-ambiguous: coordinator.py::_fold_flow_lift 'admitted(' matches 2 branch tests"]]
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone', "guard-ambiguous: coordinator.py::HeatPumpOptimizerCoordinator._fold_cop_evidence 'cop_curve_dhw' matches 2 branch tests", 'guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no "pending is not None and pending.get(\'split\') is not None and pairs_interval(_utc_age_seconds(now, pending[\'when\']) / 3600.0)"', "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval(elapsed)'", "guard-ambiguous: coordinator.py::_fold_flow_lift 'admitted(' matches 2 branch tests"]]
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=["guard-missing: accuracy.py::heat_loss_refit decides on no 'start is None or utc_elapsed_seconds(s.when, start) > 0'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-ambiguous: coordinator.py::HeatPumpOptimizerCoordinator._fold_cop_evidence 'cop_curve_dhw' matches 2 branch tests", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", 'guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no "pending is not None and pending.get(\'split\') is not None and pairs_interval(_utc_age_seconds(now, pending[\'when\']) / 3600.0)"', "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval(elapsed)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'admitted('", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_cop_fold_blocked'", "guard-missing: defrost.py::DefrostDerate.observe decides on no 'delivered_ratio <= 0'", "guard-missing: draw_range.py::_fold_window decides on no 'not ceiling_frozen'", "guard-missing: draw_range.py::_fold_window decides on no 'takes_ceiling'", "guard-missing: draw_range.py::_fold_window decides on no 'not sweep and idle'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'unplanned_charge_rise_k'", "guard-missing: heat_energy.py::unplanned_charge decides on no 'a.observed'"] sneak=['store: .async_persist( writes outside the async_save sink arm', "guard-ambiguous: coordinator.py::HeatPumpOptimizerCoordinator._fold_cop_evidence 'cop_curve_dhw' matches 2 branch tests", 'guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no "pending is not None and pending.get(\'split\') is not None and pairs_interval(_utc_age_seconds(now, pending[\'when\']) / 3600.0)"', "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval(elapsed)'", "guard-ambiguous: coordinator.py::_fold_flow_lift 'admitted(' matches 2 branch tests", "unguarded-fold: planted.py::sneak reads the meter or its split and calls ['defrost.py::DefrostDerate.observe']"] reroute=["guard-ambiguous: coordinator.py::HeatPumpOptimizerCoordinator._fold_cop_evidence 'cop_curve_dhw' matches 2 branch tests", 'guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no "pending is not None and pending.get(\'split\') is not None and pairs_interval(_utc_age_seconds(now, pending[\'when\']) / 3600.0)"', "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval(elapsed)'", "guard-ambiguous: coordinator.py::_fold_flow_lift 'admitted(' matches 2 branch tests", 'route-missing: coordinator.py::_interval_measured_heat_kw never reaches coordinator.py::_planned_split'] seedless=['seed: heat_energy.py::HeatEnergyMeter.attribution not defined', 'unlisted: heat_energy.py::HeatEnergyMeter.attributed', 'stale: heat_energy.py::HeatEnergyMeter.attribution']]
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    | 6 of 3374 ENTITY CHECKS FAILED
