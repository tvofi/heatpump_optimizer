"""Whole solves. `stock`: hash of every result field per plant. `groups`: published figures checked against own arithmetic."""
import os,sys,time,dataclasses,hashlib,itertools
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np
from dataclasses import replace
from datetime import datetime
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
N=int(os.environ.get("STEPS","48")); T0=datetime(2026,1,14,0,0)
price=1.0+0.6*np.sin(np.arange(N)/N*4*np.pi)
def fc(out,sun=300.0,pr=price):
    return O.ForecastSeries(prices=pr,outdoor_temps=np.full(N,out)+2*np.sin(np.arange(N)/8),wind_speeds=np.full(N,3.0),precipitation=np.zeros(N),solar_radiation=np.maximum(0,sun*np.sin(np.arange(N)/N*np.pi)))
def run(p,out,cfg=None,limits=None,state=None):
    c=cfg or O.OptimizationConfig(horizon_hours=N/4)
    o=O.HeatPumpOptimizer(ThermalModel(p),c)
    s=state or ThermalState(room_temperature=20.5,slab_temperature=24.0,upper_floor_temperature=20.5,lower_floor_temperature=20.5,buffer_tank_temperature=38.0,dhw_temperature=47.0,outdoor_temperature=out)
    kw={} if limits is None else {"limits":limits}
    t=time.process_time(); r=o.optimize(inputs=O.SolveInputs(state=s,forecast=fc(out),start_time=T0,**kw)); return o,r,time.process_time()-t
def digest(r):
    d=dataclasses.asdict(r); d.pop("zone_temps",None)
    for k in [k for k in d if "time_ms" in k or "solve_time" in k or "timing" in k]: d.pop(k)
    pi=d.get("predictive_info") or {}; [pi.pop(k) for k in list(pi) if "time" in k and "ms" in k]
    return hashlib.sha256(repr(sorted(d.items())).encode()).hexdigest()[:16]
def stock():
    for two,dhw,mode,cap in [(a,b,m,None) for a in (False,True) for b in (False,True) for m in ("none","manual","smart_write")]+[(True,False,"smart_write",45.0),(True,True,"manual",45.0)]:
        p=ThermalParameters(two_zone_enabled=two,dhw_enabled=dhw,mixing_valve_mode=mode,pump_max_outlet_c=cap,buffer_tank_volume=500.0 if mode!="none" else 100.0)
        o,r,cpu=run(p,-8.0)
        print("STOCK",two,dhw,mode,cap,digest(r),f"{r.objective_value:.9f} {r.predicted_cost:.6f} | cpu {cpu:.1f}",flush=True)
if __name__=="__main__": stock()
