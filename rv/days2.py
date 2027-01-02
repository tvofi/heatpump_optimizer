"""days.py, but the plan believes emitters.nzone_start_uas as it is in the code (first figure by heat loss alone, nameplate by emitter_share), while the
real house has the figure the designer's tables used (the same sum, split by the emitter sizes the person entered)."""
import days as D
from days import *
realuas=base.conf["uas"]; start=np.minimum(b["ua_name"],b["ua_first"]); R=lambda v: round(float(v),2)
def real(x,c,st):
    zp.TRIAL.clear(); zp.TRIAL.update(base.conf,uas=realuas,ceil=c); r=o.model.simulate_trajectory_batch(st,x[None],D.at.ref.weather,dt_hours=.25,step_hours=D.at.h.step_hours); zp.TRIAL.clear(); return r["zone_air"][0],r["zone_slab"][0]
D.real=real; out=dict(K=K,kind=kind,w=w,**kw,entered=[R(v*1000) for v in realuas],start=[R(v*1000) for v in start])
for tag,u in (("entered",realuas),("start",start)):
    conf=dict(base.conf,uas=u); D.base.conf=conf; F=D.arm(None); W=D.arm("w"); out[tag]=dict(first=R(F[0]),law=R(W[0]-F[0]),bill=R(W[1]-F[1]),took=W[2])
print(json.dumps(out),flush=True)
