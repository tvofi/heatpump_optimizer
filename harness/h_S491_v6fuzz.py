"""Verifier's fuzz for S491: both arms in one process (the patched _partload_derate IS the mutant: 0.5 -> 0), with a null arm.
Fixed-speed pump (min = max), derate 0.50. Prints every field of the result that differs, and by how much."""
import os, sys, random, time
import harness, numpy as np
from datetime import datetime, timezone
from profiles import house, prices, solve_inputs
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
import dataclasses
seed0, n = int(sys.argv[1]) if len(sys.argv)>1 else 0, int(sys.argv[2]) if len(sys.argv)>2 else 10
ONLY = os.environ.get("ONLY"); orig = tm._partload_derate
st = datetime(2026,1,15,tzinfo=timezone.utc); h = np.arange(96)/4
def solve(seed, mutant):
    r = random.Random(seed); q = np.random.default_rng(seed)
    tm._partload_derate = (lambda v,p=None: 0.0 if orig(v,p)==0.5 else orig(v,p)) if mutant else orig
    kw = r.choice([1.5,2.,3.,4.,5.,6.]); two = r.random()<.35; T = r.choice([-15,-8,-3,3,8])
    over = {}
    if r.random()<.35: over["heat_pump_max_outlet_temp"] = r.choice([50.,55.])
    if r.random()<.3: over["mixing_valve_mode"] = "manual"; over["buffer_tank_volume"] = r.choice([300.,500.])
    if r.random()<.3: over["dhw_daily_consumption"] = 350.
    cfg = house(two_zone=two, heat_pump_max_power=kw, heat_pump_min_power=kw, heat_pump_cop_partload_derate=0.5, **over)
    p = ThermalParameters.from_config(cfg)
    sur = np.clip(r.choice([2,4,7])*np.sin((h-7)/10*np.pi),0,None)*((h>7)&(h<17)) if r.random()<.6 else None
    conf = dict(target_temp=21.0, pv_export_price=r.choice([0.1,0.4]))
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(**conf))
    s0 = ThermalState(room_temperature=r.choice([19.,20.,21.]), slab_temperature=23., outdoor_temperature=float(T), dhw_temperature=r.choice([38.,42.,46.,52.]), dhw_hours_since_legionella=r.choice([20.,160.]), buffer_tank_temperature=35.)
    res = o.optimize(inputs=solve_inputs(initial_state=s0, prices=np.asarray(prices("winter_typical",st),float)[:96]*q.uniform(.7,1.3,96), outdoor_temps=np.full(96,float(T))+3*np.sin((h-9)/24*2*np.pi), start_time=st, pv_surplus=sur))
    return (kw,two,T,over,p.cop_partload_derate), res
def diff(a,b):
    out={}
    for f in dataclasses.fields(a):
        if f.name in ("solve_time_ms",): continue
        x,y=getattr(a,f.name),getattr(b,f.name)
        if repr(x)==repr(y): continue
        try: out[f.name]=float(np.nanmax(np.abs(np.asarray(x,float)-np.asarray(y,float))))
        except Exception: out[f.name]=(str(x)[:60],str(y)[:60])
    return out
for s in range(seed0, seed0+n):
    t=time.time(); tag,a=solve(s,False); _,b=solve(s,True)
    null=diff(a,solve(s,False)[1]) if s%5==0 else "-"
    S,D=np.array(a.power_schedule),np.array(a.dhw_power_schedule)
    print(s,tag,"both-on",int(((S>1e-6)&(D>1e-6)).sum()),"null",null,"cost %.4f/%.4f"%(a.predicted_cost,b.predicted_cost),"DIFF",{k:(float("%.3g"%v) if isinstance(v,float) else v) for k,v in diff(a,b).items()},"%.0fs"%(time.time()-t),flush=True)
