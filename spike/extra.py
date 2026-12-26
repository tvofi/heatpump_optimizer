"""Setups rows.py does not have, and what each rule adds. Usage: python3 extra.py"""
import dataclasses as dc, collections, numpy as np
import setup_check as sc
from rows import plant, WRONG, R
from setup_check import review, QUESTION
def q(vs): return sorted({f"{v.rule}:{'+'.join(v.roles)}" for v in vs if v.state==QUESTION})
def show(name,es): 
    f=[q(review(e)) for e in es]; print(name,"questions in",sum(map(bool,f)),"of",len(es),dict(collections.Counter(x for y in f for x in y)))
N=10; V=[plant(s,pipe="valve") for s in range(N)]
def one(e,flag):
    c=dict(e.c); c["buffer"]=c["hot_water"]; return dc.replace(e,c=c,entity={**e.entity,"buffer":e.entity["hot_water"]},one_tank=flag)
show("one tank, one sensor in both slots, entered so",[one(e,True) for e in V]); show("  the same, two tanks entered",[one(e,False) for e in V])
def away(e,known):
    c=dict(e.c); n=len(c["hot_water"]); c["hot_water"]=np.full(n,20.); return dc.replace(e,c=c,hot_water=np.zeros(n,bool),tank_kept=np.zeros(n,bool) if known else None)
show("tank off while away",[away(e,True) for e in V]); show("  the same without the kept mask",[away(e,False) for e in V])
def direct_one(e): c=dict(e.c); c["loop_return"]=c["pump_return"]; return dc.replace(e,c=c,entity={**e.entity,"loop_return":e.entity["pump_return"]})
show("direct piping, one sensor for both returns, allowed",[direct_one(plant(s)) for s in range(N)])
def moved(e,back):
    c=dict(e.c); x=c["loop_return"].copy(); k=len(x)-back*96; x[:k]=c["pump_return"][:k]; c["loop_return"]=x; return dc.replace(e,c=c)
for b in (0,1,2,3,4,5,7): show(f"loop return repaired {b} days ago",[moved(e,b) for e in V])
show("piping not known, right",[dc.replace(e,loop_apart=None) for e in V])
for d in (-3,3): show(f"two floors: loop on one floor, main thermometer {d:+d} K on the other",[dc.replace(e,c={**e.c,"indoor":e.c["indoor"]+d}) for p in ("buffer","valve") for e in [plant(s,pipe=p) for s in range(N)]])
for em in ("floor","radiators"): show(f"wood tank, {em} fed past the valve",[plant(s,pipe="buffer",wood=True,emitter=em) for s in range(N)])
show("cooling with buffer and valve, summer",[plant(s,pipe="valve",cool=True,season="summer") for s in range(N)])
show("nothing optional entered",[sc.Evidence(c={k:e.c[k] for k in ("indoor","outdoor")},entity={"indoor":"a","outdoor":"b"},max_kw=e.max_kw,min_kw=e.min_kw) for e in V])
print("\nwrong entries found over all rows; and without one rule")
allc=[(w,m(e)) for n,k in R for s in range(4) for e in [plant(s,**k)] for w,m in WRONG.items()]; allc=[(w,x) for w,x in allc if x is not None]
def hits(): return collections.Counter(w for w,x in allc if q(review(x)))
full=hits(); print("all rules",dict(full),"of",dict(collections.Counter(w for w,_ in allc))); keep=sc.RULES
for r in keep:
    sc.RULES=tuple(k for k in keep if k is not r); h=hits(); print("without",r.__name__,{w:h[w]-full[w] for w in full if h[w]!=full[w]})
