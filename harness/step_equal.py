import sys,os,pickle,random,time
sys.path[:0]=['tests/hastub','tests','custom_components','.']
import plant_cells, numpy as np, dataclasses
from heatpump_optimizer import thermal_model as tm, sysid, zone_physics as zp
new = not 'electrical_power' in tm.ThermalModel.simulate_step.__annotations__
fld=['room_temperature','slab_temperature','upper_floor_temperature','lower_floor_temperature','buffer_tank_temperature','upper_slab_temperature','dhw_temperature','wood_tank_temperature','zone_temperatures','zone_slab_temperatures']
out={};kinds={};N=0;T=[];valved=0
def step(m,s,p,o,w,r,sun,v,hum,h,src=0.0):
    if new: return m.simulate_step(s,zp.StepInput(p,o,w,r,sun,humidity=hum,ext_kw=src,valve_target=v,hour_of_day=h),0.25)
    return m.simulate_step(s,p,o,w,r,sun,0.25,src,v,hum,h)
for i,(lab,cfg) in enumerate(plant_cells.cells()):
    R=random.Random(i); res=[]
    try: P=tm.ThermalParameters.from_config(cfg); m=tm.ThermalModel(P); s=tm.ThermalState(buffer_tank_temperature=R.uniform(25,50))
    except Exception as e: out[i]=('init',type(e).__name__); continue
    k=(len(getattr(P.zones,'c_air',()) or ()) if getattr(P,'zones',None) is not None and hasattr(P.zones,'c_air') else 0)
    args=[(R.uniform(0,3),R.uniform(-20,15),R.uniform(0,8),R.choice([0,0,1.0]),R.choice([0,0.2]),R.choice([None,R.uniform(25,45)]),80.0,(t/4)%24,R.choice([0,0,2.0])) for t in range(24)]
    try:
        t0=time.perf_counter()
        for a in args:
            s=step(m,s,*a); res.append(tuple(getattr(s,f) for f in fld))
        T.append(time.perf_counter()-t0)
    except Exception as e: res.append((type(e).__name__,str(e)[:60]))
    for o in (-10.0,3.0):
        try:
            st,x=sysid._held_groups(m,21.0,o); res.append((tuple(getattr(st,f) for f in fld),x))
        except Exception as e: res.append(('held',type(e).__name__))
    out[i]=repr(res)
T.sort(); print(len(out),'cells; step us median',round(1e6*T[len(T)//2]/24,1),'mean',round(1e6*sum(T)/len(T)/24,1),'errors',sum('Error' in str(v) for v in out.values()), 'distinct',len(set(map(str,out.values()))))
pickle.dump(out,open(sys.argv[1],'wb'))
