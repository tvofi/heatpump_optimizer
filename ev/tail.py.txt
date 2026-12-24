import sys,time
sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime
import numpy as np
from plant_cells import cell_plant, cell_state
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
def run(c,pr=(0.5,1.5),prev=None,outlet=55.0):
    o=O.HeatPumpOptimizer(TM.ThermalModel(cell_plant("pump outlet 55 C, combi",buffer_tank_volume=300.0,buffer_max_temp=70.0,pump_max_outlet_c=outlet,heat_loss_coefficient=0.2)),
      O.OptimizationConfig(horizon_hours=12,time_step_minutes=15,target_temp=21.0,min_temp=20.7,max_temp=c))
    if prev is not None: o._prev_shipped_plan=prev
    t=time.process_time()
    r=o.optimize(inputs=solve_inputs(initial_state=cell_state(50.0,None),prices=np.where(np.arange(48)<16,*pr),outdoor_temps=np.full(48,0.0),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),start_time=datetime(2026,1,15)))
    return r,time.process_time()-t
f=lambda a:" ".join(f"{x:.1f}" for x in a)
def show(tag,r,t):
    print(f"{tag}: obj {r.objective_value:.3f} miss {r.dhw_breach_cost:.0f} cost {r.predicted_cost:.2f} deferred {r.deferred_energy_cost:.2f} saving {r.predicted_savings:.2f} cpu {t:.1f} room max {max(r.room_temp_trajectory):.2f}")
    print("  space",f(r.power_schedule)); print("  hot  ",f(r.dhw_power_schedule)); print("  tank ",f(r.buffer_temp_trajectory),flush=True)

kind=sys.argv[1]; real=O._multi_start_minimize; nd=[0]; lb=O._lbfgsb_run
def cnt(*a,**k): nd[0]+=1; return lb(*a,**k)
O._lbfgsb_run=cnt
def ms(obj,starts,bounds,args=(),**k):
    if kind!="as_is" and args and serving[0]:
        hot=np.nonzero(np.asarray(args[0])>1e-6)[0]
        if len(hot):
            s=np.array(starts[0],dtype=float); s[hot[-1]+1:]=[b[0] for b in bounds[hot[-1]+1:]]
            starts=[s]+list(starts[1:]) if kind=='replace' else list(starts)+[s] if kind=='tail' or len(starts)==1 else starts
    return real(obj,starts,bounds,args=args,**k)
O._multi_start_minimize=ms
serving=[False]; at=O._at_exo
def atx(exo,serve,*r): serving[0]=bool(serve); return at(exo,serve,*r)
O._at_exo=atx
for pr in ((0.5,1.5),(0.1,6.0)):
  for c in (21.1,21.2,21.3,21.5,23.0):
    nd[0]=0; r,t=run(c,pr); print(f"{kind} {pr[0]}/{pr[1]} {c} obj {r.objective_value:.3f} miss {r.dhw_breach_cost:.0f} cost {r.predicted_cost:.2f} saving {r.predicted_savings:.2f} end tank {r.buffer_temp_trajectory[-1]:.1f} descents {nd[0]} cpu {t:.1f}",flush=True)
