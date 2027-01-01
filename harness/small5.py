"""Steps of 0.5 and 1 K: limit (b) without a 2 K step. usage: small5.py <tree> <out.jsonl> [procs]"""
import sys,json,itertools
import attack3 as A
from concurrent.futures import ProcessPoolExecutor,as_completed
V={}
M={"every 5 min":dict(every=5),"every 3 min":dict(every=3),"late 3":dict(lag=3.),"late 5":dict(lag=5.)}
for s,(n,x),(a,b),q,(d,y),h in itertools.product((.5,1.),M.items(),((2.,.5),(1.,.5)),(2.,2.5,3.5),{"stop at 1 h":dict(kill=60),"undisturbed":{},"draw never under +.45":dict(pmin=.95)}.items(),(False,True)):
    if h and a<2: continue
    V[f"step {s} meter {n} start {a} stop {b} {'read' if h else 'unread'} load {q} {d}"]=dict(step=s,start_k=a,stop_k=b,load=q,plan=.5,hours=4.,hyst=h,**x,**y)
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex,open(sys.argv[2],"w") as o:
        for j in as_completed([ex.submit(f,k) for k in V]): o.write(json.dumps(j.result())+"\n"); o.flush()
