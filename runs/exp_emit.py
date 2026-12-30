"""The emitters check with the slab's loss to the air taken over the step; and the settlement cap's drift against the step length."""
import numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.valve_store import _valve_draw_circuits as vdc
X = np.array([0.5-0.15**.5, 0.5, 0.5+0.15**.5]); W = np.array([5, 8, 5])/18
p = ThermalParameters(two_zone_enabled=True, buffer_tank_volume=500., mixing_valve_mode="manual", mixing_valve_target=23., cop_flow_carnot=True, wood_tank_configured=True, wood_tank_volume=500.)
m = ThermalModel(p); s = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=20.5, slab_temperature=24., buffer_tank_temperature=45., outdoor_temperature=-15., wood_tank_temperature=25.)
fs = vdc(m, s, -15., 0., 0.)[0][1]; ua = p.max_electrical_power*max(p.cop_nominal, 1)/max(p.emitter_design_delta_t, 1)
q = (1-p.radiator_power_fraction)*ua*(min(45., fs)-24.)
for dt in (.25, .125, .0625, .03125):
    run = lambda d: m.simulate_step(s, 2., -15., dt_hours=d, external_heat_kw=1.)
    n = run(dt); g = lambda z: p.slab_heat_transfer*(z.slab_temperature-z.lower_floor_temperature)
    st = p.slab_thermal_mass*(n.slab_temperature-24.)/dt
    print(f"dt {dt}: drawn {q:.6f} seen(start) {st+g(s):.6f} seen(over step) {st+sum(w*g(run(dt*x)) for x, w in zip(X, W)):.9f} gap {q-st-sum(w*g(run(dt*x)) for x, w in zip(X, W)):+.2e}")
