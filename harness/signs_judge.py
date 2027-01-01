"""usage: signs_judge.py <base.jsonl> <head.jsonl>; the accepted limits against main: (b) 12 starts in any 24 h and 2 in any one hour over main's highest and over main's same hour,
(c) highest set-point half a step, (d) energy of a day 3 %. Prints every rule's worst cases, smallest case first on request."""
import sys,json,re,collections
a,b=[dict(json.loads(l) for l in open(p)) for p in sys.argv[1:3]]; K=[k for k in a if k in b]
step=lambda k:float(m[1]) if (m:=re.search(r"step ([\d.]+)",k)) else 1.
bins=lambda d,n:collections.Counter(w//n for w in d["starts_at"])
def m(k):
    x,y=a[k],b[k]; d=lambda n:max([v-bins(x,n)[i] for i,v in bins(y,n).items()] or [0])
    e=max((sum(y["by_hour"][i:i+24])-sum(x["by_hour"][i:i+24]))/sum(x["by_hour"][i:i+24]) for i in range(0,len(x["by_hour"]),24))
    return {"b day":(d(1440),12),"b same hour":(d(60),2),"b highest hour":(y["hour"]-x["hour"],2),"c top, steps":((y["top"]-x["top"])/step(k),.5),"d energy %":(round(100*e,1),3)}
M={k:m(k) for k in K}; s=lambda d,f:sum(d[k][f] for k in K); print(len(K),"cases of",len(a),"| kWh",round(s(a,"kwh")),"->",round(s(b,"kwh")),"| starts",s(a,"starts"),"->",s(b,"starts"))
for r in ("b day","b same hour","b highest hour","c top, steps","d energy %"):
    w=sorted(((M[k][r][0],k) for k in K),reverse=True); print(f"{r}: over the limit {sum(v>M[k][r][1] for v,k in w)}; highest",w[0][0] if w else "")
    for v,k in w[:5]:
        if v>M[k][r][1]: print("    ",v,k,*((d[k]["kwh"],d[k]["days"],d[k]["hour"],d[k]["top"]) for d in(a,b)))
for k in K:
    if k.startswith("reporting"): print(k,*((d[k]["kwh"],d[k]["starts"],d[k]["top"]) for d in(a,b)))
