import sys
src=open("tail.py").read().split("kind=sys.argv[1]")[0]
exec(src)
from types import SimpleNamespace as NS
from unittest import mock
late=lambda s,h:float(np.sum(np.asarray(s)[np.flatnonzero(np.asarray(h)>1e-6)[-1]+1:])/4)
sp=np.array([1.,1.,3.,4.]); hot=np.array([2.,2.,0.,0.])
for plan,quiet in ((1.,99.),(99.,1.)):
    told=iter((plan,plan,quiet,quiet))
    with mock.patch.object(O,"_lbfgsb_run",lambda f,b,x0,*a:NS(x=np.array(x0),fun=next(told))):
        g=O.descend_quietened(lambda s:O._multi_start_minimize(lambda x:float(np.sum(x)),s,[(0.,9.)]*4),[sp],hot,np.zeros(4))
    print("stand-in",plan,quiet,"->",g.x.tolist(),g.fun)
real=O._multi_start_minimize; serving=[False]
def ms(obj,starts,bounds,args=(),**k):
    r=real(obj,starts,bounds,args=args,**k); s=float(obj(r.x,*args))
    if abs(s-float(r.fun))>1e-9: print(f"   carries {float(r.fun):.3f}, own plan scores {s:.3f}",flush=True)
    return r
if len(sys.argv)>2: O._multi_start_minimize=ms
for c in [float(x) for x in sys.argv[1].split(",")]:
    r,t=run(c); print(f"{c} obj {r.objective_value:.3f} cost {r.predicted_cost:.2f} late {late(r.power_schedule,r.dhw_power_schedule):.2f} miss {r.dhw_breach_cost:.0f} cpu {t:.1f}",flush=True)
