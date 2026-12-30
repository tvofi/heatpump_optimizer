"""Two-zone and one-zone houses with no valve: balance with the loss over the step; and the scalar walk against its batch row."""
import numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
X = np.array([0.5-0.15**.5, 0.5, 0.5+0.15**.5]); W = np.array([5, 8, 5])/18
F = ("room_temperature", "upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "buffer_tank_temperature")
def go(two, vm, idle, dt=.25, pw=2.):
    p = ThermalParameters(two_zone_enabled=two, mixing_valve_mode=vm, mixing_valve_target=21.); m = ThermalModel(p)
    s = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=20.5, slab_temperature=24., buffer_tank_temperature=idle, outdoor_temperature=-5.)
    w = []; s0 = s; tank0 = s.buffer_tank_temperature; n = 96; vec = []
    for _ in range(n):
        g = lambda h: m.simulate_step(s, pw, -5., dt_hours=h)
        if two:
            u = [m.effective_heat_loss_coefficient(x, 0., 0.) for x in (p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned)]
            loss = lambda z: u[0]*(z.upper_floor_temperature+5)+u[1]*(z.lower_floor_temperature+5); e = lambda z: p.upper_floor_thermal_mass*z.upper_floor_temperature+p.lower_floor_thermal_mass*z.lower_floor_temperature+p.slab_thermal_mass*z.slab_temperature
        else:
            u = m.effective_heat_loss_coefficient(p.heat_loss_coefficient, 0., 0.); loss = lambda z: u*(z.room_temperature+5); e = lambda z: p.room_thermal_mass*z.room_temperature+p.slab_thermal_mass*z.slab_temperature
        q = m.compute_cop(-5., flow_temp=s.buffer_tank_temperature if vm != "none" else None)*pw
        out = sum(c*loss(g(dt*x)) for x, c in zip(X, W)); z = g(dt); ref = m._step_buffer_refused
        de = e(z)-e(s)+(p.buffer_tank_thermal_mass*(z.buffer_tank_temperature-s.buffer_tank_temperature) if vm != "none" else 0.)
        bl = p.buffer_tank_heat_loss_coefficient*(s.buffer_tank_temperature-20) if vm != "none" else 0.
        w.append(de-(q+p.internal_gains-out-bl-ref)*dt); s = z; vec.append([getattr(s, f) for f in F])
    b = m.simulate_trajectory_batch(s0, np.full((3, n), pw), WeatherSeries(outdoor_temps=np.full(n, -5.), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)), dt_hours=dt)
    keys = {k: i for k, i in (("room", 0), ("upper", 1), ("lower", 2), ("slab", 3), ("buffer", 4)) if (k in b if isinstance(b, dict) else hasattr(b, k))}
    V = np.array(vec); d = {k: float(np.abs(np.asarray(b[k])[1][-n:]-V[:, i]).max()) for k, i in keys.items()}
    return max(map(abs, w)), sum(w), tank0-s.buffer_tank_temperature, d
for two in (False, True):
    for vm in ("none", "manual"):
        r = go(two, vm, 40.); print("two" if two else "one", vm, f"worst step {r[0]:.2e} kWh, day {r[1]:+.2e} kWh; tank fell {r[2]:.2f} K; scalar walk against batch row", {k: f"{v:.1e}" for k, v in r[3].items()})
