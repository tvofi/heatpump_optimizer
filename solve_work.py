"""Work in one 12 h solve: batch and step calls, rows stepped, and CPU time per batch row-step. argv: tree"""
import os,sys,time
t=sys.argv[1]; os.chdir(t); sys.path.insert(0,t+"/dev/audit/harnesses" if os.path.exists(t+"/dev/audit/harnesses/r13_step_kernel_equal.py") else sys.argv[2])
import numpy as np, r13_step_kernel_equal as h
rows=h.houses(); sys.path[:0]=[t+"/"+p for p in ("tests/hastub","tests","custom_components")]
from heatpump_optimizer import valve_store as vs, optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel,ThermalState,WeatherSeries
from profiles import solve_inputs
C={}
for n in ("simulate_trajectory_batch","simulate_step","simulate_trajectory"):
    f=getattr(ThermalModel,n)
    def w(self,*a,_f=f,_n=n,**k):
        t0=time.process_time(); r=_f(self,*a,**k); c=C.setdefault(_n,[0,0,0.0]); c[0]+=1; c[2]+=time.process_time()-t0
        if "batch" in _n: c[1]+=np.asarray(a[1] if len(a)>1 else k.get("electrical_power_schedules",np.zeros((0,1)))).size
        return r
    setattr(ThermalModel,n,w)
for name,ev,cfg in rows:
    if name not in h.TIMED or "none" in name: continue
    m=ThermalModel(h.built(cfg,ev,0.0))
    for cap in (1.0,10.0):
        k=dict(second_source=vs.SecondSource(capacity_kw=np.full(48,cap),design_spread_k=5.0),source_cost=np.full(48,0.9))
        C.clear(); t0=time.process_time()
        r=om.HeatPumpOptimizer(m,om.OptimizationConfig(horizon_hours=12)).optimize(inputs=solve_inputs(initial_state=ThermalState(),prices=np.tile([1.,2.,.5,1.5],12),outdoor_temps=np.full(48,-3.),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),**k))
        print(name,cap,f"solve {time.process_time()-t0:.2f} s",{a:(b[0],b[1],round(b[2],2),f"{1e6*b[2]/max(b[1],1):.2f} us/row-step") for a,b in C.items()},"cost",getattr(r,"predicted_cost",getattr(r,"total_cost",None)),flush=True)
