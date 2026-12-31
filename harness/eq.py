"""One variant of zone_physics over random plants, weathers and schedules; prints a digest per case. PKG names the package's parent folder."""
import sys, os, hashlib
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
R='<repo>'; sys.path[:0]=[os.environ['PKG'],R+'/tests',R+'/tests/hastub']
import numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm, zone_physics as zp, zone_groups as zg, valve_store as vs, emitters as em, const as c
np.seterr(all='ignore')
G=zg.ZoneGroupSpec
def plant(r):
    k=dict(buffer_tank_volume=float(r.choice([35,100,500])),wood_tank_volume=float(r.choice([20,100,500])),
           mixing_valve_mode=str(r.choice(['none','manual'])),mixing_valve_target=float(r.choice([0,35,45])),
           buffer_cooling_rate=float(r.choice([0.,0.3])),room_thermal_mass=float(r.choice([.2,2,8])),
           max_electrical_power=float(r.choice([2,5,12])),wood_tank_configured=bool(r.random()<.6),
           upper_floor_thermal_mass=float(r.choice([.2,3])),lower_floor_thermal_mass=float(r.choice([.2,3])))
    if r.random()<.3: k.update(pump_max_outlet_c=float(r.choice([24.,35.,50.])))
    kind=r.integers(3)
    kinds=['radiators','floor_heating','fan_convectors']
    kinds=[em.EMITTER_RADIATORS,em.EMITTER_FLOOR,em.EMITTER_FAN_CONVECTORS]
    def some():
        n=int(r.integers(1,3)); return tuple(em.Emitter(x) for x in r.choice(kinds,n,replace=False).tolist())
    if kind==0:
        k.update(zone_emitters=(('house',some()),))
    elif kind==1: k.update(two_zone_enabled=True,zone_emitters=(('upper',some()),('lower',some())))
    else:
        n=int(r.integers(2,5)); zero=r.random()<.2; gs=[]
        for i in range(n):
            sl=r.random()<.5
            gs.append(G(f'g{i}',f'G{i}',thermal_mass_kwh_per_k=float(r.choice([.2,2,6])),emitter_share=0. if zero else float(r.choice([0,.5,1])),
              ua_share=float(r.uniform(.2,1)),area_share=float(r.uniform(.2,1)),emitter_kind='slab' if sl else 'direct',
              slab_mass_kwh_per_k=float(r.uniform(.5,5)) if sl else 0.,slab_transfer_kw_per_k=float(r.uniform(.1,1)) if sl else 0.,
              adjacency=(((f'g{i-1}',.1),) if i and r.random()<.5 else ())))
        k.update(zone_groups=tuple(gs))
    if r.random()<.5: k.update(tank_coupling='joined',pump_inlet='joining_pipe')
    return tm.ThermalParameters(**k)
def start(p,r,hot=False):
    s=tm.ThermalState(buffer_tank_temperature=float(r.uniform(18,72)),wood_tank_temperature=float(r.uniform(20,90)) if r.random()<.7 else None,outdoor_temperature=0.)
    K=len(p.zones); base=65. if hot else 20.
    return zg.with_zone_temperatures(p,s,base+r.uniform(-3,3,K),base+r.uniform(-2,8,K))
def dig(h,o):
    if isinstance(o,dict): [dig(h,o[k]) for k in sorted(o)]
    elif isinstance(o,(tuple,list)): [dig(h,x) for x in o]
    elif o is None: h.update(b'N')
    elif isinstance(o,np.ndarray): h.update((np.asarray(o,float)+0.).tobytes())
    elif isinstance(o,(int,float)): h.update(np.float64(o+0.).tobytes())
    else: h.update(repr(o).encode())
def weather(p,r,n):
    K=len(p.zones); below=[None,None,float(r.uniform(0,3))*np.ones(n),r.uniform(0,3,n)][int(r.integers(4))]
    return tm.WeatherSeries(outdoor_temps=r.uniform(-15,12,n),solar_radiation=r.uniform(0,400,n) if r.random()<.5 else None,
        wind_speeds=(r.uniform(0,12,n)*(r.random(n)<.5)) if r.random()<.5 else None,precipitation=(r.uniform(0,3,n)*(r.random(n)<.5)) if r.random()<.5 else None,
        external_heat_kw=r.uniform(-1,3,n) if r.random()<.4 else None,room_heat_kw=r.uniform(0,1,(n,K)) if r.random()<.3 else None,store_below_kw=below)
def tie(p,s,m,w,n,dt,r):
    """A direct walk whose heat stands exactly on the certified bound at every step, found by walking it."""
    lim=vs.direct_limits(p,dt); known=np.zeros((n,2)); K=len(p.zones); sl=np.flatnonzero(zg.zone_arrays(p.zones).is_slab)
    allnodes=bool(r.integers(2)); heated=zp.zone_circuits(p,1.).places; heated=zg.zone_arrays(p.zones).heated if heated is None else heated
    for i in range(n):
        ph=lambda j,tank,rows: known[j][rows]
        setattr(ph,'known',known)
        run=zp.simulate_nzone(m,s,ph,replace(w,store_below_kw=None),(2,n),dt,limits=lim)
        x=np.concatenate([run.air[0,:,i],run.slab[0,sl,i]])
        known[i]=max(0.,lim.sure*(lim.ceiling_c-(x if allnodes else x[heated]).max()))
    ph=lambda j,tank,rows: known[j][rows]
    setattr(ph,'known',known)
    return zp.simulate_nzone(m,s,ph,replace(w,store_below_kw=None),(2,n),dt,limits=lim)
def case(seed):
    r=np.random.default_rng(seed); h=hashlib.sha256(); p=plant(r); m=tm.ThermalModel(p); n=int(r.integers(1,28)); dt=float(r.choice([.25,.5,1.]))
    ws=[weather(p,r,n) for _ in range(2)]; s=start(p,r,r.random()<.15)
    P=np.repeat(r.uniform(0,p.max_electrical_power,(1,n))*(r.random((1,n))<.7),5,0)
    for b in range(1,5): P[b,int(r.integers(n)):]*=r.uniform(0,1)
    if r.random()<.15: P[:]=0
    for w in (ws[0],ws[1],ws[0]):
        for full in (True,False):
            dig(h,m.simulate_trajectory_batch(s,P,w,dt_hours=dt,full_tracks=full,valve_targets=None if r.random()<.5 else np.full(n,40.)))
    if p.mixing_valve_mode=='none': dig(h,tuple(tie(p,s,m,ws[0],min(n,6),dt,r)))
    for w in (ws[0],ws[1],ws[0]):
        q=s
        for i in range(min(n,6)):
            q=m.simulate_step(q,float(P[0,i]),float(w.outdoor_temps[i]),dt_hours=dt,wind_speed=0. if w.wind_speeds is None else float(w.wind_speeds[i]),precipitation=0. if w.precipitation is None else float(w.precipitation[i]))
            if r.random()<.2: q=replace(q,wood_tank_temperature=None)
            dig(h,(q.room_temperature,q.slab_temperature,q.upper_floor_temperature,q.lower_floor_temperature,q.upper_slab_temperature,q.buffer_tank_temperature,q.wood_tank_temperature,q.zone_temperatures,q.zone_slab_temperatures,m._step_buffer_refused,m._step_emitter_kwh))
    return h.hexdigest()[:16]
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3])
    for s in range(a,b):
        try: print(s,case(s))
        except Exception as e: print(s,'EXC',type(e).__name__,str(e)[:90])
