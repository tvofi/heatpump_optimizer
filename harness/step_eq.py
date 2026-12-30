"""step_eq.py: at head, simulate_step (the prepared plant) against a one-step simulate_trajectory_batch (the full engine), chained over 40 steps, random weather, power, valve targets and step lengths; every plant"""
import plants,sys,numpy as np
from dataclasses import replace
import heatpump_optimizer.zone_physics as zp
tm=plants.tm; g=np.random.default_rng(3)
def vec(s): return np.array([s.room_temperature,s.slab_temperature,s.upper_floor_temperature,s.lower_floor_temperature,s.buffer_tank_temperature,s.upper_slab_temperature or 0.,*(s.zone_temperatures or ()),*(s.zone_slab_temperatures or ())],float)
extra={'direct_2z':dict(plants.config('two_zone')[2],mixing_valve_mode='manual',buffer_tank_volume=300.,topology_layout='valve_upper_direct_slab',two_zone_mode='on'),'wood_2tank':dict(plants.config('two_zone')[2],mixing_valve_mode='manual',buffer_tank_volume=300.,wood_tank_volume=500.,topology_layout='two_tank_4way',two_zone_mode='on')}
P=[(n,plants.params(n)) for n in plants.PLANTS]+[(n,tm.ThermalParameters.from_config(c)) for n,c in extra.items()]
for ev in(0.,1.):
  for n,p in P:
    p=replace(p,emitter_evidence=ev)
    try:
        worst=0.; m=tm.ThermalModel(p); zones=len(p.zones)
        for dts in((.25,),(.5,),(1/12,),(1.,),(2.,),(.25,1/12,.4,.0833)):
            K=dict(zone_temperatures=tuple([21.]*zones),zone_slab_temperatures=tuple([24.]*zones)) if p.nzone_active else {}
            s=tm.ThermalState(room_temperature=20.5,slab_temperature=24.,upper_floor_temperature=20.5,lower_floor_temperature=21.,buffer_tank_temperature=38.,wood_tank_temperature=50. if p.wood_tank_configured else None,**K)
            for i in range(40):
                dt=dts[i%len(dts)]; o,w,r,q,pw=float(g.uniform(-20,15)),float(g.uniform(0,10)),float(g.uniform(0,2)),float(g.uniform(0,300)),float(g.choice([0.,1.,3.,5.])); vt=float(g.uniform(19,23)) if i%3 else None
                a=m.simulate_step(s,pw,o,w,r,q,dt,valve_target=vt)
                W=tm.WeatherSeries(outdoor_temps=np.array([o]),wind_speeds=np.array([w]),precipitation=np.array([r]),solar_radiation=np.array([q]))
                R=m.simulate_trajectory_batch(s,np.array([[pw]]),W,dt_hours=dt,valve_targets=None if vt is None else np.array([vt]))
                b=dict(room=R['room'][0,-1],upper=R['upper'][0,-1],lower=R['lower'][0,-1],buffer=R['buffer'][0,-1],slab=R['slab'][0,-1])
                x=dict(room=a.room_temperature,upper=a.upper_floor_temperature,lower=a.lower_floor_temperature,buffer=a.buffer_tank_temperature,slab=a.slab_temperature)
                worst=max(worst,max(abs(float(b[k])-x[k]) for k in b)); s=a
        print(f"{n:13s} evidence {ev:.0f} zones {zones} direct {p.slab_fed_direct} max |step - engine| {worst:.2e} K",flush=True)
    except Exception as e: print(n,ev,'ERROR',type(e).__name__,str(e)[:160],flush=True)
