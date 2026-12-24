VERDICT: PART-PASS measure-and-ratchet

head=139858e66b6d99e83b0952e17694190f6b140898
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=214877f9d737c236e9189c6f5ceff019853a7cc7
job=ciproxy-batchb-139858e6-coverage (coverage measuring step as .github/workflows/tests.yml; then tests/coverage_ratchet.py)

Planned commands (rc):
== checkout rc=0
== install-ci rc=0
== install-coverage rc=0
== host-probe rc=0
== measure-tree-rc-ignored rc=0
== coverage-json-present rc=0
grader/budgets unchanged vs main: 0
== ratchet rc=0

Scripts with rc other than 0: golden rc=1

== failed-golden.log (last 40 lines, each behind '    | ')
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
== FAIL lines with 3 after each:
Measure: every script measured (no base cache on this box). Script rc other than 0 are in logs/failed-*.log.
The measuring step's rc is recorded but the CI job does not judge it; the coverage JSON is what the ratchet reads.
The ratchet ran from the head's copy of tests/coverage_ratchet.py; steps.log records whether it matches main.
