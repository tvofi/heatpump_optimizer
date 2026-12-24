import sys,time,json,hashlib
sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime
import numpy as np
from plant_cells import cell_plant, cell_state
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
tag=sys.argv[1]; out=open(sys.argv[2]+tag+".jsonl","w")
n=[0]; real=O._multi_start_minimize
def ms(*a,**k): n[0]+=1; return real(*a,**k)
O._multi_start_minimize=ms
sel=sys.argv[3] if len(sys.argv)>3 else "all"
for outlet in (55.0,None):
  for pr in ((0.5,1.5),(0.1,6.0)):
    for c in (21.1,21.2,21.3,21.5,23.0):
      if sel=="cap" and outlet is None: continue
      o=O.HeatPumpOptimizer(TM.ThermalModel(cell_plant("pump outlet 55 C, combi",buffer_tank_volume=300.0,buffer_max_temp=70.0,pump_max_outlet_c=outlet,heat_loss_coefficient=0.2)),
        O.OptimizationConfig(horizon_hours=12,time_step_minutes=15,target_temp=21.0,min_temp=20.7,max_temp=c))
      n[0]=0; t=time.process_time()
      r=o.optimize(inputs=solve_inputs(initial_state=cell_state(50.0,None),prices=np.where(np.arange(48)<16,*pr),outdoor_temps=np.full(48,0.0),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),start_time=datetime(2026,1,15)))
      t=time.process_time()-t
      d=dict(cell=f"{'cap55' if outlet else 'nocap'} {pr[0]}/{pr[1]} {c}",cpu=round(t,1),ms=n[0],obj=round(float(r.objective_value),4),miss=round(float(getattr(r,"dhw_breach_cost",-1)),1),cost=round(r.predicted_cost,3),defer=round(r.deferred_energy_cost,3),save=round(r.predicted_savings,3),tank=round(float(np.max(r.buffer_temp_trajectory)),1),end=round(float(r.buffer_temp_trajectory[-1]),1),
        plan=hashlib.sha1(np.round(np.r_[r.power_schedule,r.dhw_power_schedule],4).tobytes()).hexdigest()[:8])
      print(json.dumps(d),file=out,flush=True); print(tag,*d.values(),flush=True)
