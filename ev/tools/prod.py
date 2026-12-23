import sys, itertools, json, pathlib
R=pathlib.Path(sys.argv[1]).resolve(); sys.path[:0]=[str(R/"tests"/"hastub"),str(R/"tests"),str(R)]
from custom_components.heatpump_optimizer.price_model import prices_from_tibber_payload as f
N=float("nan"); tot=[1.5,0,-1,"2","x",None,N,float("inf"),True,{}]; st=["2026-01-01T00:00:00+01:00","bad","",None,5]; lev=[None,"CHEAP"]
def pay(t,m): return {"viewer":{"homes":[{"currentSubscription":{"priceInfo":{"today":t,"tomorrow":m}}}]}}
rows=[dict(total=a,startsAt=b,**({"level":c} if c else {})) for a in tot for b in st for c in lev]+[None,3,"r",[],{}]
out=[]
for r in rows:
    for p in (pay([r],[]),pay([],[r]),pay(None,[r]),pay([rows[0],r],[r,rows[1]])):
        for wrap in (p,{"data":p}):
            try: v=f(wrap)
            except Exception as e: v=type(e).__name__+str(e)
            out.append(repr(v))
import hashlib; print(len(out),"cases, distinct",len(set(out)),hashlib.sha1("\n".join(out).encode()).hexdigest())
