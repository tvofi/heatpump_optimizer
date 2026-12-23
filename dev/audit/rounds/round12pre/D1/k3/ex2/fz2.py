#!/usr/bin/env python3
"""D1 R12-pre k3 ex2 non-finding sweep fz2: drives the real parsers/loaders with hostile inputs and prints every
exception type that escapes (dict printed last; {} or only unsanitized/unreachable rows = no finding).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/fz2.py
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
"""
import os
for _t in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import random, sys, math, traceback, copy
sys.path.insert(0,"custom_components")
from heatpump_optimizer import curve_learning, defrost, dhw_draws, draw_range, drift, duty_switch, flow_lift, freq_control, store, driving_grade, fault_log, grid_fee
from heatpump_optimizer.dhw_learning import StandbyCooling
from heatpump_optimizer import dhw_learning
rnd=random.Random(7)
JUNK=[None,True,False,0,-1,1,2.5,-1e9,1e14,10**20,10**400,float("nan"),float("inf"),-float("inf"),"","x","nan","inf","1e400","5",[],[1],[1,2],[1,2,3,4],[[1,2,3,4]],{}, {"a":1},"2026-13-01T00:00", "2026-01-01T00:00:00+00:00","9"*5000]
def mutate(v,d=0):
    r=rnd.random()
    if r<0.3: return rnd.choice(JUNK)
    if isinstance(v,dict):
        v=dict(v)
        for k in list(v):
            if rnd.random()<0.4: v[k]=mutate(v[k],d+1)
            if rnd.random()<0.05: del v[k]
        return v
    if isinstance(v,list):
        v=[mutate(x,d+1) if rnd.random()<0.4 else x for x in v]
        if v and rnd.random()<0.1: v=v[:rnd.randrange(len(v))]
        return v
    return v
bad={}
def run(name,fn,healthy,n=3000):
    for sanit in (True,False):
        for i in range(n):
            p=mutate(copy.deepcopy(healthy))
            if sanit: p=store._sanitize(p)
            try: fn(p)
            except Exception as e:
                k=(name,sanit,type(e).__name__)
                if k not in bad: bad[k]=(repr(p)[:200], traceback.format_exc().strip().splitlines()[-3:])
# healthy payloads from as_dict of defaults with some data
cl=curve_learning.CurveLearner(); run("CurveLearner",curve_learning.CurveLearner.from_dict,cl.as_dict())
dd=defrost.DefrostDerate(); run("DefrostDerate",defrost.DefrostDerate.from_dict,dd.as_dict())
ds=dhw_draws.DrawStats(); h=ds.as_dict(); h["reservoirs"]={"m":[1.0,2.0]}; h["open_kwh"]=1.0; run("DrawStats",dhw_draws.DrawStats.from_dict,h)
dr=draw_range.DrawRange(); run("DrawRange",draw_range.DrawRange.from_dict,dr.as_dict() if hasattr(dr,"as_dict") else {})
fb=flow_lift.FlowCurveBias(); run("FlowCurveBias",flow_lift.FlowCurveBias.from_dict,{"bias_k":1.0,"samples":3})
run("FrequencyMap",freq_control.FrequencyMap.from_dict,{"0":[0.05,3],"5":[0.1,2]})
dsl=duty_switch.DutySwitchLearner(); run("DutySwitch",duty_switch.DutySwitchLearner.from_record,dsl.stored_record())

def cl_load(p):
    c=drift.Cusum(threshold=5.0, drift=0.5); c.load(p)
try:
    run("Cusum",cl_load,{"stat":1.0,"tripped":False,"evidence":["a"],"last_fed":"2026-01-01T00:00:00+00:00","reference":[0.1,0.2],"reference_cov":[0.01,0,0,0.01]})
except Exception as e: print("cusum ctor",e)
from heatpump_optimizer.thermal_model import ThermalParameters
pub=[]
def sc(p):
    s=StandbyCooling(lambda: ThermalParameters(), lambda **k: pub.append(k), None)
    s.load(p if isinstance(p,dict) else {"cooling_rate":p})
    if not math.isfinite(s.rate): raise ValueError("nonfinite rate %r"%(s.rate,))
run("StandbyCooling.load",sc,{"cooling_rate":0.5,"cooling_samples":3})
def sb(p):
    driving_grade.stored_book(p, lambda part: all(isinstance(v,(int,float)) and math.isfinite(v) for v in part.values() if not isinstance(v,str)))
run("stored_book",sb,{"day":"2026-01-01","kwh":1.0,"sek":2.0,"spot_sum":3.0,"spot_h":1.0,"free_streak":0.0})
for k,v in bad.items(): print(k,v)
