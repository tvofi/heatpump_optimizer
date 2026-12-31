"""light_air_solve.py LO HI: whole solves of houses the form accepts, shipped bound against the bound taken by circuit (main's rule).
Each plan is then walked under the exact law: what the rooms really get. cwd = tree."""
import os, sys; lo, hi = map(int, sys.argv[1:3]); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import logging; logging.disable(50)
from datetime import datetime
import numpy as np
from heatpump_optimizer import const as C, thermal_model as tm, valve_store as vs, zone_physics as zp, emitters as em
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from profiles import solve_inputs
real = vs.direct_limits
def by_circuit(p, dt, *a, **k):
    x = real(p, dt, *a, **k); h = em.house_emitters(p)
    return x if h is None else x._replace(sure=min(x.ua, *[m / max(c.share * dt, 1e-6) for c, m in zip(h.circuits, h.masses)]) * (1 - 1e-9))
def exact(*a, **k): return real(*a, **k)._replace(sure=0.0)
def use(f):
    for m in (tm, vs, zp):
        if hasattr(m, "direct_limits"): m.direct_limits = f
E = [{"kind": "radiators"}, {"kind": "floor"}]; rows = [(m, kw, step, s) for m in (0.5, 1.0, 1.5, 3.0) for kw in (6.0, 9.0, 12.0) for step in (15, 30, 60) for s in range(2)]
for m, kw, step, seed in rows[lo:hi]:
    r = np.random.default_rng([9, seed]); n = 24 * 60 // step; clock = np.arange(n) * step / 60
    p = tm.ThermalParameters.from_config({"mixing_valve_mode": "none", "buffer_tank_volume": 0.0, "heat_pump_max_power": kw, **({"heat_pump_max_outlet_temp": float(os.environ["OUTLET"])} if "OUTLET" in os.environ else {}), "heat_pump_min_power": kw / 4, "dhw_enabled": False, "house_thermal_mass": m,
        "house_heat_loss_coefficient": .25, "slab_thermal_mass": 5.0, "slab_heat_transfer": .8, C.CONF_ZONE_EMITTERS: {"house": E, "lower": E}})
    price = np.repeat(r.choice([.4, 1., 2.5], 24), 60 // step); out = float(os.environ.get('MEAN', -6)) + 4 * np.sin((clock - 9) / 12 * np.pi); st = tm.ThermalState(room_temperature=21., slab_temperature=24., buffer_tank_temperature=30.)
    got = {}
    for name, f in (("shipped", real), ("circuit", by_circuit)):
        use(f); o = HeatPumpOptimizer(tm.ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=step))
        res = o.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=out, wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=datetime(2026, 1, 15)))
        pw = np.asarray(res.power_schedule, float); use(exact); w = tm.WeatherSeries(outdoor_temps=out)
        t = tm.ThermalModel(p).simulate_trajectory_batch(st, pw[None], w, dt_hours=step / 60); said = np.asarray(res.room_temp_trajectory, float); true = np.asarray(t["room"])[0]
        got[name] = (float(np.max(np.abs(said[-len(true):] - true))), float(true.min()), float(np.sum(pw * price) * step / 60), float(np.sum(np.asarray(t["refused"])[0]) * step / 60), float(pw.max()))
    use(real); a, b = got["shipped"], got["circuit"]
    print(f"{m:.1f} kWh/K {kw:.0f} kW {step} min seed {seed} | shipped: plan off by {a[0]:.2f} K, coldest {a[1]:.2f}, money {a[2]:.2f}, refused {a[3]:.2f} kWh, top {a[4]:.1f} kW | by circuit: {b[0]:.2f} K, {b[1]:.2f}, {b[2]:.2f}, {b[3]:.2f}" + ("  <<" if a[0] > b[0] + .05 or abs(a[2] - b[2]) > .05 else ""), flush=True)
