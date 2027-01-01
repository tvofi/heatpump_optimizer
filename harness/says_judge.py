"""usage: says_judge.py <main.jsonl> <head.jsonl>: limits (b), (c) half a step, (d) 3 % a day, by what the value says against what the pump does."""
import json,sys,re,collections
a,b=[dict(json.loads(l) for l in open(p)) for p in sys.argv[1:3]]; K=[k for k in a if k in b]; G=collections.defaultdict(list)
def bad(k):
    x,y=a[k],b[k]; s=float(re.search(r"step ([\d.]+)",k)[1]); r=[]
    if max(q-p for p,q in zip(x["days"],y["days"]))>(1 if k[0]=="#" else 12): r.append("starts a day")
    if y["hour"]-x["hour"]>2: r.append("starts an hour")
    if y["top"]-x["top"]>s/2: r.append("top")
    if any(q>1.03*p for p,q in zip(x["ed"],y["ed"])): r.append("energy")
    return r
for k in K: G[re.split(r",? step| \(",k)[0]+" | says"+k.split("says")[1]].append(k)
print(len(K),"cases on both")
for g in sorted(G):
    w=[k for k in G[g] if bad(k)]; s=lambda d,f:sum(d[k][f] for k in G[g]); print(f"{g}: {len(G[g])} cases, over {len(w)}; kWh {s(a,'kwh'):.1f} -> {s(b,'kwh'):.1f}, starts {s(a,'starts')} -> {s(b,'starts')}")
    for k in sorted(w,key=lambda k:a[k]["starts"]-b[k]["starts"])[:3]: print("    ",k,bad(k),*((d[k]["kwh"],d[k]["days"],d[k]["hour"],d[k]["top"]) for d in(a,b)))
