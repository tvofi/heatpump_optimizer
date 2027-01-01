import harness
import numpy as np
from datetime import datetime, timezone
from profiles import house, prices, solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
import sys
st=datetime(2026,1,15,tzinfo=timezone.utc); r=np.random.default_rng(3); h=np.arange(96)/4
for k in range(14):
    kw=float(r.choice([2.0,3.0,4.0,5.0])); two=bool(r.random()<.4); T=float(r.choice([-10,-3,3,8]))
    p=ThermalParameters.from_config(house(two_zone=two,heat_pump_max_power=kw,heat_pump_min_power=kw,heat_pump_cop_partload_derate=0.5))
    sur=np.clip(float(r.choice([1.5,3,6]))*np.sin((h-7)/10*np.pi),0,None)*((h>7)&(h<17)) if r.random()<.8 else None
    o=HeatPumpOptimizer(ThermalModel(p),OptimizationConfig(target_temp=21.0,pv_export_price=float(r.choice([0.1,0.4])),clamp_planned_levels=bool(r.random()<.5)))
    s0=ThermalState(room_temperature=float(r.choice([19.5,20.8])),slab_temperature=23.,outdoor_temperature=T,dhw_temperature=float(r.choice([40.,46.,52.])),dhw_hours_since_legionella=20.,buffer_tank_temperature=35.)
    res=o.optimize(inputs=solve_inputs(initial_state=s0,prices=np.asarray(prices("winter_typical",st),float)[:96]*r.uniform(.7,1.3,96),outdoor_temps=np.full(96,T),start_time=st,pv_surplus=sur))
    a=np.array(res.power_schedule);b=np.array(res.dhw_power_schedule)
    import hashlib
    print(k,kw,two,T,"both on",int(np.sum((a>1e-6)&(b>1e-6))),"kWh %.4f %.4f"%(a.sum()/4,b.sum()/4),hashlib.sha256(a.tobytes()+b.tobytes()+repr(getattr(res,"dhw_temp_trajectory",None)).encode()).hexdigest()[:8],flush=True)
