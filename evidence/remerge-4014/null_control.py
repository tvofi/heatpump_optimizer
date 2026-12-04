"""Null control: a non-combi branched solve and a combi unbranched solve, dumped for a byte compare."""
import json, sys
import numpy as np
from datetime import datetime, timezone
sys.path[:0] = ["tests", "custom_components"]
import heatpump_optimizer.optimizer as om
from profiles import solve_inputs

S = np.arange(96)
branches = []
real = om._lowest_arm
def spy(opt, through, branch):
    branches.append(branch)
    return real(opt, through, branch)
om._lowest_arm = spy
out = {}
for name, kw in (
    ("noncombi_none_valve", dict(mixing_valve_mode="none", buffer_tank_volume=750.0)),
    ("noncombi_none_valve_clamp", dict(mixing_valve_mode="none", buffer_tank_volume=750.0)),
    ("combi_smart_write", dict(mixing_valve_mode="smart_write", buffer_tank_volume=504.0,
                               dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85,
                               combi_potable_volume_l=40.0, dhw_tank_volume=200.0)),
):
    for phase in (0, 30, 60):
        branches.clear()
        p = om.ThermalParameters(dhw_enabled=True, min_electrical_power=1.5, max_electrical_power=5.5, **kw)
        cfg = om.OptimizationConfig(cycling_cost=0.3, clamp_planned_levels=name.endswith("clamp"))
        cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
        opt = om.HeatPumpOptimizer(om.ThermalModel(p), cfg)
        o = -2.0 + 3.0 * np.sin(2 * np.pi * (S - 50) / 96.0)
        r = opt.optimize(inputs=solve_inputs(
            initial_state=om.ThermalState(room_temperature=20.5, upper_floor_temperature=20.5,
                lower_floor_temperature=20.5, slab_temperature=21.0, outdoor_temperature=float(o[0]),
                buffer_tank_temperature=45.0, dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
            prices=1.3 + 0.9 * np.sin(2 * np.pi * (S - phase) / 96.0), outdoor_temps=o,
            start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
        out[f"{name}@{phase}"] = dict(
            branches=list(branches), power=r.power_schedule, dhw=r.dhw_power_schedule,
            objective=r.objective_value, status=r.status, fraction=r.combi_dhw_fraction,
            dhw_cost=r.dhw_heating_cost, predicted=r.predicted_cost, baseline=r.baseline_cost,
            breach=r.predictive_info.get("power_cap_breach_c"))
json.dump(out, open(sys.argv[1], "w"), sort_keys=True, default=float)
print(sys.argv[1], {k: (v["branches"], v["fraction"]) for k, v in out.items()})
