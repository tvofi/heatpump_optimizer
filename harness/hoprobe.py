"""Counts, on house3380.py's house (3 days), how often a target under the water because of the draw is taken, and how often the last value is held.
usage: hoprobe.py <tree> /dev/null"""
import sys,collections
import house3380 as h, heatpump_optimizer.arbiter_record as AR
from concurrent.futures import ProcessPoolExecutor
def g(k):
    c=collections.Counter(); o=AR.FeedbackRun.placed
    def pl(s,out,under,floor,level,gap,short,now):
        last=s.loop_c; r=o(s,out,under,floor,level,gap,short,now); c["calls"]+=1
        if r<level-1e-9:
            c["under water"]+=1; c["of them the last value kept" if r==last else "of them stepped under"]+=1
        return r
    AR.FeedbackRun.placed=pl; _,v=h.f(k)
    return k,dict(c),v["kwh"],v["starts"],v["hi"]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(g,[k for k in h.K if k[0]!=.1 and not k[3]]): print(sys.argv[1][-2:],*x,flush=True)
