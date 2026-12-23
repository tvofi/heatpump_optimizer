"""Real solves deciding three sentences. Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components."""
import dataclasses, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from datetime import datetime
import numpy as np
from profiles import solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

def solve(cfg=None, ext=None, target=21.0, day=21.0, night=19.5, setpoint=None, prices=None, off=None):
    c = {"heat_pump_max_power": 5.0, "dhw_enabled": False, "mixing_valve_mode": "none", **(cfg or {})}
    p = ThermalParameters.from_config(c)
    oc = OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=target, min_temp=17.0, max_temp=23.0,
                            comfort_temp_day=day, comfort_temp_night=night)
    o = HeatPumpOptimizer(ThermalModel(p), oc)
    n = 96
    pr = np.array([1.0 + 0.6 * np.sin(i / 96 * 4 * np.pi) for i in range(n)])
    st = ThermalState(room_temperature=20.5, slab_temperature=22.0, outdoor_temperature=-3.0,
                      upper_floor_temperature=20.5, lower_floor_temperature=20.5, dhw_temperature=50.0)
    return o.optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=np.full(n, -3.0),
                      start_time=datetime(2026, 1, 15), external_heat_kw=ext))

def energy(r): return float(np.sum(np.clip(r.power_schedule, 0, None))) * 0.25

which = sys.argv[1:] or ["ext", "target", "setpoint"]
if "ext" in which:
    ext = np.r_[np.full(8, 6.0), np.zeros(88)]
    a, b = solve(), solve(ext=ext)
    print("fire_planning_needs_valve", "FALSE" if energy(a) - energy(b) > 0.3 else "TRUE",
          f"mixing_valve none: planned kWh without/with a 2 h 6 kW free-heat forecast={energy(a):.2f}/{energy(b):.2f}; first 2 h {np.sum(a.power_schedule[:8])*.25:.2f}/{np.sum(b.power_schedule[:8])*.25:.2f}")
if "target" in which:
    out = {}
    for t in (19.0, 23.0):
        out[t] = float(np.mean(solve(target=t).room_temp_trajectory))
    d = float(np.mean(solve(day=23.0, night=23.0, target=23.0).room_temp_trajectory))
    print("target_is_held", "FALSE" if out[23.0] - out[19.0] < 2 else "TRUE",
          f"mean planned room at target_temperature 19/23 (comfort temps 21/19.5) = {out[19.0]:.2f}/{out[23.0]:.2f}; with comfort temps 23 = {d:.2f}")
if "setpoint" in which:
    out = {}
    for vol, draw, sp in ((200, 150, 55), (200, 150, 65), (500, 50, 65)):
        r = solve({"dhw_enabled": True, "dhw_tank_volume": vol, "dhw_daily_consumption": draw, "dhw_setpoint": sp,
                   "dhw_min_temperature": 45, "dhw_windows": "06:00-09:00, 18:00-22:00", "dhw_legionella_enabled": False})
        t = r.predictive_info.get("dhw_temp_trajectory") or getattr(r, "dhw_temp_trajectory", [])
        out[(vol, draw, sp)] = round(float(np.max(t[4:])), 1) if len(t) else None
    print("setpoint_is_heating_target", "FALSE" if out[(500, 50, 65)] < 63 else "TRUE", f"(litres, l/day, setpoint)->max planned tank temp={out}")
if "recovery" in which:
    # what the solve sees once recovery is active: the full floor from step 0, 6 h before the return
    p = ThermalParameters.from_config({"heat_pump_max_power": 5.0, "dhw_enabled": False, "mixing_valve_mode": "none"})
    oc = OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0)
    pr = np.ones(96); pr[:12] = 10.0
    st = ThermalState(room_temperature=16.0, slab_temperature=17.0, outdoor_temperature=-3.0, upper_floor_temperature=16.0, lower_floor_temperature=16.0)
    r = HeatPumpOptimizer(ThermalModel(p), oc).optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=np.full(96, -3.0), start_time=datetime(2026, 1, 15)))
    a, b = np.sum(r.power_schedule[:12]) * .25, np.sum(r.power_schedule[12:24]) * .25
    print("recovery_bought_cheapest", "FALSE" if a > 0.5 * b else "TRUE", f"room 16, floor 19 from step 0, price 10x for 3 h then 1x (return at 6 h): kWh bought in the 10x hours={a:.2f}, in the next 3 cheap hours={b:.2f}")
