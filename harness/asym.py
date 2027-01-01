"""Round 3: the start hysteresis is read and the pump stops nearer its set-point than that. usage: asym.py <tree> <plant tree>
4 h, plan 0.5 kW, the head's plant. 'unread': the same pump with nothing configured. 'CURE': the one-day bar after a stop on a low
target applied with a hysteresis read too."""
import sys,ast,math; from pathlib import Path
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
P.math=math; n=next(n for n in ast.parse((Path(sys.argv[2])/"tests/plants.py").read_text()).body if getattr(n,"name","")=="_sc_loop")
exec(compile(ast.Module([n],[]),"l","exec"),P.__dict__)
import heatpump_optimizer.arbiter_record as AR
H=hasattr(AR.ArbiterState,"coarse_gap_k")
V=[(st,a,b,l) for st in(.5,1.,2.) for a,b in((1.5,.5),(2.,.5),(3.,.5),(2.,1.),(3.,1.),(5.,1.),(3.,2.),(5.,2.),(2.,2.),(4.,4.)) for l in(3.,4.5,6.)]
def f(a):
    (st,s,b,l),how=a
    if how=="CURE":
        o=AR.ArbiterState.coarse_gap_k
        AR.ArbiterState.coarse_gap_k=lambda self,h,k,now: 0. if self.low_stop is not None and timedelta(0)<=now-self.low_stop<AR.LOW_STOP_FOR else o(self,h,k,now)
    r=P._sc_loop(step=st,start_k=s,stop_k=b,load=l,kw=1.,hours=4.,hyst=how!="unread")
    return round(r["starts"]*4),round(r["kw"]*4,2),max(x[3] for x in r["rows"])
if __name__=="__main__":
    with ProcessPoolExecutor(3,max_tasks_per_child=4) as ex:
        hows=("read","unread","CURE") if H else ("read",); J=[(v,h) for v in V for h in hows]; R=dict(zip(J,ex.map(f,J)))
        for v in V: print("step %s start %s stop %s load %s"%v,"| (starts, kWh, max)",*(f"{h} {R[v,h]}" for h in hows),flush=True)
