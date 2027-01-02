"""The thermostat's own two floors: the product's reference, started where the product seats it and walked on under its own rule."""
import os,sys,logging
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path[:0]=["tests","custom_components","tests/hastub"]
import numpy as np; logging.disable(50)
import golden as G
from heatpump_optimizer import optimizer as O
orig=O.HeatPumpOptimizer._run if False else None
house=sys.argv[1]; seen={}
real=O._thermostat_held_state
def held(model,state,weather,target,dt=.25):
    h=real(model,state,weather,target,dt); seen.setdefault("held",(round(float(h.upper_floor_temperature),2),round(float(h.lower_floor_temperature),2),target if not isinstance(target,np.ndarray) else target.tolist())); return h
O._thermostat_held_state=held
ro=O.HeatPumpOptimizer.optimize
def go(self,*,inputs):
    r=ro(self,inputs=inputs); print(house,"thermostat's floors (upper, lower, target)",seen.get("held"),"| plan's mean upper",round(float(np.mean(r.upper_temp_trajectory)),2),"lower",round(float(np.mean(r.lower_temp_trajectory)),2)); os._exit(0)
O.HeatPumpOptimizer.optimize=go; G.capture(house,G.SCENARIOS[house])
