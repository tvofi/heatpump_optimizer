"""V3 for D6-s10-03. Own metric: what the missing credit costs one plan: electricity (kWh) and money a 24 h plan buys with the detector's
own fire forecast (1.875 kW fading over two hours, 2.11 kWh, from v2_wood.py's crediting cells) against the same plan without it.
Run from the tree: PYTHONPATH=tests/hastub:tests:custom_components python3 <this>"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
from datetime import datetime
import numpy as np
from profiles import prices,weather,house,DT,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
S=datetime(2026,1,15,6)
def fc():
    n=96; k=np.linspace(1,0,9)[:8]; f=np.zeros(n); f[:8]=k; return f*2.11/(f.sum()*DT)
def go(ext,pp,wp):
    p=ThermalParameters.from_config(house()); p.dhw_enabled=False; m=ThermalModel(p)
    o=HeatPumpOptimizer(m,OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=17.0,max_temp=23.0))
    pr=prices(pp,S); ot,wi,ra,so=weather(wp,S)
    st=ThermalState(room_temperature=20.5,slab_temperature=22.0,outdoor_temperature=float(ot[0]),upper_floor_temperature=20.5,lower_floor_temperature=20.5,buffer_tank_temperature=40.0)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so,start_time=S,external_heat_kw=ext))
    w=np.asarray(r.power_schedule,float); return w.sum()*DT,float(np.dot(w,np.asarray(pr)[:len(w)])*DT)
for pp,wp in (('winter_typical','winter_cold'),('winter_extreme','winter_cold'),('winter_typical','winter_mild')):
    a=go(None,pp,wp); b=go(fc(),pp,wp)
    print(f"{pp}/{wp}: without credit {a[0]:.2f} kWh {a[1]:.2f} SEK; with {b[0]:.2f} kWh {b[1]:.2f} SEK; RESULT extra_kwh={a[0]-b[0]:.2f} extra_sek={a[1]-b[1]:.2f}")
