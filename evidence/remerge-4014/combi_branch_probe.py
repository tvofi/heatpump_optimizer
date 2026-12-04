"""#4014 remerge: does a combi store's first solve branch, and which fraction does each arm leave?

Run from a checkout root: PYTHONPATH=tests/hastub python3 <this file>
Part 1: production as is (combi stores need a throttling valve): prints each _lowest_arm call's branch flag.
Part 2: branch forced at _optimize_with_dhw: prints each arm's objective and the fraction it leaves,
then the fraction the solve kept ('final').
"""
import dataclasses
import sys
from datetime import datetime, timezone

import numpy as np

sys.path[:0] = ["tests", "custom_components"]
import heatpump_optimizer.optimizer as om  # noqa: E402
from profiles import solve_inputs  # noqa: E402

S = np.arange(96)
real = om._lowest_arm
seen = []


def spy(opt, through, branch):
    def t(arm, first):
        r = through(arm, first)
        seen.append((arm, float(r.objective_value), opt._combi_dhw_fraction))
        return r
    out = real(opt, t, branch)
    seen.append(("final", branch, opt._combi_dhw_fraction))
    return out


def solve(valve, phase):
    seen.clear()
    p = om.ThermalParameters(
        dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85, combi_potable_volume_l=40.0,
        buffer_tank_volume=504.0, mixing_valve_mode=valve, dhw_enabled=True, dhw_tank_volume=200.0,
        min_electrical_power=1.5, max_electrical_power=5.5)
    cfg = om.OptimizationConfig(cycling_cost=0.3)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
    opt = om.HeatPumpOptimizer(om.ThermalModel(p), cfg)
    out = -2.0 + 3.0 * np.sin(2 * np.pi * (S - 50) / 96.0)
    r = opt.optimize(inputs=solve_inputs(
        initial_state=om.ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.0, outdoor_temperature=float(out[0]), buffer_tank_temperature=45.0,
            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
        prices=1.3 + 0.9 * np.sin(2 * np.pi * (S - phase) / 96.0), outdoor_temps=out,
        start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
    print(valve, phase, seen, "published", r.combi_dhw_fraction)


om._lowest_arm = spy
for valve in ("smart_write", "smart_read", "manual"):
    solve(valve, 30)
print("--- forced branch")
owd = om.HeatPumpOptimizer._optimize_with_dhw
om.HeatPumpOptimizer._optimize_with_dhw = (
    lambda self, h, planner: owd(self, dataclasses.replace(h, branch_descents=True), planner))
for phase in (30, 0, 60, 80):
    solve("smart_write", phase)
