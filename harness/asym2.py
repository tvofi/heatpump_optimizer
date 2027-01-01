"""Round 3: asym.py's fault on the reviewer's own two-node plant (rev_loop.py), 6 h, plan 0.5 kW, and two arms at the head.
usage: asym2.py <tree>. arms: read = the start hysteresis is read; unread; cure = read, and a stop on a low target bars the next for a day there too."""
import sys,itertools
import rev_loop as R
from concurrent.futures import ProcessPoolExecutor
P,PA=R.P,R.PA; H=hasattr(PA.ArbiterState,"coarse_gap_k")
ARM=["read","unread"]+(["cure"] if H else [])
K=[(arm,a,o,s,sn) for a,o in((2.,2.),(2.,1.),(3.,1.),(4.,1.),(4.,2.),(5.,2.)) for s,sn in((1.,1.),(1.,.1),(.5,.1)) for arm in ARM]
I=P._FbCoord.__init__
def f(k):
    arm,a,o,s,sn=k
    def init(c,*x,**y): I(c,*x,**y); c._current_state.space_start_hysteresis_k=None if arm=="unread" else a
    P._FbCoord.__init__=init
    if H:
        g=PA.ArbiterState.__dict__.get("_g") or PA.ArbiterState.coarse_gap_k; PA.ArbiterState._g=g
        PA.ArbiterState.coarse_gap_k=(lambda h,hy,st,now:0. if g(h,None,st,now)==0. else g(h,hy,st,now)) if arm=="cure" else g
    r=R.loop(step=s,sensor=sn,stop_k=o,start_k=a,plan=.5,loss=.06,minutes=360); return k,(r["kwh"],r["starts"],r["set_max"])
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for k,v in ex.map(f,K): print(R.TREE.name,"%s|start %s stop %s step %s sensor %s"%k,v,sep="|")
