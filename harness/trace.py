"""The smallest case, minute by minute. usage: trace.py <tree>"""
import sys
import attack3 as A
AR=A.AR; r=[]; o=A.PA._feedback; 
def g(held,inp,now,*a,**k):
    v=o(held,inp,now,*a,**k); f=held.feedback; r.append((now,inp.power_kw if hasattr(inp,"power_kw") else None,v,getattr(f,"low",None),getattr(held,"low_stop",None))); return v
A.PA._feedback=g
x=A.run(step=2.,start_k=2.,stop_k=.5,load=3.,plan=.5,kill=60,hours=3.,lag=5.); print(sys.argv[1][-4:],{k:x[k] for k in("starts","hour","kwh","top","starts_at","low_stop")})
for n,p,v,l,s in r:
    m=(n-A.T0).total_seconds()/60
    if 58<=m<=92 and m%1<.02: print(f"{m:.0f}:{v}{'k' if l else ''}",end=" ")
print()
