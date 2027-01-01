"""A start hysteresis that is typed in, right or wrong (says), against what the pump does. 24 h a case, #3380's house 3 days. usage: says.py <tree> <out.jsonl> [procs]; judge: says_judge.py"""
import sys,json,itertools,os
import attack5 as A
import house3380w as H
from concurrent.futures import ProcessPoolExecutor,as_completed
V={}
for w,b,s in itertools.product((1.5,2.,3.,5.),(0.,.5,.8,-.5),(1.,.5)): V[f"reporting house (2 under, 5 over), offset {b}, step {s}, says {w}"]=dict(plan=.5,load=8.,step=s,sensor=1.,stop_k=5.,start_k=2.,lift=5.,low=.5,bias=b,says=w,hours=24.)
for w in (.5,1.5,2.,3.,5.):
    for s,m in itertools.product((.5,1.),(True,False)): V[f"#3380 house (0.5 under, 0.5 over), step {s} {'mild' if m else 'cold'}, says {w}"]=("h",s,m,w)
for w,a,s,q,(n,x) in itertools.product((1.5,2.,3.,5.),(1.,2.),(.5,1.,2.),(2.5,4.),{"undisturbed":{},"outside stop":dict(kill=60),"outside stop, late 5":dict(kill=60,lag=5.)}.items()):
    V[f"pump ({a:g} under, 0.5 over), step {s}, load {q}, {n}, says {w}"]=dict(plan=.5,load=q,step=s,start_k=a,stop_k=.5,says=w,hours=24.,**x)
def f(k):
    v=V[k]
    if isinstance(v,tuple): r=H.go(v[1],v[2],True,False,says=v[3]); return k,dict(kwh=r["kwh"],starts=r["starts"],days=r["sd"],ed=r["ed"],top=r["hi"],hour=0,low_stop=r["low_stop"])
    r=A.run(**v); r["ed"]=[r["kwh"]]; return k,r
if __name__=="__main__":
    out=sys.argv[2]; done={json.loads(l)[0] for l in open(out)} if os.path.exists(out) else set()
    with ProcessPoolExecutor(int(sys.argv[3])) as ex,open(out,"a") as o:
        for j in as_completed([ex.submit(f,k) for k in V if k not in done]): o.write(json.dumps(j.result())+"\n"); o.flush()
