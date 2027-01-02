"""Edges of the sure sign: a failed quick solve, one with nothing asked and a broken search, blocked heating, pins, a plan from later."""
import os,sys
T=os.path.expanduser("~/wt-head"); os.chdir(T); sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T+"/tests",T+"/dev/audit/harnesses"]
import numpy as np, r13_quick_solve as q
from dataclasses import replace
from datetime import timedelta
from unittest import mock
from heatpump_optimizer import optimizer as om, plan_in_hand as ph
K="one zone, radiators"
def go(tag,ask="same",edit=lambda i:i,patch=None,**how):
    o,i=q.asked(K,ask); i=edit(replace(i,plan=plan,quick=True,**how))
    try:
        if patch:
            with patch: r=o.optimize(inputs=i)
        else: r=o.optimize(inputs=i)
        print(tag,"| sure",r.sure,"| status",r.status[:60],"| dropped",dict(r.work_dropped),"| kWh",round(float(np.sum(r.power_schedule))/4,1),"| coldest",round(min(r.room_temp_trajectory),2))
    except Exception as e: print(tag,"| RAISES",repr(e)[:200])
o,i=q.asked(K,"same"); t=o.optimize(inputs=i); plan=ph.PlanInHand.of(t,o.model.params)
print("today kWh",round(float(np.sum(t.power_schedule))/4,1))
boom=lambda: mock.patch.object(om,"_multi_start_minimize",side_effect=RuntimeError("boom"))
go("search broken, asked","much cooler",patch=boom())
go("search broken, nothing asked",asked=False,patch=boom())
go("budget tiny, nothing asked",asked=False,edit=lambda i:replace(i,limits=replace(i.limits,work_budget=3000.0)))
go("budget tiny, asked","much cooler",edit=lambda i:replace(i,limits=replace(i.limits,work_budget=3000.0)))
go("space blocked, asked","much cooler",edit=lambda i:replace(i,limits=replace(i.limits,space_blocked=True)))
pins=np.array([0.0]*40+[np.nan]*56)
go("forced off pins",  "much cooler",edit=lambda i:replace(i,limits=replace(i.limits,space_pins=[0.0]*40+[None]*56)))
go("plan starts a step after the solve","much cooler",edit=lambda i:replace(i,plan=replace(plan,start_s=plan.start_s+900)))
go("plan 13 h old","much cooler",edit=lambda i:replace(i,plan=replace(plan,start_s=plan.start_s-13*3600)))
go("no plan","much cooler",edit=lambda i:replace(i,plan=None))
