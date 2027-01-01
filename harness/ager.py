"""The age condition: reports on change only, and every 1 to 5 min. Reporting house (+0.8 K) and a 0.5 K pump with an outside stop. usage: age.py <tree> <out.json>"""
import sys,json
import attack4b as A
from concurrent.futures import ProcessPoolExecutor
R=dict(plan=.5,load=8.,step=1.,sensor=1.,stop_k=5.,start_k=2.,lift=5.,low=.5,bias=.8,hyst=True); S=dict(step=.5,start_k=2.,stop_k=.5,load=3.5,plan=.5,kill=60,hyst=True)
M={"prompt":{},"on change over 0.01 kW":dict(onchg=.01),"on change over 0.05 kW":dict(onchg=.05),"on change over 0.1 kW":dict(onchg=.1),**{f"every {i} min":dict(every=i) for i in(2,3,4,5)}}
V={f"{h}|{m}":dict(b,hours=4.,**x) for h,b in(("reporting house",R),("0.5 K pump",S)) for m,x in M.items()}
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(6) as ex: json.dump(dict(ex.map(f,V)),open(sys.argv[2],"w"))
