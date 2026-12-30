"""Step 2: the seconds of each expensive SystemIdentification.step, which is one job of the process worker. The harness's drive on the shipped
presets and on the gate-passing plants. Clock even, and off by up to 20 s. Run from a tree root."""
import sys, os, runpy, time; from datetime import timedelta
sys.path.insert(0,os.getcwd()); M=runpy.run_path("dev/audit/rounds/round4/D7/sysid_estimator_frontier.py",run_name="fr")
import numpy as np, heatpump_optimizer.sysid as sy
st=sy.SystemIdentification.step; J=[None]; T=[]
def step(self,now,**k):
    ph=self.phase; t=time.process_time(); r=st(self,now if J[0] is None else now+timedelta(seconds=float(J[0].uniform(-20,20))),**k)
    d=time.process_time()-t
    if d>.02: T.append(f"{ph}->{self.phase} {d:.2f}s")
    return r
sy.SystemIdentification.step=step
for name,mult in (("light_new",1.),("typical_slab",1.),("heavy_old",1.),("typical_slab",100.),("heavy_old",100.)):
    for jit in (False,True):
        J[0]=np.random.default_rng(5) if jit else None; T.clear()
        r,_=M["_drive"](M["_plant"](name,mult),.01,M["SEED0"]); print(f"{name} k_s x{mult:.0f} jitter={jit}: {T} -> {r.reason[:90]}",flush=True)
