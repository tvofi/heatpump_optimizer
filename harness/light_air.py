"""light_air.py: heat the skipping bound lets through against the exact emitter law, over the air masses the form accepts. cwd = tree.
Exact = the same walk with StepLimits.sure at 0, so the law is asked at every step with pump heat."""
import sys; sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import numpy as np
from heatpump_optimizer import thermal_model as tm, valve_store as vs, zone_physics as zp, const as C
real = vs.direct_limits
def exact(*a, **k): return real(*a, **k)._replace(sure=0.0)
def walk(f, p, s, power, w, dt):
    for m in (tm, vs, zp):
        if hasattr(m, "direct_limits"): m.direct_limits = f
    try: r = tm.ThermalModel(p).simulate_trajectory_batch(s, power, w, dt_hours=dt)
    finally:
        for m in (tm, vs, zp):
            if hasattr(m, "direct_limits"): m.direct_limits = real
    return {k: np.asarray(v, float) for k, v in r.items() if v is not None}
E = [{"kind": "radiators"}, {"kind": "floor"}]
print("air kWh/K | floors | max pump kW | walks | walks that differ | most refused heat missed, kW | most room error, K | control: exact against exact")
for two, masses in ((False, (0.5, 1.0, 2.0, 3.0, 10.0)), (True, (0.25, 0.5, 1.0, 2.0, 3.0, 8.0))):
    for m in masses:
        for kw in (3.0, 6.0, 12.0):
            n = bad = 0; q = k = c = 0.0; two_circuits = 0
            for t in range(24):
                r = np.random.default_rng([5, t]); dt = float(r.choice([.25, .5, 1.]))
                cfg = {"mixing_valve_mode": "none", "buffer_tank_volume": 0.0, "heat_pump_max_power": kw, "dhw_enabled": False, "house_heat_loss_coefficient": float(r.uniform(.08, .3)),
                       "slab_thermal_mass": float(r.uniform(2, 8)), "slab_heat_transfer": float(r.uniform(.3, 1.2)), C.CONF_ZONE_EMITTERS: {z: E for z in (("upper", "lower") if two else ("house", "lower"))}}
                cfg |= {"two_zone_mode": "on", "upper_floor_thermal_mass": m, "lower_floor_thermal_mass": m} if two else {"house_thermal_mass": m}
                if t % 2: cfg["heat_pump_max_outlet_temp"] = float(r.choice([45., 55.]))
                p = tm.ThermalParameters.from_config(cfg); circ = vs._valve_draw_circuits if False else None
                s = tm.ThermalState(room_temperature=20.5, slab_temperature=float(r.uniform(21, 28)), upper_floor_temperature=20.5, lower_floor_temperature=20.5, buffer_tank_temperature=30.)
                power = r.uniform(.2, 1., (4, 24)) * kw; w = tm.WeatherSeries(outdoor_temps=r.uniform(-12, 5, 24))
                a, b, z = walk(real, p, s, power, w, dt), walk(exact, p, s, power, w, dt), walk(exact, p, s, power, w, dt); n += 1
                d = {x: float(np.max(np.abs(a[x] - b[x]))) for x in a if a[x].size}; c = max(c, max(float(np.max(np.abs(z[x] - b[x]))) for x in b if b[x].size))
                bad += max(d.values()) > 1e-6
                q = max([q] + [v for x, v in d.items() if "refus" in x]); k = max([k] + [v for x, v in d.items() if x in ("room", "upper", "lower")])
            print(f"{m:5.2f} | {2 if two else 1} | {kw:4.0f} | {n} | {bad} | {q:.3f} | {k:.3f} | {c:.1e}", flush=True)
print("keys", list(a), "zone emitters", p.zone_emitters)
