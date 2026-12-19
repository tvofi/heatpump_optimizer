"""V2 own harness for D2-k3-4 (single-zone throttled buffer outside the settled store).

Metric (one line): per single 24 h solve, telescope residual of the settlement over the whole plan,
    resid = sum_i settlement_schedule[i].stored_kw_th*dt - [C_room*dRoom + C_slab*dSlab + C_buf*dBuf]
with dX = trajectory[n] - trajectory[0] of the published room/slab/buffer trajectories and C the
model's thermal masses (kWh_th/K). Complete store: resid = 0. Also reported: resid / (C_buf*dBuf).
Cases: single-zone valved (manual) house, buffer start 55 C (above curve) and 35 C; two-zone
valved twin and single-zone unvalved as controls; a flat-price arm.
--perturb: HeatPumpOptimizer._stored_thermal_energy wrapped to add buffer_tank_thermal_mass*T_buf
in the single-zone branch.
Run (repo root): PYTHONPATH=tests/hastub python3 SCR/own/D2-k3-4.py [--perturb]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from datetime import datetime, timezone
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import house, solve_inputs

PERTURB = "--perturb" in sys.argv
N = 96
i = np.arange(N)
PR = 0.8 + 1.0 * np.sin(2 * np.pi * (i - 30) / N) ** 2
OUT = -5.0 + 3.0 * np.sin(2 * np.pi * (i - 40) / N)
t0 = datetime(2026, 12, 5, tzinfo=timezone.utc)

real = HeatPumpOptimizer._stored_thermal_energy


def with_buffer(self, state, *a, **k):
    v = real(self, state, *a, **k)
    p = self.model.params
    if not p.two_zone_enabled:
        v += p.buffer_tank_thermal_mass * state.buffer_tank_temperature
    return v


def case(label, two_zone, mode, buf0, flat=False):
    cfg = house(two_zone=two_zone, buffer_tank_volume=750.0, buffer_max_temperature=60.0,
                topology_layout="valve_upper_direct_slab" if two_zone else "single_tank_valve")
    if mode:
        cfg.update(mixing_valve_mode=mode, mixing_valve_target=30.0)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0))
    st = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=float(OUT[0]),
                      upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=buf0)
    prices = np.full(N, float(PR.mean())) if flat else PR
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=prices, outdoor_temps=OUT, start_time=t0))
    booked = sum(s["stored_kw_th"] for s in r.settlement_schedule) * 0.25
    if p.two_zone_enabled:
        bld = (p.slab_thermal_mass * (r.slab_temp_trajectory[-1] - r.slab_temp_trajectory[0])
               + p.upper_floor_thermal_mass * (r.upper_temp_trajectory[-1] - r.upper_temp_trajectory[0])
               + p.lower_floor_thermal_mass * (r.lower_temp_trajectory[-1] - r.lower_temp_trajectory[0]))
    else:
        bld = (p.slab_thermal_mass * (r.slab_temp_trajectory[-1] - r.slab_temp_trajectory[0])
               + p.room_thermal_mass * (r.room_temp_trajectory[-1] - r.room_temp_trajectory[0]))
    bt = r.buffer_temp_trajectory
    dbuf = p.buffer_tank_thermal_mass * (bt[-1] - bt[0]) if bt else 0.0
    resid = booked - (bld + dbuf)
    print(f"CASE {label}: layout={p.topology_layout} two_zone={p.two_zone_enabled} mode={p.mixing_valve_mode} "
          f"buf={bt[0] if bt else float('nan'):.2f}->{bt[-1] if bt else float('nan'):.2f} C_buf={p.buffer_tank_thermal_mass:.4f} "
          f"booked={booked:+.4f} building={bld:+.4f} buffer={dbuf:+.4f} resid={resid:+.4f} kWh_th "
          f"resid/buffer={resid / dbuf if abs(dbuf) > 1e-9 else float('nan'):+.4f}")
    return resid


ctx = mock.patch.object(HeatPumpOptimizer, "_stored_thermal_energy", with_buffer) if PERTURB else None
if ctx:
    ctx.start()
res = {
    "sz_manual_55": case("single-zone manual buf55", False, "manual", 55.0),
    "sz_manual_35": case("single-zone manual buf35", False, "manual", 35.0),
    "sz_smartwrite_55": case("single-zone smart_write buf55", False, "smart_write", 55.0),
    "sz_manual_55_flat": case("single-zone manual buf55 flat", False, "manual", 55.0, flat=True),
    "tz_manual_55": case("two-zone manual buf55 (control)", True, "manual", 55.0),
    "sz_none_55": case("single-zone unvalved buf55 (control)", False, None, 55.0),
}
if ctx:
    ctx.stop()
print(f"RESULT perturb={int(PERTURB)} " + " ".join(f"{k}={v:+.4f}" for k, v in res.items()))
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
