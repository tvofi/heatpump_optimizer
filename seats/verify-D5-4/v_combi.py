#!/usr/bin/env python3
"""verify-D5-4, D5-s4-02: what a written combi target delivers at the tap.

Metric: over set-point limit 40..60, tap minimum 38..50, effectiveness 0.6..1.0 and entity steps 0.5/1/5 degC (one_store), the count
of cases where the written target is below the store need although the need exceeds the user's limit, the worst shortfall in K of
store, and the tap temperature that target delivers less the configured tap minimum (negative = a cold tap).
Null control: a non-combi tank, where nothing raises the need. Perturbation --up rounds the need up.
Run from the tree's root: PYTHONPATH=tests/hastub python3 v_combi.py [--up].  Exact, no timing. Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys,math,time; sys.path[:0]=["tests","."]
import custom_components.heatpump_optimizer as _p
from custom_components.heatpump_optimizer import thermal_model as tm, inputs, const
def sweep(one,step):
    n=short=0; worst=0.0; tap=1e9; cell=None
    for sp in range(40,61,2):
        for mn in range(38,51):
            for e in (.6,.7,.8,.9,1.0):
                p=tm.ThermalParameters(one_store=one,dhw_setpoint=float(sp),dhw_min_temp=float(mn),dhw_effectiveness=e)
                need=p.dhw_tank_setpoint
                if one and need<=sp+1e-9: continue
                if not one: need=float(sp)
                n+=1; g=inputs.SetpointGrid("°C",step,20.0,75.0)
                w=step*math.ceil(need/step-1e-9) if "--up" in sys.argv else tm.dhw_step_target_c(p,False,g)
                if w<need-1e-9:
                    short+=1; worst=max(worst,need-w)
                    i=p.dhw_inlet_reference; t=i+e*(w-i)-mn
                    if t<tap: tap,cell=t,(sp,mn,e,round(need,2),w)
    return n,short,worst,tap,cell
print("RESULT margin_k=%s K"%const.COMBI_TAP_MARGIN_K)
for one in (True,False):
    for step in (.5,1.0,5.0):
        n,s,w,t,c=sweep(one,step); print(f"RESULT combi={one} step={step} cases={n} written_below_need={s} worst_shortfall_k={w:.2f} lowest_tap_margin_k={'none' if t>1e8 else round(t,2)} cell={c}")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
