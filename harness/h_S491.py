"""Fixed-speed pump (min power = max power), part-load derate 0.50, both as the options form accepts them."""
import harness
import numpy as np, hashlib
from datetime import datetime, timezone
from dataclasses import replace
from profiles import house, prices, weather, solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.config_flow import _partload_errors
st=datetime(2026,1,15,tzinfo=timezone.utc)
for kw,pv,two in ((3.0,False,False),(3.0,True,False),(5.0,True,True),(6.0,False,False)):
    cfg=house(two_zone=two,heat_pump_max_power=kw,heat_pump_min_power=kw,heat_pump_cop_partload_derate=0.5)
    form=_partload_errors(cfg,cfg)
    p=ThermalParameters.from_config(cfg)
    t,w,r,s=weather("winter_cold" if False else "winter",st) if False else (np.full(96,-8.0),np.full(96,3.0),np.zeros(96),np.zeros(96))
    pr=np.asarray(prices("winter_typical",st),float)[:96]
    h=np.arange(96)/4
    sur=np.clip(3.5*np.sin((h-8)/8*np.pi),0,None)*((h>8)&(h<16)) if pv else None
    m=ThermalModel(p); o=HeatPumpOptimizer(m,OptimizationConfig(target_temp=21.0,pv_export_price=0.2))
    s0=ThermalState(room_temperature=20.8,slab_temperature=23.0,outdoor_temperature=-8.0,dhw_temperature=47.0,dhw_hours_since_legionella=20.0,buffer_tank_temperature=35.0)
    res=o.optimize(inputs=solve_inputs(initial_state=s0,prices=pr,outdoor_temps=t,wind_speeds=w,precipitation=r,solar_radiation=s,start_time=st,pv_surplus=sur))
    print(f"{kw} kW pv={pv} two={two} form errors {form} derate in force {p.cop_partload_derate}",
          "space kWh %.3f"%(sum(res.power_schedule)/4),"dhw kWh %.3f"%(sum(res.dhw_power_schedule)/4),
          "first hot-water steps",[i for i,x in enumerate(res.dhw_power_schedule) if x>1e-6][:12],
          "cost %.3f"%res.total_cost if hasattr(res,"total_cost") else "", hashlib.sha256(repr((list(res.power_schedule),list(res.dhw_power_schedule))).encode()).hexdigest()[:10])
import heatpump_optimizer as _h; print(_h.__file__)
