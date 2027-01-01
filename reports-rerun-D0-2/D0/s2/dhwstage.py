"""Hot-water schedule after each planner stage of one cell, with its cost and energy (round 13, D0-s2; mechanism of D0-s2-01).
COMMAND: python3 dev/audit/rounds/round13/D0/s2/dhwstage.py winter_extreme/winter_mild/two-zone/dhw/plain/24h   (export root, PYTHONPATH=tests/hastub)
INSTRUMENTED heatpump_optimizer.dhw_planner:ship_charges and the DhwPlanner stages before it. The LP row is fractional: not runnable as it is.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys; sys.path.insert(0,"dev/audit/rounds/round13/D0/s2")
import race, numpy as np, racelib as R
from unittest import mock
from heatpump_optimizer import dhw_planner as dp
c=sys.argv[1]; o,i=R.problem(c); p=np.asarray(i.forecast.prices)
P=dp.DhwPlanner; pats=[]
def show(n,x):
    if x is None: print(n,None); return
    x=np.asarray(x); k=np.flatnonzero(x>1e-6); print(f"{n:22s} cost={float((x*p[:x.size]).sum()*.25):.3f} kWh={x.sum()*.25:.2f}",[(int(j),round(float(x[j]),2)) for j in k])
def wrap(n):
    f=getattr(P,n)
    def g(self,*a,**k):
        r=f(self,*a,**k); show(n,r if isinstance(r,np.ndarray) or r is None else r); return r
    return mock.patch.object(P,n,g)
sc=dp.ship_charges
def sg(*a,**k):
    r=sc(*a,**k); show("ship_charges",r); return r
import contextlib
with contextlib.ExitStack() as st:
    for n in ("_plan_dhw_min_cost","_plan_dhw_cheapest_first","_apply_dhw_min_run","_repair_dhw_floor"): st.enter_context(wrap(n))
    st.enter_context(mock.patch.object(dp,"ship_charges",sg)); r=o.optimize(inputs=i)
show("shipped",R.plan_of(r)[1]); print("T",np.round(r.dhw_temp_trajectory,1)[64:90].tolist()); print("start_below", i.state.dhw_start_hysteresis_k if hasattr(i,'state') else None)
