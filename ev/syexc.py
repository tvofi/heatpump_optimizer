"""Predicted room excursion of the sized probe if its last command stands 30 min, or to the next cycle at 60 and 120 min."""
import sys
sys.path[:0]=["tests/hastub","custom_components","tests"]
from heatpump_optimizer import sysid as S
from heatpump_optimizer.thermal_model import ThermalParameters
from dataclasses import replace
base=ThermalParameters()
for name,p,q in(("default house, slab",base,None),("light house",replace(base,room_thermal_mass=4.0) if hasattr(base,"room_thermal_mass") else base,None)):
    h=S.HousePlant.of_params(p); cfg=S.SysIdConfig()
    for kw in(3.0,5.0,8.0,12.0):
        hrs=S.probe_step_hours(h,None,21.0,-2.0,kw,cfg)
        if hrs is None: print(name,kw,"kW heat: no probe fits"); continue
        f=lambda x:round(S._predict_step_excursion_plant(h,21.0,-2.0,kw,x,cfg.relax_hours,model=None)[0],2)
        print(name,kw,"kW heat, bound",cfg.max_excursion_c,"K, sized",hrs,"h: peak as sized",f(hrs),"| at 60 min configured",f(hrs+.5),"| at 120 min",f(hrs+1.5),"K")
