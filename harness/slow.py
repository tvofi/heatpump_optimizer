import sys,json,itertools
import attack5 as A
from signs24 import D
from concurrent.futures import ProcessPoolExecutor
V={f"every {e}|step {s}|{a}/{b}|day":dict(D,step=s,start_k=a,stop_k=b,hyst=True,every=e) for e,s,(a,b) in itertools.product((3,4,6,8,10,15),(.5,1.),((2.,.5),(2.,1.),(3.,1.)))}
V.update({f"every 10|step .5|2/.5|load {l} plan {p}":dict(D,step=.5,start_k=2.,stop_k=.5,hyst=True,every=10,load=l,plan=p) for l in(2.5,3.5,5.,6.) for p in(.5,1.)})
def f(k): return k,A.run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex: json.dump(dict(ex.map(f,V)),open(sys.argv[2],"w"))
