import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np, hashlib, warnings; warnings.simplefilter("ignore")
from dataclasses import replace, astuple
from heatpump_optimizer import thermal_model as tm, zone_groups as zg
rng=np.random.default_rng(12); h=hashlib.sha256(); steps=0; diff=[]
for house in range(200):
    c=house%3; ch={}; k=1
    if c==1: ch["two_zone_enabled"]=True; k=2
    if c==2:
        k=int(rng.integers(1,5)); ch["zone_groups"]=tuple(zg.ZoneGroupSpec(f"g{j}","g",rooms=(f"r{j}",),emitter_kind=str(rng.choice(["slab","radiator"])),emitter_share=float(rng.choice([0,.5,1])),thermal_mass_kwh_per_k=float(rng.uniform(.3,5)),adjacency=((f"g{j-1}",.2),) if j else ()) for j in range(k))
    p=replace(tm.ThermalParameters(),mixing_valve_mode=str(rng.choice(["none","manual"])),wind_sensitivity=float(rng.uniform(0,.08)),heat_loss_coefficient=float(rng.uniform(.03,.4)),slab_thermal_mass=float(rng.uniform(.5,8)),pump_max_outlet_c=[None,40.,45.][int(rng.integers(3))],max_electrical_power=20.,buffer_tank_volume=300.,**ch)
    m=tm.ThermalModel(p); t=float(rng.uniform(15,46)); s=tm.ThermalState(room_temperature=t,upper_floor_temperature=t+1,lower_floor_temperature=t-1,slab_temperature=t+3,buffer_tank_temperature=t+8)
    for i in range(60):
        wet=bool(rng.integers(2)); w,r=(0.,0.) if wet else (float(rng.choice([0,rng.uniform(0,15)])),float(rng.choice([0,3.])))
        rh=[None,tuple(rng.uniform(0,1,k).tolist())][int(rng.integers(2))]
        s=m.simulate_step(s,float(rng.choice([0,rng.uniform(0,20)])),float(rng.uniform(-20,20)),w,r,float(rng.choice([0,rng.uniform(0,600)])),dt_hours=float(rng.choice([.25,.5,1,rng.uniform(.05,1)])),hour_of_day=float(i%24),room_heat_kw=rh)
        h.update(repr((astuple(s),m._step_buffer_refused)).encode()); steps+=1
print(steps,h.hexdigest()[:16])
