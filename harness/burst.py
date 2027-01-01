"""A meter that reports each minute for b minutes, then is silent for q. usage: burst.py <tree> <out.json> <procs>"""
import sys,json,itertools
import attack6 as A
from signs24 import D
from concurrent.futures import ProcessPoolExecutor
V={f"burst {u}|step {s}|{a}/{b}|day":dict(D,step=s,start_k=a,stop_k=b,hyst=True,burst=u) for u,s,(a,b) in itertools.product(((3,3),(4,6),(4,11),(8,5),(10,20)),(.5,1.),((2.,.5),(3.,1.)))}
V.update({f"every {e}|step .5|2/.5|day":dict(D,step=.5,start_k=2.,stop_k=.5,hyst=True,every=e) for e in(1,2,5,7,12)})
V["every 6|load 3.5"]=dict(D,step=.5,start_k=2.,stop_k=.5,hyst=True,every=6,load=3.5,plan=1.)
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex: json.dump(dict(ex.map(f,V)),open(sys.argv[2],"w"))
