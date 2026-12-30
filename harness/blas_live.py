"""usage: blas_live.py <tree>  Which real thread pools does the tree's pin hold, against threadpoolctl's view, and what is pinned inside a solve."""
import os, sys, json, threading, time
T=sys.argv[1]; sys.path[:0]=[T+"/custom_components", T, T+"/tests/hastub"]
import numpy as np
from heatpump_optimizer import optimizer as o
import threadpoolctl as t
def view(): return {os.path.basename(p["filepath"]).split("-")[0]: p["num_threads"] for p in t.threadpool_info()}
c=o._blas_threads
held=[os.path.basename(h.path).split("-")[0] for h in c._handles] if hasattr(c,"_handles") else [os.path.basename(i["filepath"]).split("-")[0] for i in c.info()]
seen=[]
def obj(x,*a):
    if not seen: seen.append(view())
    return float(x@x)
b=view()
r=o._scoped_minimize(obj,np.ones(3),method="L-BFGS-B",bounds=[(-1.,1.)]*3)
print(json.dumps(dict(controller=type(c).__name__,held_at_import=held,before=b,during=seen[0],after=view(),x=float(abs(r.x).max()))))
# two overlapping solves, second leaves last: does the process keep one thread afterwards?
lim=(lambda:c.limit(limits=1)); e1=threading.Event(); e2=threading.Event(); n=[]
def A():
    with lim(): e1.set(); e2.wait()
def B():
    e1.wait()
    with lim():
        e2.set(); ta.join(); n.append(view())
ta=threading.Thread(target=A); tb=threading.Thread(target=B); ta.start(); tb.start(); tb.join()
print(json.dumps(dict(overlap_during_B_after_A_left=n[0], overlap_after=view())))
