"""Reviewer's own measurement: single runs of whole houses, each in SEK and in another money, today and with the level."""
import os, sys, logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path[:0]=["tests","custom_components","tests/hastub"]; logging.disable(50)
from dataclasses import replace
from datetime import datetime
import numpy as np
from profiles import house, prices, weather, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.currency import price_level
S=datetime(2026,1,15); EUR,JPY=price_level("EUR"),price_level("JPY")
out,wind,rain,sun=weather("winter_cold",S); P=np.asarray(prices("winter_typical",S),float)
H={"stock":{},"leaky":{"loss":1.6},"tight":{"loss":.5},"weak pump":{"pmax":.45},"two zone":{"two":True},"clamped":{"clamp":True},"dear x4":{"dear":4.},"cheap x.3":{"dear":.3},"flat":{"flat":True},"negative hours":{"neg":True},"cold start":{"t0":18.5}}
ARMS=[("SEK w5",1,1,5),("EUR today",EUR,1,5),("EUR level",EUR,EUR,5),("JPY today",JPY,1,5),("JPY level",JPY,JPY,5),
 ("EUR .5 today",EUR,1,.5),("EUR .5 left",EUR,EUR,.5),("EUR .5 restated",EUR,EUR,5),("EUR .2 today",EUR,1,.2),("EUR .2 restated",EUR,EUR,2.3),("EUR 10 today",EUR,1,10),("EUR 10 level",EUR,EUR,10)]
def run(h,k,lv,w):
    p=ThermalParameters.from_config(house(two_zone=bool(h.get("two")),dhw=False))
    if "loss" in h: p=replace(p,heat_loss_coefficient=p.heat_loss_coefficient*h["loss"])
    if "pmax" in h: p=replace(p,max_electrical_power=p.max_electrical_power*h["pmax"])
    pr=P*h.get("dear",1)
    if h.get("flat"): pr=np.full_like(pr,pr.mean())
    if h.get("neg"): pr=pr.copy(); pr[8:24]=-.2*pr.mean()
    t=h.get("t0",21.)
    o=HeatPumpOptimizer(ThermalModel(p),OptimizationConfig(target_temp=21.,min_temp=19.,max_temp=23.,comfort_weight=w,money_level=lv,clamp_planned_levels=bool(h.get("clamp"))))
    st=ThermalState(room_temperature=t,slab_temperature=t+1,outdoor_temperature=float(out[0]),upper_floor_temperature=t,lower_floor_temperature=t,dhw_temperature=50.,buffer_tank_temperature=40.)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr*k,outdoor_temps=out,wind_speeds=wind,precipitation=rain,solar_radiation=sun,start_time=S))
    a=np.array([r.upper_temp_trajectory,r.lower_temp_trajectory] if h.get("two") else [r.room_temp_trajectory],float)
    return r.predicted_cost/k,a.mean(),a.min(),r.compressor_starts
i,n=map(int,sys.argv[1].split("/"))
for name in list(H)[i::n]:
    b=None
    for a,k,lv,w in ARMS:
        c,m,lo,s=run(H[name],k,lv,w); b=b or c
        print(f"{name:15s} {a:16s} cost/k {c:8.2f} ratio {c/b:5.2f} mean {m:6.2f} lowest {lo:6.2f} starts {s}",flush=True)
