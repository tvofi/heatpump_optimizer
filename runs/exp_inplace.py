"""Does a model whose params are changed in place walk the changed house? In place against a fresh model."""
import copy, numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
n = 8; w = WeatherSeries(outdoor_temps=np.full(n, -2.), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n))
s = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=20.5, slab_temperature=24., buffer_tank_temperature=40., outdoor_temperature=-2.)
def walk(m): r = m.simulate_trajectory(s, np.full(n, 2.), w, dt_hours=.25); return np.array([np.asarray(r[0])[-1], np.asarray(r[1])[-1]])
def step(m): z = m.simulate_step(s, 2., -2., dt_hours=.25); return np.array([z.room_temperature, z.slab_temperature])
for f, v in (("two_zone_enabled", False), ("house_heat_loss_scale", 1.5), ("upper_floor_heat_loss", .3), ("lower_floor_loss_ratio", 1.4), ("slab_thermal_mass", 4.), ("inter_zone_transfer", .8), ("mixing_valve_target", 19.), ("buffer_tank_volume", 100.), ("emitter_design_delta_t", 4.), ("radiator_power_fraction", .8), ("internal_gains", 1.5), ("emitter_evidence", 1.)):
    for vm in ("none", "manual"):
        p = ThermalParameters(two_zone_enabled=True, mixing_valve_mode=vm, mixing_valve_target=21., buffer_tank_volume=500.)
        if not hasattr(p, f): print(f, "absent"); break
        q = copy.deepcopy(p); setattr(q, f, v)
        for nm, g in (("walk", walk), ("step", step)):
            m = ThermalModel(copy.deepcopy(p)); old = g(m)
            try: setattr(m.params, f, v); got = g(m); d = np.abs(got-g(ThermalModel(copy.deepcopy(q)))).max(); moved = np.abs(g(ThermalModel(copy.deepcopy(q)))-old).max()
            except Exception as e: print(f"{f:26}{vm:7}{nm}: raises {type(e).__name__} {e}"); continue
            if d > 0: print(f"{f:26}{vm:7}{nm}: STALE by {d:.2e} K (the change itself moves {moved:.2e})")
print("done")
