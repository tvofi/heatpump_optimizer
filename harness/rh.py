"""Random houses of every kind for brc3 (reviewer's own; the generator grows from judge fm's parity.py). cwd = tree."""
import sys, os
sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from heatpump_optimizer import const as C, zone_groups as zg, emitters as em, thermal_model as tm, valve_store as vs
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR
def house(rng, valves=("none","manual","direct","wood","joined"), bent=.5):
    U=lambda a,b: float(rng.uniform(a,b)); pick=lambda s: s[int(rng.integers(len(s)))]
    kind,valve=pick(("one","two","groups")),pick(valves)
    if valve=="direct" and kind!="two": kind="two"
    f=dict(max_electrical_power=U(1,4),slab_thermal_mass=U(2,20),slab_heat_transfer=U(.1,2),internal_gains=U(0,.4),heat_loss_coefficient=U(.05,.35),room_thermal_mass=U(3,12),
     buffer_tank_volume=U(100,1000),radiator_power_fraction=U(.05,.95),upper_floor_area_ratio=U(.15,.85),upper_floor_thermal_mass=U(2,8),lower_floor_thermal_mass=U(2,8),
     upper_floor_heat_loss=U(.03,.2),lower_floor_heat_loss=U(.03,.2),inter_zone_transfer=U(.05,.5),wind_sensitivity=U(0,.05))
    label=kind
    if kind!="groups":
        up,low=pick((None,R_,F_)),pick((None,R_,F_))
        if valve=="direct": up,low=pick(((R_,F_),(F_,R_),(None,None)))
        if kind=="two": f["two_zone_enabled"]=True
        for k,v in (("upper_floor_emitter",up),("lower_floor_emitter",low)):
            if v is not None: f[k]=v
        label+=f" {up}/{low}" if kind=="two" else f" {low}"
        if valve!="direct" and rng.random()<.35:
            f["zone_emitters"]=em.read_zone_emitters({z:[{"kind":"radiators","size":U(1.5,5)},{"kind":"floor","size":U(15,50)}] for z in em.zone_ids(kind=="two")})[0]; label=kind+" both"
        if valve!="none" and rng.random()<bent: f["emitter_evidence"]=pick((.5,1.0)); label+=" ev"
    else:
        k=int(rng.integers(1,5)); names=[f"z{i}" for i in range(k)]
        f["zone_groups"]=tuple(zg.ZoneGroupSpec(group_id=x,label=x,rooms=(x,),thermal_mass_kwh_per_k=U(1,6),ua_share=U(.2,1),emitter_share=U(.2,1),solar_share=U(.1,1),area_share=U(.2,1),
          **(dict(emitter_kind="slab",slab_mass_kwh_per_k=U(1,10),slab_transfer_kw_per_k=U(.1,1.5)) if rng.random()<.5 else {}),
          adjacency=((names[i-1],U(.05,.3)),) if i else ()) for i,x in enumerate(names))
    if valve!="none": f["mixing_valve_mode"]="manual"
    if valve=="direct": f["topology_layout_override"]=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
    if valve in("wood","joined"): f.update(wood_tank_configured=True,wood_tank_volume=U(200,1500),topology_layout_override=C.TOPOLOGY_TWO_TANK_4WAY)
    if valve=="joined": f.update(tank_coupling=C.TANK_COUPLING_JOINED if hasattr(C,"TANK_COUPLING_JOINED") else vs.TANK_COUPLING_JOINED,pump_inlet=getattr(C,"PUMP_INLET_JOINING_PIPE",None) or vs.PUMP_INLET_JOINING_PIPE)
    return f"{label}, {valve}",tm.ThermalParameters(**f)
def state(rng,p,tank=None):
    U=lambda a,b: float(rng.uniform(a,b)); K=len(p.zones)
    kw=dict(room_temperature=U(18,22),slab_temperature=U(20,28),upper_floor_temperature=U(18,22),lower_floor_temperature=U(18,22),upper_slab_temperature=U(20,28),buffer_tank_temperature=U(25,45) if tank is None else tank,outdoor_temperature=0.)
    if p.wood_tank_configured: kw["wood_tank_temperature"]=U(25,70) if tank is None else tank
    if p.nzone_active: kw.update(zone_temperatures=tuple(U(18,22) for _ in range(K)),zone_slab_temperatures=tuple(U(20,28) for _ in range(K)))
    return tm.ThermalState(**kw)
