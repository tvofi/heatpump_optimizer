"""Carry: one zone group, system identification sizes on the floor mass (room_thermal_mass), the dynamics run the group mass."""
import sys, logging; sys.path[:0]=['tests/hastub','custom_components']; logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid as S, thermal_model as tm
def run(group_mass, room_mass, kind):
    e = dict(emitter_kind='slab', slab_mass_kwh_per_k=5.0, slab_transfer_kw_per_k=0.8) if kind=='slab' else {}
    g = tm.ZoneGroupSpec(group_id='g', label='g', thermal_mass_kwh_per_k=group_mass, ua_share=1.0, emitter_share=1.0, **e)
    p = tm.ThermalParameters(room_thermal_mass=room_mass, heat_loss_coefficient=0.2, internal_gains=0.3, zone_groups=(g,))
    house = S.HousePlant.of_params(p); run = S.SystemIdentification(S.SysIdConfig())
    at = datetime(2026,2,1,tzinfo=timezone.utc); assert run.arm(at, plant=p)
    m = tm.ThermalModel(p); cop = float(m.compute_cop(0.0)); state, hold = S._held_equilibrium(m, 21.0, 0.0)
    held = house.power_for_heat(cop, hold); peak = 0.0
    for _ in range(60):
        power = run.step(now=at, room_temp=float(state.upper_floor_temperature), outdoor_temp=0.0, price=0.5,
            price_horizon=np.linspace(0.5,2.0,96), learner_samples=0, max_power_kw=p.max_electrical_power, cop=cop, plan_power_kw=held, house=house)
        if not run.active: break
        for _ in range(10):
            state = m.simulate_step(state, 0.0, 0.0, dt_hours=1/60, external_heat_kw=house.delivered_heat(cop, held if power is None else power))
            peak = max(peak, abs(state.upper_floor_temperature-21.0))
        at += timedelta(minutes=10)
    r = run.result
    d = S.adoption_decision(r, p) if r.completed else None
    return (house.capacity, round(run._step_power,2), round(peak,3), r.reason[:70] if not r.completed else 'fit', None if d is None else d.admit)
for kind in ('radiator','slab'):
    for gm, rm in ((3.0,9.0),(9.0,3.0),(5.0,5.0),(12.0,5.0)):
        print(kind, 'group', gm, 'floor', rm, '-> capacity, step kW, peak K, end, admitted:', run(gm, rm, kind))
