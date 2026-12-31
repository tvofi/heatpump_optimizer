"""tank_recovery_hours beside its `>` -> `>=` mutant and a control that adds an hour at a tie."""
import sys, inspect, itertools; sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import away
from heatpump_optimizer.thermal_model import *
src=inspect.getsource(away.tank_recovery_hours); g="    if not heat > 0.0:\n        return 0.0\n"; assert src.count(g)==1
def mk(new):
    ns=dict(vars(away)); exec("from __future__ import annotations\n"+src.replace(g,new),ns); return ns["tank_recovery_hours"]
mut=mk(g.replace("> 0.0",">= 0.0")); ctl=mk(g.replace("> 0.0",">= 0.0")+"    if heat == 0.0:\n        return 1.0\n")
n=tie=d=c=0
fields=ThermalParameters.__dataclass_fields__; pl=[k for k in fields if k == "cop_partload_derate"]; print("part-load fields",pl)
for v,kw,part,u,dt in itertools.product((150.,300.,500.),(0.,1.,2.,5.),(0,1),(0,1),(-20.,-1.,0.,1.,10.)):
    a=dict(dhw_enabled=True,dhw_tank_volume=v,dhw_min_temp=45.,max_electrical_power=kw)
    if part: a.update({k:.2 for k in pl if fields[k].type=="float"})
    if u: a.update(one_store=True,dhw_effectiveness=.85,dhw_charge_below=.7)
    p=ThermalParameters(**a); m=ThermalModel(p); f=p.dhw_store.store_temp_for_tap(45.)
    s=ThermalState(dhw_temperature=f+dt,outdoor_temperature=5.); t=dt==0.
    o=away.tank_recovery_hours(m,s); n+=1; tie+=t; d+=o!=mut(m,s); c+=o!=ctl(m,s)
print(n,"pairs",tie,"ties",d,"differ; control differs on",c)
