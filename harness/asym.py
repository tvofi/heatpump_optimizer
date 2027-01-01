"""Round 3, reviewer's own shape on the builder's plant: the pump's stop hysteresis is smaller than the start hysteresis the integration reads.
usage: asym.py <tree> <head tree>; 4 h, load 6, hysteresis read. Prints kWh, starts and highest set-point."""
import itertools
import builder_src as Z
from concurrent.futures import ProcessPoolExecutor
K=[(a,o,s,p,b) for (a,o),s,p,b in itertools.product(((2.,2.),(2.,1.),(3.,1.),(3.,2.),(5.,2.),(5.,3.)),(.1,.5,1.),(.5,1.5),(0.,.8))]
def f(k):
    a,o,s,p,b=k; r=Z.P._sc_loop(hours=4.,start_k=a,stop_k=o,step=s,sensor=max(s,.1),plan=p,bias=b,load=6.,low=.5,kw=1.,hyst=True)
    return k,(round(r["kw"]*4,2),round(r["starts"]*4),max(x[3] for x in r["rows"]))
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for k,v in ex.map(f,K): print(Z.T.name,"start %s stop %s step %s plan %s offset %s"%k,v,sep="|")
