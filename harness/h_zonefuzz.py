"""Random plants walked as batches and step by step; prints one digest line per case."""
import hashlib, itertools, sys
import numpy as np
from custom_components.heatpump_optimizer import thermal_model as tm, zone_groups as zg, zone_physics as zp, valve_store as vs
P,M,S,W=tm.ThermalParameters,tm.ThermalModel,tm.ThermalState,tm.WeatherSeries
def groups(k,r):
    out=[]
    for i in range(k):
        s=bool(r.integers(2))
        out.append(zg.ZoneGroupSpec(f"g{i}",f"g{i}",thermal_mass_kwh_per_k=float(r.choice([.5,1,2,4])),ua_share=float(r.uniform(.3,2)),
          emitter_share=float(r.choice([0,1,2,3])) if i else 1.0,emitter_kind="slab" if s else "direct",slab_mass_kwh_per_k=2.0*s,slab_transfer_kw_per_k=.3*s,
          area_share=float(r.uniform(.5,2)),solar_share=float(i+1),exposure_factor=float(r.choice([.5,1])),adjacency=((f"g{i-1}",.2),) if i else ()))
    return tuple(out)
R=np.random.default_rng(7); warn=0
def dig(*a):
    h=hashlib.sha1()
    for x in a:
        h.update(b"N" if x is None else np.round(np.asarray(x,float),DP).tobytes() if DP else np.asarray(x,float).tobytes())
    return h.hexdigest()[:12]
DP=int(sys.argv[1]) if len(sys.argv)>1 else 0
def one(c):
    r=np.random.default_rng(c)
    kind=c%4; k=int(r.integers(1,6)) if kind==2 else 0
    valve=str(r.choice(["none","none","manual"])); wood=bool(r.integers(2))
    more=dict(mixing_valve_mode=valve,wood_tank_configured=wood,flow_heat_c=float(r.choice([30,35,45,55])),
      heat_loss_coefficient=float(r.uniform(.05,.4)),max_electrical_power=float(r.choice([3,6,12])),
      buffer_tank_volume=float(r.choice([35,300,1000])),cop_flow_carnot=valve!="none")
    if kind==2: more["zone_groups"]=groups(k,r)
    if kind in(1,3): more["two_zone_enabled"]=kind==1
    if r.integers(2): more["upper_floor_emitter"]=str(r.choice(["floor","radiators"])); more["lower_floor_emitter"]=str(r.choice(["floor","radiators"]))
    p=P(**more); m=M(p); n=int(r.choice([1,2,7,8,9,17,24,33])); dt=float(r.choice([.25,.5,1.]))
    ser=lambda lo,hi:r.uniform(lo,hi,n)
    still=r.integers(2)
    below=None
    if r.integers(3)==0: below=ser(0,2)
    w=W(outdoor_temps=ser(-15,10),wind_speeds=ser(0,8)*(1-still),precipitation=ser(0,2)*(1-still),solar_radiation=ser(-50,400).clip(0),
      external_heat_kw=ser(-1,2).clip(0) if r.integers(2) else None,
      room_heat_kw=np.tile([.2,.1],(n,1)) if r.integers(2) else None, store_below_kw=below,
      second_source=vs.SecondSource(capacity_kw=ser(0,4),design_spread_k=5.0) if r.integers(3)==0 else None)
    hot=float(r.choice([0,0,12,35]))
    st=S(room_temperature=20+hot,slab_temperature=24+hot,upper_floor_temperature=20.5+hot,lower_floor_temperature=19.5+hot,
      buffer_tank_temperature=float(r.uniform(20,55)),wood_tank_temperature=55. if wood else None)
    b0=r.uniform(0,more["max_electrical_power"],n)*(r.random(n)>.3)
    pw=np.tile(b0,(n+1,1)); 
    for i in range(n): pw[i+1,i]+=1e-3
    if r.integers(3)==0: pw=np.zeros_like(pw)
    if r.integers(4)==0: pw=pw[::-1].copy()
    out=[]; big=0.
    for full in(True,False):
        for held in (True,False):
            t=m.simulate_trajectory_batch(st,pw,w,dt_hours=dt,held=held,full_tracks=full); t2=m.simulate_trajectory_batch(st,pw,w,dt_hours=dt,held=held,full_tracks=full)
            tr=float(np.sum(t["refused"])); big=max(big,tr) if held else big; out.append(dig(*[t[q] for q in sorted(t)])); assert out[-1]==dig(*[t2[q] for q in sorted(t2)])
    s=st; acc=[]
    for i in range(min(n,9)):
        s=m.simulate_step(s,float(b0[i]),float(w.outdoor_temps[i]),float(w.wind_speeds[i]),float(w.precipitation[i]),float(w.solar_radiation[i]),dt,
          external_heat_kw=0. if w.external_heat_kw is None else float(w.external_heat_kw[i]),source=None if w.second_source is None else w.second_source.at(i),
          room_heat_kw=None if w.room_heat_kw is None else (.2,.1))
        acc+= [s.room_temperature,s.slab_temperature,s.upper_floor_temperature,s.lower_floor_temperature,s.buffer_tank_temperature,s.wood_tank_temperature or 0,
               s.upper_slab_temperature or 0,*(s.zone_temperatures or ()),*(s.zone_slab_temperatures or ()),m._step_buffer_refused,m._step_wood_refused,m._step_source_kw]
    out.append(dig(acc))
    return big,out
ref=0
for c in range(400):
    x,o=one(c); ref+=x>0; print(c,*o)
print("refusing cases",ref)
