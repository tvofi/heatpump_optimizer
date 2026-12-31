No house has a fault that keeps the tag: 0 of the 165 breadth houses and 0 of the 30 curated houses.

# all-houses-v12

Head e8abc421c1b92c34d0c03020c4e1b03354bd2833, compared with main dfbf802919 and v11.3.5. Python 3.14.7, numpy 2.5.5, 4 cores, one thread per house.

## 1. What ran
- 165 breadth houses (the list has numbers 0 to 164, not 0 to 162), 30 curated houses, 6 refused fixtures, 55 combi rows over 24 h, both combi checks and the 16 cooling cases: all finished.
- Houses ran through `_run_job_worker`, one process each. The driver kept the log and warnings the worker switches off; a planted warning and a planted error were both recorded.
- Not run: the wood, assistant, set-up and options flows; this test drives the coordinator only.

## 2. Faults apart from `refused`
None at the head: every run of every house (as set, colder rerun, twin) has status optimal, three cycles with a solve in each, finite power, nothing over the maximum or a cap, no form error, no exception, no logged traceback, no numeric warning. The combi and cooling checks pass.

Main and v11.3.5 were run on 16 jobs, not on all: houses 30 and 72 and the 14 with a solve over 30 s.
- Houses 30 and 72 get no plan on both (the known ValueError). Both plan at the head.
- Slow solves are not new. Longest solve / longest cycle, processor seconds:

| house | e8abc421c1 | main | v11.3.5 |
|---|---|---|---|
| house:030 | 14 / 24 | 1 / 1 no plan | 1 / 1 no plan |
| house:072 | 21 / 21 | 4 / 4 no plan | 4 / 4 no plan |
| house:028 | 79 / 145 | 82 / 142 | 85 / 147 |
| house:087 | 98 / 167 | 84 / 149 | 84 / 144 |
| house:133 | 58 / 58 | 60 / 60 | 59 / 59 |
| house:070 | 58 / 105 | 61 / 117 | 62 / 118 |
| house:122 | 54 / 96 | 65 / 120 | 67 / 115 |
| house:108 | 39 / 39 | 54 / 54 | 55 / 55 |
| house:109 | 45 / 88 | 62 / 118 | 66 / 118 |
| cur:stv_small_no_dhw | 32 / 32 | 23 / 23 | 27 / 27 |
| cur:edge_stv_small_quiet_hours | 32 / 32 | 20 / 20 | 20 / 21 |
| cur:edge_stv_hybrid_low_cap_peak | 41 / 41 | 100 / 100 | 103 / 103 |
| house:124 | 34 / 34 | 35 / 35 | 39 / 40 |
| house:152 | 30 / 30 | 34 / 34 | 36 / 36 |
| house:024 | 34 / 34 | 36 / 36 | 37 / 37 |
| house:129 | 39 / 39 | 49 / 49 | 48 / 48 |

The 14 slow houses together took 3807 s at the head, 4276 s on main and 4245 s on v11.3.5. House 87 and two curated houses are slower than on main (98 against 84 s, 32 against 23 s, 32 against 20 s); these are single runs. The median solve is 1.0 s and the longest 98 s; the program stops a solve at 1800 s. A Raspberry Pi was not measured.

## 3. `refused`
Every breadth house prints it and no curated house does. 36 keys are named. In each of the 195 houses a feature that is off, a source that goes first, or a form or event explains every named key (0 left over, evidence/gates.txt). No setting a user can set was found that does nothing. The breadth list stores settings without switching their feature on.

`valve_curve_shift_k` (4 houses) is measured by the program each cycle and is not a stored setting, so the test compares it with nothing. No key was unstored (`ec_diff`), unknown, or different in the optimizer settings or caps.

