import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np, json
from dataclasses import replace, asdict
from heatpump_optimizer import thermal_model as tm
rng=np.random.default_rng(3); rows=[]
for house in range(150):
    p=replace(tm.ThermalParameters(),heat_loss_coefficient=float(rng.uniform(.03,.4)),wind_sensitivity=.05,slab_thermal_mass=float(rng.uniform(.5,8)),pump_max_outlet_c=45.,max_electrical_power=20.)
    m=tm.ThermalModel(p); t=float(rng.uniform(15,44)); s=tm.ThermalState(room_temperature=t,slab_temperature=t+2,buffer_tank_temperature=t)
    for i in range(40):
        s=m.simulate_step(s,float(rng.uniform(0,20)),float(rng.uniform(-20,20)),float(rng.uniform(0,9)),0.,float(rng.uniform(0,500)),room_heat_kw=[None,(1.,)][i%2]); d=asdict(s); d["ref"]=m._step_buffer_refused; rows.append(d)
json.dump(rows,open(sys.argv[1],"w"),default=str)
