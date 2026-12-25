# solver hotfix: own check. argv: which descents raise
import sys, hashlib
sys.path[:0]=["tests/hastub","custom_components"]
from datetime import datetime,timezone
import numpy as np
from heatpump_optimizer import optimizer as o, thermal_model as t
orig=o._scoped_minimize
def solve(name,fail,start=0.0,dhw=True):
    k=[0]
    def m(*a,**kw):
        k[0]+=1
        if fail(k[0]): raise ValueError("descent broke")
        return orig(*a,**kw)
    o._scoped_minimize=m
    p=t.ThermalParameters.from_config({"dhw_temp_entity":"sensor.d"} if dhw else {})
    oc=o.OptimizationConfig()
    import dataclasses
    if start: oc=dataclasses.replace(oc,cycling_cost=start)
    n=oc.n_steps; h=np.arange(n)*0.25; z=np.zeros(n)
    f=o.ForecastSeries(prices=1+0.6*np.sin((h-3)/24*4*np.pi),outdoor_temps=-3+4*np.sin((h-9)/24*2*np.pi),wind_speeds=z+3,precipitation=z,solar_radiation=z,price_known=np.ones(n,bool))
    r=o.HeatPumpOptimizer(t.ThermalModel(p),oc).optimize(inputs=o.SolveInputs(state=t.ThermalState(),forecast=f,start_time=datetime(2026,12,25,11,0,tzinfo=timezone.utc)))
    print(name,"dhw" if dhw else "nodhw","start",start,"|",r.status[:40],"| space",round(sum(r.power_schedule)/4,2),"| arrays",hashlib.sha1(np.array([r.power_schedule,r.dhw_power_schedule or z,r.optimal_setpoints]).tobytes()).hexdigest()[:10],"| descents",k[0],flush=True)
for dhw in (True,False):
  for st in (0.0,0.5):
    solve("none raise ",lambda i:False,st,dhw); solve("all raise  ",lambda i:True,st,dhw); solve("first only ",lambda i:i==1,st,dhw)
