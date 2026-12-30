"""Whole-house energy balance of one step, the loss integrated over the step from the engine's own shorter steps (3-point Gauss)."""
import sys, numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
X = np.array([0.5-0.15**.5, 0.5, 0.5+0.15**.5]); W = np.array([5, 8, 5])/18
def params(buf, wood=0.0, tgt=21.0): return ThermalParameters(two_zone_enabled=True, buffer_tank_volume=buf, mixing_valve_mode="manual",
    mixing_valve_target=tgt, cop_flow_carnot=True, wood_tank_configured=wood > 0, wood_tank_volume=wood)
def st(wood, buf, out): return ThermalState(room_temperature=21., upper_floor_temperature=21.2, lower_floor_temperature=20.6, slab_temperature=24.,
    buffer_tank_temperature=buf, outdoor_temperature=out, wood_tank_temperature=wood)
def res(p, s, out, dt, ext, pw):
    m = ThermalModel(p); cop = m.compute_cop(out, flow_temp=s.buffer_tank_temperature)
    uu, ul = (m.effective_heat_loss_coefficient(u, 0., 0.) for u in (p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned))
    new = m.simulate_step(s, pw, out, dt_hours=dt, external_heat_kw=ext); ref = m._step_buffer_refused + m._step_wood_refused
    air = lambda z: uu*(z.upper_floor_temperature-out)+ul*(z.lower_floor_temperature-out)
    mid = sum(w*air(m.simulate_step(s, pw, out, dt_hours=dt*x, external_heat_kw=ext)) for x, w in zip(X, W))
    tank = p.buffer_tank_heat_loss_coefficient*(s.buffer_tank_temperature-20)
    e = lambda z: (p.upper_floor_thermal_mass*z.upper_floor_temperature+p.lower_floor_thermal_mass*z.lower_floor_temperature
        +p.slab_thermal_mass*z.slab_temperature+p.buffer_tank_thermal_mass*z.buffer_tank_temperature
        +(p.wood_tank_thermal_mass*z.wood_tank_temperature if s.wood_tank_temperature is not None else 0))
    if s.wood_tank_temperature is not None: tank += p.wood_tank_heat_loss_coefficient*(s.wood_tank_temperature-20)
    inj = cop*pw+ext+p.internal_gains
    f = lambda a: e(new)-e(s)-(inj-a-tank-ref)*dt
    return new, f(air(s)), f(mid), ref
for name, b, w, pw, ext, s, dts in [("5 L", 5., 0, 4., 0, st(None, 45., -5.), (.012, .006, .003)), ("200 L", 200., 0, 4., 0, st(None, 45., -5.), (.1, .05, .003)),
        ("200 L + 5 L wood", 200., 5., 4., 0, st(60., 45., -5.), (.012, .006, .003)), ("750+200 wood burn", 750., 200., 0., 12., st(70., 32., -5.), (.25, .125, .0625)),
        ("750+3000 wood burn", 750., 3000., 0., 12., st(70., 32., -5.), (.25, .125, .0625)), ("wood at cap", 750., 200., 0., 12., st(94.9, 32., -5.), (.25, .125, .0625))]:
    for dt in dts:
        _, a, q, r = res(params(b, w), s, -5., dt, ext, pw); print(f"{name:20} dt={dt:<7} start-of-step loss {a:+.3e} kWh | loss over the step {q:+.3e} kWh | refused {r:.2f} kW")
# 6 h burn, whole trajectory
for vol in (200., 3000.):
    p = params(750., vol); s = st(70., 32., -5.); worst = [0, 0]
    for _ in range(24):
        s, a, q, _r = res(p, s, -5., .25, 12., 0.); worst = [max(worst[0], abs(a)), max(worst[1], abs(q))]
    print("6 h burn", vol, "L worst step: start", f"{worst[0]:.2e}", "over", f"{worst[1]:.2e}")
