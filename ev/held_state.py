"""Random two-floor and one-floor houses: is the held state steady under the reference's own step; one-floor null."""
import sys; sys.path[:0]=["tests","custom_components"]
import numpy as np, random
import physics_metamorphic as pm
from heatpump_optimizer import optimizer as om, thermal_model as tm, valve_store as vs
rnd=random.Random(7); worst=[]; bad=[]
for k in range(60):
    two=k%4!=3; valve=rnd.choice(["none","smart_read","manual"]); direct=valve=="manual" and rnd.random()<.6 and two
    out=rnd.choice([-30,-18,-10,-3,3,8,13,17]); sun=rnd.choice([0,0,150,500]); wind=rnd.choice([0,6,12]); rain=rnd.choice([0,2])
    try: opt,inp=pm._flat_case(two,valve,float(out),1.0,carnot=valve!="none")
    except TypeError as e: print(e); break
    p=opt.model.params
    if direct: p.topology_layout_override="valve_upper_direct_slab"
    p.radiator_power_fraction=rnd.choice([.2,.5,.8]) if two else p.radiator_power_fraction
    p.max_electrical_power=rnd.choice([1.5,3.,6.])
    n=5; w=tm.WeatherSeries(outdoor_temps=np.full(n,float(out)),wind_speeds=np.full(n,float(wind)),precipitation=np.full(n,float(rain)),solar_radiation=np.full(n,float(sun)))
    h=om._thermostat_held_state(opt.model,inp.state,w,21.0,.25)
    pw,end=opt._compute_baseline_power(w,inp.state,.25,np.full(n,21.))
    d=max(abs(getattr(end,z)-getattr(h,z)) for z in ("upper_floor_temperature","lower_floor_temperature","slab_temperature")) if two else 0
    lvl=om._level_held_state(opt.model,inp.state,w,21.0) if hasattr(om,"_level_held_state") else h
    tag=(two,valve,direct,out,sun,wind,rain,p.radiator_power_fraction,p.max_electrical_power)
    if not two and lvl!=h: bad.append(tag)
    worst.append((round(d,4),round(h.upper_floor_temperature,2),round(h.lower_floor_temperature,2),round(h.buffer_tank_temperature,1),[round(float(x),2) for x in pw],tag))
print("one-floor differs from level state:",bad)
for x in sorted(worst,key=lambda x:-x[0])[:14]: print(*x)
