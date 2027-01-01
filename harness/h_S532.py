# the valve curve of straight houses: one zone, two zones, sizes, shut circuits, mild to cold, sun and room heat
import numpy as np
from custom_components.heatpump_optimizer import emitters as em, valve_store as vs, zone_groups as zg
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel
rng=np.random.default_rng(3); E=em.Emitter; F,RAD,FAN=em.EMITTER_FLOOR,em.EMITTER_RADIATORS,em.EMITTER_FAN_CONVECTORS
for k in range(700):
    p=ThermalParameters(two_zone_enabled=bool(k%3)); p.mixing_valve_mode="manual"; p.mixing_valve_target=float(rng.choice([0,19,21,24])); p.internal_gains=float(rng.choice([0,0.3,1.5]))
    p.upper_floor_emitter=[None,F,RAD][rng.integers(3)]; p.lower_floor_emitter=[None,F,RAD][rng.integers(3)]
    if k%4==0: p.zone_emitters=(("upper",(E(RAD),E(F))),("lower",(E(FAN),)),("house",(E(RAD),E(F))))
    if k%5==0: p.radiator_power_fraction=float(rng.choice([0.0,1.0,0.3]))
    if k%7==0: p.zone_water_moves=(("upper",False),)
    if k%11==0: p.zone_water_moves=(("lower",False),)
    if k%13==0: p.emitter_open_part=float(rng.choice([0.0,0.05,0.5]))
    if k%17==0: p.inter_zone_transfer=float(rng.choice([1e-3,5.0]))
    m=ThermalModel(p); o=[-25.0,-5.0,10.0,20.9,21.0,30.0]
    K=len(p.zones); room=None if k%2 else np.tile(rng.choice([0.0,0.5,3.0],K),(6,1))
    f=vs.nzone_flow_set(p,zg.zone_loss(m,[3.0]*6,[0.0]*6),o,None,room)
    print(k,K,[round(c.ua,3) for c in em.house_emitters(p).circuits],[f"{x+0.0:.9f}" for x in f])
