# ciproxy-batchc-2d960d09-coverage

head=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
steps (name rc seconds):
venv rc=0 seconds=4
install-ci rc=0 seconds=7
install-coverage rc=0 seconds=1
host-probe rc=0 seconds=38
measure rc=0 seconds=3211
summary rc=0 seconds=1
ratchet rc=0 seconds=0

scripts.tsv (script exit wall_s): non-zero rows
    | golden	1	250
    | entities	1	2765

VERDICT: FAIL
reason: scripts golden (exit 1) and entities (exit 1) failed under the tracer. coverage_tree.sh runs with '|| true', so the measure step reports rc=0 and the ratchet graded a measurement with two failing scripts. coverage.json was produced (totals: 99.7% covered, 127 missing lines); ratchet rc=0 on it. Cause of the entities exit is not in its log: its FAIL grep is empty and the log tail is all ok lines.

Last 40 lines of script-golden.log and script-entities.log follow (behind '    | ').
--- golden
    |   DIFF confidence_margins
    |          baseline_cost: 123.221414 -> 124.869053
    |          deferred_energy_cost: 16.149201 -> 17.053289
    |          dhw_heating_cost: 8.002513 -> 8.779495
    |          dhw_power_schedule: 21/96 values differ, first at index 0: 4.000723 -> 4.476287
    |          dhw_reasons: 81/96 values differ, first at index 1: idle -> idle_other_channel
    |          dhw_temp_trajectory: 90/97 values differ, first at index 7: 54.374706 -> 55.0
    |          ... and 13 more fields
    |   DIFF direct_flow_carnot
    |          baseline_cost: 116.240501 -> 119.921163
    |          buffer_temp_trajectory: length 0 -> 97
    |          compressor_starts: 5 -> 1
    |          deferred_energy_cost: 30.181856 -> 73.118862
    |          dhw_heating_cost: 8.173093 -> 9.10245
    |          dhw_power_schedule: 21/96 values differ, first at index 1: 1.742408 -> 2.258673
    |          ... and 17 more fields
    |   DIFF coord_minimal
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22; sensors.predictive_insight.extra_state_attributes.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263; sensors.space_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.space_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22; (+2 more)
    |   DIFF coord_dhw
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'setpoint': 48, 'cost_per_day': 3.29, 'meets_heaviest_window': False}; data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 5; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 14 -> 24; sensors.dhw_setpoint_advisor.extra_state_attributes.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'setpoint': 48, 'cost_per_day': 3.29, 'meets_heaviest_window': False}; sensors.predictive_insight.extra_state_attributes.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263; (+3 more)
    |   DIFF coord_two_zone
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 28.98 -> 28.75; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 5; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 15 -> 24; sensors.predictive_insight.extra_state_attributes.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263; sensors.space_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 5; sensors.space_heating_plan.extra_state_attributes.setup_topology.slots: length 15 -> 24; (+2 more)
    |   DIFF coord_grid_fee
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22; sensors.predictive_insight.extra_state_attributes.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263; sensors.space_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.space_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22; (+2 more)
    |   DIFF coord_all_features
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'setpoint': 48, 'cost_per_day': 3.29, 'meets_heaviest_window': False}; data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 5; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 18 -> 28; sensors.dhw_setpoint_advisor.extra_state_attributes.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'setpoint': 48, 'cost_per_day': 3.29, 'meets_heaviest_window': False}; sensors.predictive_insight.extra_state_attributes.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263; (+3 more)
    |   DIFF coord_pv_forecast_sensor
    |          sensors.dhw_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.dhw_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22; sensors.space_heating_plan.extra_state_attributes.sensor_advisor.candidates: length 6 -> 4; sensors.space_heating_plan.extra_state_attributes.setup_topology.slots: length 13 -> 22
    |   ok   config_flow
    | 
    | 56 of 57 GOLDEN SCENARIOS CHANGED
    | 
    | Read the diffs before re-recording. A change here is either a bug
    | or a deliberate behaviour change that should be justified in the
    | commit message; `--record` is meant to be a decision, not a reflex.
--- entities
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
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
    | 5 of 3340 ENTITY CHECKS FAILED
