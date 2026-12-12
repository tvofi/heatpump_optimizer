"""Reviewer's probe: separate-store and combi rows that breach (cold tank), priced vs unpriced."""
import sys, hashlib, dataclasses
from datetime import datetime, timezone
import numpy as np
import heatpump_optimizer.optimizer as om
from profiles import solve_inputs
sys.path.insert(0, "dev/audit/harnesses")
import r11_d0_combi_dhw_breach_price as hz

def solve(plant, out_c, tank_c, unpriced):
    real = om.hot_water_breach_cost
    if unpriced: om.hot_water_breach_cost = lambda *a: 0.0
    opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**hz._MOD, **plant})),
                               om.OptimizationConfig(clamp_planned_levels=True))
    n, real_lo, real_owd, arms = opt.config.n_steps, om._lowest_arm, opt._optimize_with_dhw, []
    def lowest(o, through, branch):
        arms.append([])
        def seen(arm, first):
            got = through(arm, first)
            arms[-1].append((round(float(got.objective_value), 3), round(hz._short(got.kept[1], got.walk[4]), 3)))
            return got
        return real_lo(o, seen, branch)
    opt._optimize_with_dhw = lambda h, planner: real_owd(dataclasses.replace(h, branch_descents=True), planner)
    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c, dhw_temperature=tank_c)
    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
    om._lowest_arm = lowest
    try:
        res = opt.optimize(inputs=inputs)
    finally:
        om._lowest_arm = real_lo; om.hot_water_breach_cost = real
    dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
    blob = np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()
    return hashlib.sha256(blob).hexdigest()[:16], arms, float(res.predicted_cost), res.predictive_info.get("dhw_floor_breach_c")

ROWS = [
  ("separate store, cold tank 15C, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}, -10.0, 15.0),
  ("separate store, cold tank 15C, 750 l buffer valve", {"dhw_enabled": True, "dhw_tank_volume": 300.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, -10.0, 15.0),
  ("separate store, two zones, cold tank", {"dhw_enabled": True, "dhw_tank_volume": 300.0, "two_zone_enabled": True}, -10.0, 15.0),
  ("combi no buffer, cold tank", {**hz._COMBI, "buffer_tank_volume": 0.0}, -10.0, 15.0),
]
for name, plant, out_c, tank in ROWS:
    a = solve(plant, out_c, tank, False); b = solve(plant, out_c, tank, True)
    print(name); print("  priced  ", a); print("  unpriced", b); print("  same plan:", a[0] == b[0])
