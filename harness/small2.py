"""Reduces the case over (b): what in it is needed. usage: small2.py <tree> <out.jsonl> [procs]"""
import sys,json,itertools
import attack3 as A, signs as S
from concurrent.futures import ProcessPoolExecutor,as_completed
B=S.V["late 5, hot water, restart|step 2.0 start 2.0 stop 0.5 unread"]; V={}
for n,x in {"as found":{},"no restart":dict(reboot=()),"no hot water":dict(dhw=()),"neither":dict(dhw=(),reboot=()),"no late meter":dict(lag=0.),"late 2":dict(lag=2.),"late 3":dict(lag=3.)}.items(): V["48 h: "+n]=dict(B,hours=48.,**{k:v for k,v in x.items()})if not set(x)&set() else 0
P=dict(hyst=False,start_k=2.,stop_k=.5)
for s,l,(n,x) in itertools.product((.5,1.,2.),(0.,2.,5.),{
 "hot water 1:00-1:30":dict(load=4.,plan=.5,dhw=((60,90,False),)),"hot water 1:00-1:30, then off":dict(load=4.,plan=.5,dhw=((60,90,True),)),
 "load 6 -> 3 at 2 h":dict(load=[(0,6.),(2,3.)],plan=.5),"load 5 -> 2 at 2 h":dict(load=[(0,5.),(2,2.)],plan=.5),"load 2":dict(load=2.,plan=.5),"load 1.5":dict(load=1.5,plan=.5),
 "plan 1 -> .5 at 2 h, load 3":dict(load=3.,plan=[(0,1.),(2,.5)]),"plan 0/.5 each half hour, load 3":dict(load=3.,plan=[(i/2,(0.,.5)[i%2]) for i in range(24)]),"outside stop at 1 h, load 3":dict(load=3.,plan=.5,kill=60)}.items()):
    V[f"12 h: step {s} late {l:g} {n}"]=dict(P,step=s,lag=l,hours=12.,**x)
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex,open(sys.argv[2],"w") as o:
        for j in as_completed([ex.submit(f,k) for k in V]): o.write(json.dumps(j.result())+"\n"); o.flush()
