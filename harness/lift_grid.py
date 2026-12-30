"""lift_grid.py <checkout>: _step_series_lift against a 1500-slice walk and against fixed 8 substeps; scalar against batch, bit for bit."""
import sys, inspect; R=sys.argv[1]; sys.path[:0]=[R+"/custom_components",R+"/tests/hastub"]
import numpy as np
from heatpump_optimizer import valve_store as vs
f=vs._step_series_lift
rng=np.random.default_rng(7); N=1500
def ref(q,flow,slab,tank,kw,loss,cb,dt,src,n=1500):
    t=tank.copy(); A=B=0.; h=dt/n
    for _ in range(n):
        s,r=vs.series_lift([(q,slab)],flow,t,lambda d:vs.tank_bounded_draw(d,kw,loss,cb,t,slab,h),src,15.)
        A=A+s[0]/n; B=B+r[0]/n; t=t+(kw-s[0]-loss)*h/cb
    return A,B
def forced(n):
    s=vs._lift_substeps; vs._lift_substeps=lambda *a:n
    return s
print("volume L, step min, UA x, cap | n | store err mean max | source err mean max | same at n=8 max | scalar!=batch count, max | energy")
for vol,cb in ((100,.116),(300,.348),(500,.58),(750,.87),(1000,1.16),(2000,2.32)):
  for dt in (.25,1.):
    for ua in (1.,3.):
      flow,slab,tank=rng.uniform(28,55,N),rng.uniform(20,30,N),rng.uniform(20,60,N)
      kw,loss=rng.choice([0.,3.,8.],N),rng.uniform(0,.2,N)
      q=ua*np.maximum(0.,rng.uniform(.1,.8,N)*(flow-slab))
      for cap in (np.inf,2.,6.):
        src=vs.SourceStep(cap,None,5.)
        a,b=ref(q,flow,slab,tank,kw,loss,cb,dt,src)
        s,r=f([(q,slab)],flow,tank,slab,kw,loss,cb,dt,src,15.)
        es,er=np.abs(s[0]-a),np.abs(r[0]-b); n=e8="-"
        if hasattr(vs,"_lift_substeps"):
            n=vs._lift_substeps(dt,cb,cap); o=forced(8); s8,_=f([(q,slab)],flow,tank,slab,kw,loss,cb,dt,src,15.); vs._lift_substeps=o; e8="%.2f"%np.abs(s8[0]-a).max()
        d=[]
        for i in range(0,N,5):
            x,y=f([(float(q[i]),float(slab[i]))],float(flow[i]),float(tank[i]),float(slab[i]),float(kw[i]),float(loss[i]),cb,dt,src,15.)
            d.append(max(abs(float(x[0])-s[0][i]),abs(float(y[0])-r[0][i])))
        d=np.array(d); print(f"{vol:5d} {dt*60:3.0f} x{ua:.0f} cap {cap:3} | n={n} | {es.mean():.3f} {es.max():5.2f} | {er.mean():.3f} {er.max():5.2f} | {e8} | {(d>0).sum()} {d.max():.1e}",flush=True)
