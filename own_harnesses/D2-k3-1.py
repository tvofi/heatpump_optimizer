"""V2 own harness for D2-k3-1 (independent of the finder's harness logic).

Metric (one line): per house (space-only and DHW path), the share of the approach's
extra energy cost that predicted_cost books:
    booked_share = (predicted_cost(approach) - C_ship) / (C_recv - C_ship)
where C_ship = sum(price*(space+dhw))*dt over the published schedules and
C_recv = the same over the production received draw
(optimizer._shipped_and_received(opt, space, dhw, None)[2], the array the objective prices).
Consistent booking on both paths reads booked_share == 1 (or both == 0);
the finder's claim reads space ~0, dhw ~1. No PV, so pricing is linear.

--perturb : opt._approach forced to None inside _shipped_and_received (received == shipped);
            C_recv is then recomputed with the real approach via runs.received directly.
Run (repo root): PYTHONPATH=tests/hastub python3 SCR/own/D2-k3-1.py [--perturb]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import dataclasses
from datetime import datetime, timezone
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np

from heatpump_optimizer import optimizer as optmod, runs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import house, solve_inputs

PERTURB = "--perturb" in sys.argv
N = 96
t0 = datetime(2026, 12, 3, 0, 0, tzinfo=timezone.utc)
i = np.arange(N)
prices = 0.6 + 1.2 * (np.sin(2 * np.pi * (i - 30) / N) ** 2) + np.where((i >= 28) & (i < 80), 0.3, 0.0)
outs = -6.0 + 3.0 * np.sin(2 * np.pi * (i - 40) / N)

real_sr = optmod._shipped_and_received


def sr_flat(opt, space, dhw, avail, descent=None):
    saved = opt._approach
    opt._approach = None
    try:
        return real_sr(opt, space, dhw, avail, descent)
    finally:
        opt._approach = saved


def run(dhw: bool, approach_kind: str):
    p = ThermalParameters.from_config(house(two_zone=False))
    p.dhw_enabled = dhw
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0))
    pmax = float(p.max_electrical_power)
    if approach_kind == "entry2":   # two 5-min bins at p_max entry, no ramp
        appr = runs.Approach(np.array([pmax, pmax]), np.array([]), 0.0, 5.0 / 60.0)
    else:                            # entry 0.8 p_max for 15 min, short ramp 0.25 p_max
        appr = runs.Approach(np.array([0.8 * pmax] * 3), np.array([0.25 * pmax]), 0.0, 5.0 / 60.0)
    st = ThermalState(room_temperature=20.5, slab_temperature=22.5, outdoor_temperature=float(outs[0]),
                      dhw_temperature=50.0, buffer_tank_temperature=35.0)
    inp = solve_inputs(initial_state=st, prices=prices, outdoor_temps=outs, start_time=t0)
    inp = dataclasses.replace(inp, approach=appr)
    ctx = mock.patch.object(optmod, "_shipped_and_received", sr_flat) if PERTURB else None
    if ctx:
        ctx.start()
    try:
        r = opt.optimize(inputs=inp)
        sp = np.asarray(r.power_schedule, float)
        dh = np.asarray(r.dhw_power_schedule, float) if r.dhw_power_schedule else None
        if PERTURB:
            recv = np.asarray(runs.received(sp, 0.0 if dh is None else dh, appr, dt=0.25, p_max=pmax), float)
        else:
            recv = np.asarray(optmod._shipped_and_received(opt, sp, dh, None)[2], float)
    finally:
        if ctx:
            ctx.stop()
    pr = np.asarray(r.prices, float)
    tot_d = np.zeros(N) if dh is None else dh
    c_ship = float(np.sum(pr * (sp + tot_d)) * 0.25)
    c_recv = float(np.sum(pr * (recv + tot_d)) * 0.25)
    pc = float(r.predicted_cost)
    share = (pc - c_ship) / (c_recv - c_ship) if abs(c_recv - c_ship) > 1e-9 else float("nan")
    path = "dhw" if dh is not None else "space"
    print(f"CASE path={path} approach={approach_kind} pv=none predicted={pc:.6f} C_ship={c_ship:.6f} "
          f"C_recv={c_recv:.6f} extra={c_recv - c_ship:.4f} ({100*(c_recv-c_ship)/c_ship:.2f}%) booked_share={share:.4f} "
          f"status={r.status}")
    return path, share


res = []
for dhw in (False, True):
    for kind in ("entry2", "entry_ramp"):
        res.append(run(dhw, kind))
print(f"RESULT perturb={PERTURB} shares=" + ", ".join(f"{p}:{s:.4f}" for p, s in res))
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
