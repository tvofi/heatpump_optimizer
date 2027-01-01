INCOMPLETE
Review of 20957512e7bdebd43e19da6d48e842a208ad6b78 in progress; heading to request_changes.
Blocking finding, cause being confirmed: where a main fuse caps the hot-water charge under half of the pump's maximum (2.1 kW of 5), a running charge is counted as idle (`solve_lead.hot_water_off`, `p_max / 2`), so each slow plan stops it when it lands. 200 l tank at 44 °C, 8-minute solves from the quarter's start, 3 hours: 180 min under 45 °C here, 18 on the merge base; 11 hot-water starts against 3; 39.2 °C at 18:00 against 52.1.
The reported fault itself is repaired in uncapped houses; 20-second solves give the same plans in nine houses, largest difference 0.0.
Point 6: clean with main, emitter-jump, buffer-rate, setpoint-climb; conflict with floor-reason in tests/features_plan.py only (two sections appended at one place).
