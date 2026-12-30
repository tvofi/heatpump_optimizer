"""parity.py <checkout>: scalar against batch of _step_series_lift, bit for bit, same draws; fast path off as a control."""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/custom_components",R+"/tests/hastub"]
import numpy as np
from heatpump_optimizer import valve_store as vs
rng=np.random.default_rng(7); N=600; tot=0
for cb in (.116,.348,.58,.87):
  for cap in (np.inf,2.):
    for hot in (False,True):
      flow,slab=rng.uniform(28,55,N),rng.uniform(20,30,N); tank=rng.uniform(56,75,N) if hot else rng.uniform(20,60,N)
      kw,loss=rng.choice([0.,3.,8.],N),rng.uniform(0,.2,N); q=np.maximum(0.,rng.uniform(.1,.8,N)*(flow-slab))
      if hot: tank[0]=25.  # one cold candidate keeps the batch off the shortcut
      src=vs.SourceStep(cap,None,5.)
      s,r=vs._step_series_lift([(q,slab)],flow,tank,slab,kw,loss,cb,.25,src,15.)
      d=[]
      for i in range(N):
        x,y=vs._step_series_lift([(float(q[i]),float(slab[i]))],float(flow[i]),float(tank[i]),float(slab[i]),float(kw[i]),float(loss[i]),cb,.25,src,15.)
        d.append(max(abs(float(x[0])-s[0][i]),abs(float(y[0])-r[0][i])))
      d=np.array(d); print(f"c_buf {cb} cap {cap} {'hot' if hot else 'mixed'}: {(d>0).sum()} of {N} differ, max {d.max():.1e}")
