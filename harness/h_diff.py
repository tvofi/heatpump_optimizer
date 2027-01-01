"""Random plants through simulate_trajectory_batch and the scalar walk; digest of every float."""
import harness
import numpy as np, hashlib, random
from dataclasses import replace
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer import thermal_model as tm, zone_groups as zg, cop_law
from heatpump_optimizer.defrost import DefrostDerate
r=np.random.default_rng(5); h=hashlib.sha256(); N=0; err=0
def feed(d):
    for k in sorted(d):
        v=d[k]; h.update(k.encode()); h.update(b"-" if v is None else (np.asarray(v,float)+0.0).tobytes())
cmap=cop_law.parse_map("-20 -7 2 7\n35 2.2 2.9 3.6 4.4\n45 1.9 2.4 3.0 3.6\n55 1.5 2.0 2.5 3.0",False)
D=DefrostDerate(); D.factors=[[float(x) for x in r.uniform(.7,1,len(D.factors[0]))] for _ in D.factors]; D.counts=[[50]*len(c) for c in D.counts]
for t in range(160):
    n=24; B=7; k=int(r.integers(0,5)); mode=str(r.choice(["none","smart_write"]))
    groups=tuple(zg.ZoneGroupSpec(f"g{i}",f"g{i}",thermal_mass_kwh_per_k=float(r.uniform(1,5)),emitter_kind=("slab" if r.random()<.5 else "radiator"),slab_mass_kwh_per_k=float(r.uniform(1,5)),slab_transfer_kw_per_k=.4,area_share=float(r.uniform(.5,2))) for i in range(k)) if k!=1 else ()
    kw=dict(mixing_valve_mode=mode,two_zone_enabled=bool(r.random()<.5),buffer_tank_volume=float(r.choice([35,200,500])),
        cop_partload_derate=float(r.choice([0,.2,.3])),min_electrical_power=1.0,max_electrical_power=6.0,
        cop_flow_carnot=bool(mode!="none" and r.random()<.7),flow_curve_cop=bool(mode=="none" and r.random()<.5),
        cop_map=cmap if r.random()<.3 else None,defrost_derate=D if r.random()<.5 else None,
        charge_offset_space_k=float(r.choice([0,3])),pump_max_outlet_c=[None,55.0][int(r.integers(0,2))])
    try: p=ThermalParameters(zone_groups=groups,**kw)
    except Exception as e: err+=1; continue
    m=ThermalModel(p)
    w=WeatherSeries(outdoor_temps=r.choice([-25.,-10.,-3.,0.,2.,7.,15.],n),wind_speeds=np.full(n,3.0),precipitation=np.zeros(n),solar_radiation=np.full(n,100.0),humidity=None if r.random()<.5 else r.choice([40.,85.,np.nan],n))
    st=ThermalState(room_temperature=20.5,slab_temperature=23.,upper_floor_temperature=20.5,lower_floor_temperature=20.5,buffer_tank_temperature=float(r.choice([30.,35.,40.,54.])),wood_tank_temperature=None)
    P=r.choice([0,0,1.0,2.5,6.0],(B,n)); P[0]=0
    try:
        for _ in range(2): feed(m.simulate_trajectory_batch(st,P,w,dt_hours=.25))
        m.params=replace(p,cop_nominal=p.cop_nominal+.5); feed(m.simulate_trajectory_batch(st,P,w,dt_hours=.25))
        m.params.cop_scale=.9; feed(m.simulate_trajectory_batch(st,P,w,dt_hours=.25))
        tr=m.simulate_trajectory(st,P[1],w,dt_hours=.25)
        feed(tr._asdict()); N+=1
        for T in (35.0,34.9,float("nan")):
            h.update(repr([m.compute_cop(o,None,T) for o in (-25.,0.,7.,35.,40.)]).encode())
            if mode!="none": h.update(np.asarray(m._batch_cop(-3.,None,np.array([35.,T]),True)).tobytes())
        h.update(repr(m.compute_solar_gain(0)+0.0).encode())
    except Exception as e:
        err+=1; print(t,type(e).__name__,str(e)[:90])
print("plants",N,"errors",err,"digest",h.hexdigest()[:20])
import heatpump_optimizer as _h; print(_h.__file__)
