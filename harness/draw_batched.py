"""Step 4 on the harness's own draws, head only: the fit with the stepped rollout and with the batched probe of compare.py, same seeds; then again
with the recorded instants jittered by up to 20 s, as a live update clock gives them. usage: draw_batched.py"""
import sys, io, contextlib, time; sys.argv=sys.argv[:1]
from datetime import timedelta
with contextlib.redirect_stdout(io.StringIO()): import compare as c
import numpy as np
sy=c.sy; M=c.M; stepped=sy._simulate_slab_path
J=[None]; st=sy.SystemIdentification.step
def step(self,now,**k): return st(self, now if J[0] is None else now+timedelta(seconds=float(J[0].uniform(-20,20))), **k)
sy.SystemIdentification.step=step
for name,sig in (("typical_slab",.01),("heavy_old",.05)):
  p=M["_plant"](name,100.)
  for jit in (False,True):
    for tag,f in (("stepped",stepped),("batched",c.batched)):
        J[0]=np.random.default_rng(5) if jit else None
        n=[0]
        def g(*a,**k): n[0]+=1; return f(*a,**k)
        sy._simulate_slab_path=g; t=time.process_time(); r,ua=M["_drive"](p,sig,M["SEED0"]); t=time.process_time()-t
        print(f"{name} s={sig} jitter={jit} {tag}: cpu={t:.2f}s rollouts={n[0]} ua/true={(r.heat_loss_kw_per_c or float('nan'))/ua:.15f} hw={r.ua_profile_halfwidth} told={r.ua_told_halfwidth} {r.reason[:50]}",flush=True)
