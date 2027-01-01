"""Executed checks of the doubtful rows of the 30-row samples (seed 13). Run from the tree: PYTHONPATH=tests/hastub:tests:custom_components python3 <this>"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ.setdefault(v,"1")
import json,inspect
from datetime import datetime
import numpy as np
from heatpump_optimizer import fault_log,entry_config as ec,assistant_flow,const
from pathlib import Path
H=next(v for v in vars(fault_log).values() if isinstance(v,frozenset) and "no fault" in v)
print("s10[17] texts read as no fault beside OK/normal:",sorted(H))
print("s9[2] factory_settings:\n",inspect.getsource(ec.factory_settings))
tr={k:json.loads(Path(f"custom_components/heatpump_optimizer/translations/{k}.json").read_text()) for k in("da","en")}
def find(o,s,p=()):
    if isinstance(o,str): return [(p,o)] if s in o else []
    return [x for k,v in o.items() for x in find(v,s,p+(k,))]
def at(o,p):
    for k in p: o=o[k]
    return o
for tag,s in (("s9[2]","tilbage til dem fra en ny installation"),("s9[9]","og beskrivelsen, du skriver"),("s9[false]","Home Assistant sender teksten, der vises her, til"),("s8/s10 fault","kode, uanset")):
    for p,t in find(tr["da"],s)[:1]:
        print("\n",tag,"/".join(p),"\n  EN:",at(tr["en"],p)[:900]); par=at(tr["en"],p[:-2] if len(p)>2 else p); 
        if tag!="s9[2]": print("  PAGE:",str(par.get("description") if isinstance(par,dict) else "")[:700])
src=inspect.getsource(assistant_flow); i=src.index("AI_TASK_DOMAIN",src.index("async_call")-50); print("\n",src[max(0,i-1800):i+500])
from profiles import prices,weather,house,DT,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
S=datetime(2026,1,15)
for w in (0.5,1.0,2.0):
    p=ThermalParameters.from_config(house()); p.dhw_enabled=False; o=HeatPumpOptimizer(ThermalModel(p),OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=17.0,max_temp=23.0,price_weight=w))
    pr=prices("winter_typical",S); ot,a,b,c=weather("winter_mild",S); st=ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=float(ot[0]))
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=ot,wind_speeds=a,precipitation=b,solar_radiation=c,start_time=S)); pw=np.asarray(r.power_schedule); x=np.asarray(r.room_temp_trajectory)
    print(f"RESULT s8[15] price_weight={w}: paid per kWh {np.dot(pw,pr[:len(pw)])/pw.sum():.3f} against mean {np.mean(pr):.3f}; room swing {x.max()-x.min():.2f} K")