| key | houses | why it is not read there | shown to work |
|---|---|---|---|
| open_window_relax_enabled | 165 | event: open window | probe: on widens the floor by 1 K, off does not |
| away_enabled | 165 | old key: migration removes it, no form shows it | no use; removed by migration |
| system_identification_enabled | 165 | event: identification armed | by reading only: sysid.arm_refusal refuses when off |
| dhw_combi_tank_type | 165 | acts when the form is saved | code and tests/config_flow_steps.py: a changed type writes the two numbers the model reads |
| peak_guard_enabled | 165 | read at set-up, which the test skips | probe: on listens to the power sensor, off does not |
| building_preset_enabled | 165 | acts when the form is saved | probe: derives heat loss, masses and slab transfer |
| outage_recovery_enabled | 165 | event: restart after an outage | tests/features.py checks it on and off |
| tibber_token | 153 | a price entity is used | read in curated houses |
| grid_fee_rules | 148 | fee mode is not rules | read in houses with the mode on |
| mixing_valve_write_target_kind | 133 | valve not written | probe: read when its feature is on |
| grid_fee_fixed | 125 | fee mode none | read in houses with the mode on |
| space_setpoint_unit | 113 | no setpoint entity or pump not controlled | probe: read when its feature is on |
| dhw_quantile_targets_enabled | 110 | no hot-water schedule | read in houses with a schedule |
| heat_curve_target_kind | 95 | no heat-curve entity | read in houses with the entity |
| space_setpoint_low_limit_entity | 88 | test gives the setpoint entity the state 'off' | probe: read when its feature is on |
| room_source_a_surface_entity | 87 | no room source of that kind | probe: read when its feature is on |
| upper_fan_entity | 86 | no fan convectors | probe: read when its feature is on |
| space_setpoint_high_limit_entity | 85 | test gives the setpoint entity the state 'off' | probe: read when its feature is on |
| room_source_b_surface_entity | 84 | no room source of that kind | probe: read when its feature is on |
| lower_fan_entity | 84 | no fan convectors | probe: read when its feature is on |
| room_source_a_power_entity | 83 | no room source of that kind | probe: read when its feature is on |
| room_source_b_flag_entity | 82 | no room source of that kind | probe: read when its feature is on |
| hybrid_source_availability_entity | 81 | hybrid source off | probe: read when its feature is on |
| room_source_b_power_entity | 77 | no room source of that kind | probe: read when its feature is on |
| room_source_a_flag_entity | 75 | no room source of that kind | probe: read when its feature is on |
| pv_forecast_entities | 73 | PV off | read in houses with PV |
| house_return_temp_entity | 73 | the three house probes are not all there | probe: read when its feature is on |
| scenario_entity | 72 | scenario source not external | probe: read when its feature is on |
| flow_meter_entity | 71 | another heat meter goes first, or no pair of temperatures | probe: read when its feature is on |
| hybrid_source_cost_entity | 71 | hybrid source off | probe: read when its feature is on |
| pv_production_entity | 69 | PV off | read in houses with PV |
| mixing_valve_write_entity | 55 | valve mode is not smart_write | probe: read when its feature is on |
| heat_pump_thermal_power_entity | 36 | heat energy meter goes first | read in houses without the energy meter |
| house_flow_meter_entity | 27 | same, and no loop check | probe: read when its feature is on |
| house_supply_temp_entity | 21 | same, or a valve outlet probe goes first | probe: read when its feature is on |
| pv_export_price | 11 | an export price entity is used | read in houses with PV |

Setpoint limits: the test gives the setpoint entity the state "off". With a number there the limits are read, and limits of 25 to 30 changed the write. A few houses do read them (3 low, 5 high); I did not trace why.

## 4. Divide by zero
It cannot change a plan. House 72 prints it on main and v11.3.5 (526 times, dhw_charges.py:408); no job at the head prints it. A zero rise gives an infinite share, or none when the room is zero too, and neither counts as a fill. On main, house 72 with the division guarded returned the same 8138 results bit for bit. An arm made wrong on purpose returned others, so the comparison can see a change. House 72 has no plan on main for the other reason, so what is compared is this function's results, not a finished plan.

## 5. Repairs
Program: none needed, so refs/heads/handoff-wip/r12-all-houses was not made.

Test, for round 13: evidence/round13-setup_outcomes.patch, applies to the head and to main.
1. A missing plan is red. Today houses 30 and 72 on main end with status `not_run` and the test says only `refused`.
2. `refused` names its keys, and leaves out settings whose feature is off and `valve_curve_shift_k`.
3. The night runs in 4 processes and prints each house as it ends. The jobs took 10328 processor seconds (172 min) here against a limit of 120 min, so one process cannot finish; four took 45 min here, without the reach recording.

Tried: self-test passes (89 arms). On houses 30, 72, 95, 113 and two curated ones the night path ends green at the head, and red on main for houses 30 and 72 only. The whole patched night was not run; the same rules replayed over all 195 stored results give 0 red at the head.

Left for round 13: feed numbers to the setpoint entity and its limits, and add houses with the hybrid source, room sources, fans, external scenario and smart_write on.

Evidence: evidence/*.jsonl (every result), drive.py (driver), probe.py and switches.py (probes), div.py (division).
