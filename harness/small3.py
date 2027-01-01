"""How wide the case over (b) is: one outside stop at 1 h, plan 0.5 kW, hysteresis not read, 5 h. usage: small3.py <tree> <out.jsonl> [procs]"""
import sys,json,itertools
import attack3 as A
from concurrent.futures import ProcessPoolExecutor,as_completed
V={}
for s,(n,x),(a,b),q in itertools.product((.5,1.,2.),{"prompt":{},"late 1":dict(lag=1.),"late 2":dict(lag=2.),"late 3":dict(lag=3.),"late 5":dict(lag=5.),"every 5 min":dict(every=5)}.items(),((2.,.5),(1.,.5),(2.,1.),(3.,1.)),(2.5,3.,4.)):
    V[f"step {s} meter {n} start {a} stop {b} load {q}"]=dict(step=s,start_k=a,stop_k=b,load=q,plan=.5,kill=60,hours=5.,hyst=False,**x)
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex,open(sys.argv[2],"w") as o:
        for j in as_completed([ex.submit(f,k) for k in V]): o.write(json.dumps(j.result())+"\n"); o.flush()
