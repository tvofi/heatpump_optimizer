"""One lone step against the batch's first step, over random houses of every kind: they are two writings of one law.
Prints, per kind of house, how many differ by more than 1e-9 K and the worst difference."""
import sys, collections, inspect, itertools
import numpy as np
from heatpump_optimizer import const as C, zone_groups as zg, emitters as em
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 7); U=lambda a,b: float(rng.uniform(a,b))
N=int(sys.argv[1]) if len(sys.argv)>1 else 1500
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR
sig=inspect.signature(ThermalModel.simulate_step).parameters
if N==0: print(sig); print(inspect.signature(zg.ZoneGroupSpec)); print([f for f in ThermalParameters.__dataclass_fields__ if 'emitter' in f or 'zone' in f]); sys.exit()
bad=collections.defaultdict(list); n=collections.Counter(); err=collections.Counter()
for t in range(N):
    kind=("one","two","groups")[t%3]; valve=("none","manual","direct")[(t//3)%3]
    f=dict(max_electrical_power=U(1,4),slab_thermal_mass=U(2,20),slab_heat_transfer=U(.1,2),internal_gains=U(0,.6),heat_loss_coefficient=U(.05,.35),room_thermal_mass=U(3,12),
           buffer_tank_volume=U(50,1000),radiator_power_fraction=U(.05,.95),upper_floor_area_ratio=U(.1,.9),upper_floor_thermal_mass=U(2,8),lower_floor_thermal_mass=U(2,8),
           upper_floor_heat_loss=U(.03,.2),lower_floor_heat_loss=U(.03,.2),inter_zone_transfer=U(.05,.5),wind_sensitivity=U(0,.05))
    label=kind
    up,low=rng.choice([None,R_,F_],2); 
    if kind=="two": f.update(two_zone_enabled=True)
    if kind!="groups":
        f.update(upper_floor_emitter=up,lower_floor_emitter=low); label+=f" {up}/{low}" if kind=="two" else f" {low}"
        if rng.random()<.35:
            ids=em.zone_ids(kind=="two"); pick=[("radiators",3.0),("floor",30.0)]
            f["zone_emitters"]=None; f["_both"]=ids; label+=" +both"
    else:
        k=int(rng.integers(1,5)); names=[f"z{i}" for i in range(k)]
        f["zone_groups"]=tuple(zg.ZoneGroupSpec(group_id=x,label=x,rooms=(x,),thermal_mass_kwh_per_k=U(1,6),ua_share=U(.2,1),emitter_share=U(.2,1),solar_share=U(.1,1),area_share=U(.2,1),
            **(dict(emitter_kind="slab",slab_mass_kwh_per_k=U(1,10),slab_transfer_kw_per_k=U(.1,1.5)) if rng.random()<.5 else {}),
            adjacency=((names[i-1],U(.05,.3)),) if i else ()) for i,x in enumerate(names)); label+=f" {k}"
    if valve!="none": f["mixing_valve_mode"]="manual"
    if valve=="direct": f["topology_layout_override"]=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
    label+=f", {valve}"
    both=f.pop("_both",None)
    if both is None: f.pop("zone_emitters",None)
    try:
        if both is not None:
            f["zone_emitters"]=em.read_zone_emitters({z:[{"kind":a,"size":b} for a,b in (("radiators",3.0),("floor",30.0))] for z in both})[0]
        p=ThermalParameters(**{k:v for k,v in f.items() if v is not None})
        m=ThermalModel(p)
        s=ThermalState(room_temperature=U(17,23),slab_temperature=U(18,30),upper_floor_temperature=U(17,23),lower_floor_temperature=U(17,23),buffer_tank_temperature=U(22,50),outdoor_temperature=-5.)
        calm=float(rng.random()<.5); out,sun,wind,rain,ext,kw=U(-15,10),U(0,400),calm*U(0,12),calm*U(0,3),float(rng.choice([0,U(0,4)])),U(0,p.max_electrical_power)
        room=None if rng.random()<.6 else (U(0,.8),U(0,.8))
        w=WeatherSeries(outdoor_temps=np.full(1,out),solar_radiation=np.full(1,sun),wind_speeds=np.full(1,wind),precipitation=np.full(1,rain),external_heat_kw=np.full(1,ext),room_heat_kw=None if room is None else np.array([room]))
        b=m.simulate_trajectory_batch(s,np.full((1,1),kw),w)
        a=m.simulate_step(s,kw,out,wind_speed=wind,precipitation=rain,solar_radiation=sun,external_heat_kw=ext,room_heat_kw=room)
    except Exception as e: err[f"{label}: {type(e).__name__} {str(e)[:90]}"]+=1; continue
    got=dict(room=a.room_temperature,upper=a.upper_floor_temperature,lower=a.lower_floor_temperature,slab=a.slab_temperature,buffer=a.buffer_tank_temperature)
    if a.zone_temperatures is not None: d_z=max(abs(np.array(a.zone_temperatures)-b["zone_air"][0,:,-1]).max(),abs(np.array(a.zone_slab_temperatures)-b["zone_slab"][0,:,-1]).max())
    else: d_z=0.0
    d={q:abs(v-float(b[q][0,-1])) for q,v in got.items()}
    if b.get("upper_slab") is not None and a.upper_slab_temperature is not None: d["upper_slab"]=abs(a.upper_slab_temperature-float(b["upper_slab"][0,-1]))
    d["zones"]=d_z; n[label]+=1; w_=max(d,key=d.get)
    if d[w_]>1e-9: bad[label].append((d[w_],w_))
for l in sorted(n):
    if bad[l]: print(f"{l:38s} {len(bad[l]):3d} of {n[l]:3d} differ, worst {max(bad[l])[0]:.4f} K in {max(bad[l])[1]}")
print("houses",sum(n.values()),"differ",sum(map(len,bad.values()))); print(*err.most_common(8),sep="\n")
