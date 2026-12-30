"""Direct slab behind the upper floor's valve: does the curve the engine asks for hold the target at steady state? tank kept at the curve, pump heat replaced by holding the tank."""
import numpy as np
from dataclasses import replace
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.valve_store import _valve_draw_circuits as vdc
import inspect
for out in (-15., -5., 5.):
    for frac in (.2, .4, .7):
        kw = dict(two_zone_enabled=True, buffer_tank_volume=200., mixing_valve_mode="manual", mixing_valve_target=21., cop_flow_carnot=True, radiator_power_fraction=frac, internal_gains=0.)
        F = ThermalParameters.__dataclass_fields__
        lay = [k for k in F if "layout" in k or "hydraulic" in k]
        p = ThermalParameters(**kw, **{lay[0]: "valve_upper_direct_slab"}); m = ThermalModel(p)
        s = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21., slab_temperature=24., buffer_tank_temperature=35., outdoor_temperature=out)
        for _ in range(24*40):
            f = vdc(m, s, out, 0., 0.); f = f[0][-1] if len(f[0]) > 1 else f[0][0]
            f = float(np.max([np.max(x[1]) for x in vdc(m, s, out, 0., 0.)]))
            s = replace(s, buffer_tank_temperature=f); s = m.simulate_step(s, 0., out, dt_hours=.25)
        uu, ul = p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned
        print(f"out {out:+.0f} rad {frac}: curve {f:.2f} C  upper {s.upper_floor_temperature:.3f} lower {s.lower_floor_temperature:.3f} loss-weighted mean {(uu*s.upper_floor_temperature+ul*s.lower_floor_temperature)/(uu+ul):.3f} active={getattr(p,'direct_slab_active',None)}")
print(lay)
