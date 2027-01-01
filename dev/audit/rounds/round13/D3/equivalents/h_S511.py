# valve hold, settled floors, metered step, wood share over random plants incl. exact-equality needs
import hashlib, numpy as np
from custom_components.heatpump_optimizer import emitters as em, valve_store as vs, zone_groups as zg
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
rng=np.random.default_rng(11); acc={k:[] for k in ("hold","settled","metered","steps","share","traj")}
def grp(i,slab,w): return dict(group_id=f"g{i}",label="x",thermal_mass_kwh_per_k=float(rng.choice([1.0,3.0])),ua_share=1.0,emitter_share=w,**(dict(emitter_kind="slab",slab_mass_kwh_per_k=3.0,slab_transfer_kw_per_k=0.3) if slab else {}))
for k in range(160):
    p=ThermalParameters(two_zone_enabled=bool(k%2)); p.mixing_valve_mode="manual"; p.mixing_valve_target=21.0; p.buffer_tank_volume=float(rng.choice([35,200]))
    if k%3==0: p.emitter_evidence=float(rng.choice([0.4,1.0]))
    if k%5==0: p=ThermalParameters(mixing_valve_mode="manual",mixing_valve_target=21.0,buffer_tank_volume=200.0,zone_groups=zg.validate_zone_groups_payload([grp(0,1,1.0),grp(1,0,0.0 if k%2 else 1.0),grp(2,k%2,1.0)]))
    if k%7==0: p.zone_water_moves=(("upper",False),("g1",False))
    m=ThermalModel(p); o=float(rng.integers(-15,25)); r=float(rng.integers(18,25)); K=len(p.zones)
    s=ThermalState(room_temperature=r,upper_floor_temperature=r,lower_floor_temperature=r,slab_temperature=r+2,buffer_tank_temperature=float(rng.choice([r,r+10,50.0])),outdoor_temperature=o,**(dict(zone_temperatures=(r,)*K,zone_slab_temperatures=(r+1,)*K) if p.nzone_active else {}))
    c=vs._valve_draw_circuits(m,s,o,2.0,0.0)
    ks=sorted({min(t,p.buffer_charge_max_c) for x in c for t in (x.top_c,x.node_c)})
    for a,b in zip(ks,ks[1:]):
        for t in (0.5*(a+b),0.25*a+0.75*b,a,b): acc["hold"].append(vs.valve_hold_temperature(m,s,vs._circuit_draw(c,t),o,2.0,0.0,circuits=c))
    lim=float(rng.choice([1.0,3.0,99.0])); h=vs.settled_floors(m,s,(o,2.0,0.0,100.0),8.0,lambda st,kw: kw<=lim)
    acc["settled"]+= [h.room_temperature,h.upper_floor_temperature,h.lower_floor_temperature,h.slab_temperature]
    for kw in (0.0,0.5,1.0,2.5,20.0):
        e=m.simulate_step(s,1.0,o,dt_hours=0.25,house_heat_kw=kw); acc["metered"]+=[e.room_temperature,e.buffer_tank_temperature,m._step_house.shortfall_kw]; acc["steps"].append(m._step_house.passes)
    t=m.simulate_trajectory_batch(s,np.array([[0.0]*6,[2.0]*6]),WeatherSeries(outdoor_temps=np.full(6,o))); acc["traj"]+=list(t["room"].ravel())+list(t["buffer"].ravel())
g=[20.0,35.0,39.0,40.0,41.0,45.0]
for w in g:
  for hp in g:
    acc["share"]+=list(vs.wood_share(np.array([w]),np.array([hp]),40.0,np.array([21.0])))
for k,v in acc.items():
    a=np.array(v,float)+0.0; print(k,len(a),hashlib.md5(np.round(a,8).tobytes()).hexdigest()[:12],"sum",round(float(np.nansum(a)),6),"finite",bool(np.isfinite(a).all()))
