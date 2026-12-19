"""V2 own harness for D2-k3-5 (unvalved two-zone buffer booked but not published).

Metric (one line): per single solve, the step-0 residual
    r0 = settlement_schedule[0].stored_kw_th*dt - dS_published,
dS_published = change over step 0 of the same stores computed from what the result publishes
(room/slab/upper/lower trajectories; buffer from buffer_temp_trajectory, or held constant when it
is empty -- the level coordinator.tank_levels then returns for the next cycle, checked here by
calling it with no probe). Projected daily drift = 96*r0 (a re-solve every 15 min books r0 each
interval while the seeded state never moves the buffer). Cases: buffer 40 C and 30 C, two price
shapes (r0 must be price-independent if it is the buffer's standby part), valved twin as control.
--perturb: optimizer._float_list publishes every list (buffer trajectory published unvalved).
Run (repo root): PYTHONPATH=tests/hastub python3 SCR/own/D2-k3-5.py [--perturb]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.coordinator import tank_levels
from heatpump_optimizer.inputs import InputReading
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import house, solve_inputs

PERTURB = "--perturb" in sys.argv
N = 96
i = np.arange(N)
SHAPES = {"peaky": 0.7 + 1.1 * np.sin(2 * np.pi * (i - 20) / N) ** 2,
          "flat": np.full(N, 1.1)}
OUT = -2.0 + 2.5 * np.sin(2 * np.pi * (i - 50) / N)
t0 = datetime(2026, 12, 8, 6, 0, tzinfo=timezone.utc)
no_probe = InputReading(key="buffer_tank_temperature", entity_id=None, problem="not configured")
no_dhw = InputReading(key="dhw_temperature", entity_id=None, problem="not configured")


def case(mode, buf0, shape, vol=750.0):
    cfg = house(two_zone=True, buffer_tank_volume=vol, buffer_max_temperature=60.0,
                topology_layout="two_tank_4way" if mode is None else "valve_upper_direct_slab")
    if mode:
        cfg.update(mixing_valve_mode=mode, mixing_valve_target=30.0)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0))
    st = ThermalState(room_temperature=21.0, slab_temperature=23.5, outdoor_temperature=float(OUT[0]),
                      upper_floor_temperature=21.0, lower_floor_temperature=20.8, buffer_tank_temperature=buf0)
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=SHAPES[shape], outdoor_temps=OUT, start_time=t0))
    booked = r.settlement_schedule[0]["stored_kw_th"] * 0.25
    dS = (p.slab_thermal_mass * (r.slab_temp_trajectory[1] - r.slab_temp_trajectory[0])
          + p.upper_floor_thermal_mass * (r.upper_temp_trajectory[1] - r.upper_temp_trajectory[0])
          + p.lower_floor_thermal_mass * (r.lower_temp_trajectory[1] - r.lower_temp_trajectory[0]))
    bt = r.buffer_temp_trajectory
    if bt:
        dS += p.buffer_tank_thermal_mass * (bt[1] - bt[0])
    _d, seed = tank_levels(False, no_dhw, no_probe, r, t0 + timedelta(minutes=15))
    r0 = booked - dS
    print(f"CASE vol={vol} layout={p.topology_layout} mode={p.mixing_valve_mode} buf0={buf0} prices={shape} published_buf_len={len(bt)} "
          f"next_seed={seed} booked0={booked:+.5f} dS_pub={dS:+.5f} r0={r0:+.5f} kWh_th daily_96xr0={96 * r0:+.4f}")
    return r0


ctx = mock.patch.object(O, "_float_list", lambda values, keep=True: [float(v) for v in values] if values is not None else []) if PERTURB else None
if ctx:
    ctx.start()
out = {}
for buf0 in (40.0, 30.0):
    for shape in ("peaky", "flat"):
        out[f"none_{int(buf0)}_{shape}"] = case(None, buf0, shape)
out["manual_40_peaky"] = case("manual", 40.0, "peaky")
out["none_40_peaky_vol35_default"] = case(None, 40.0, "peaky", vol=35.0)
out["none_40_peaky_vol200"] = case(None, 40.0, "peaky", vol=200.0)
if ctx:
    ctx.stop()
print(f"RESULT perturb={int(PERTURB)} " + " ".join(f"{k}:daily={96 * v:+.4f}" for k, v in out.items()))
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
