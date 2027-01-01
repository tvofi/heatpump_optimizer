"""One 3 h solve of a two-floor house behind a valve: both floors one emitter kind, or the lower floor two (#5138). Run from the tree to measure."""
import sys, os
os.environ["OMP_NUM_THREADS"]="1"
from pathlib import Path
from dataclasses import replace
t=Path.cwd(); sys.path[:0]=[str(t/p) for p in ("tests/hastub","tests","custom_components")]
import numpy as np
from heatpump_optimizer import optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import solve_inputs
N=12
w={"outdoor_temps":np.linspace(-6.,-3.,N),"wind_speeds":np.full(N,3.),"precipitation":np.zeros(N),"solar_radiation":np.zeros(N)}
s=ThermalState(room_temperature=20.4,slab_temperature=23.,upper_floor_temperature=20.6,lower_floor_temperature=20.2,buffer_tank_temperature=33.,outdoor_temperature=-6.)
bad=0
for valve in ("none","manual","smart_read"):
  for name,low in (("one kind",["floor"]),("two kinds",["floor","radiators"])):
    c={"dhw_enabled":False,"mixing_valve_mode":valve,"two_zone_mode":"on","buffer_tank_volume":500.,"zone_emitters":{"upper":[{"kind":"radiators"}],"lower":[{"kind":k} for k in low]},"upper_floor_emitter":"radiators","lower_floor_emitter":"floor"}
    p=replace(ThermalParameters.from_config(c),dhw_enabled=False,two_zone_enabled=True)
    try: r=om.HeatPumpOptimizer(ThermalModel(p),om.OptimizationConfig()).optimize(inputs=solve_inputs(initial_state=s,prices=np.array([1.,2.,.5]*4),**w)); out="plan %.2f kWh"%(sum(r.power_schedule)*.25)
    except ValueError as e: out="NO PLAN: "+str(e)[:70]; bad+= (valve!="none" and name=="two kinds")
    print(f"{valve:11}{name:10}{out}")
sys.exit(1 if bad else 0)
