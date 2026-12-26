"""water.py DIR: the compare's "water" count read three ways, per row, median of the four variants, K*h of the hot-water tank under a line:
against main's requirement (what compare.py asks), against the plan's own tree's requirement, and under what 40 degC at the tap needs. Each plan on its own tree's plant."""
import collections,glob,json,sys,statistics as st
import numpy as np
D=sys.argv[1]; P={}; O={}
for s in("main","head"):
    for f in glob.glob(f"{D}/{s}.*.jsonl"):
        for l in open(f): d=json.loads(l); P[s,d["set"],d["row"],d["variant"]]=d
    for l in open(f"{D}/on-{s}.jsonl"):
        d=json.loads(l)
        if d["plan"]==s and "error" not in d: O[s,d["set"],d["row"],d["variant"]]=d["dhw"]
rows=sorted({k[1:3] for k in P}); out=[]
under=lambda need,t:.25*float(np.maximum(np.asarray(need)[:len(t)-1]-np.asarray(t[1:])[:len(need)],0).sum()) if len(need) else 0.
for r in rows:
    g={}
    for s in("main","head"):
        x=[(under(P["main",*r,v]["need"],O[s,*r,v]),under(P[s,*r,v]["need"],O[s,*r,v]),under([10+30/.85]*96,O[s,*r,v])) for v in range(4)]
        g[s]=[st.median(c) for c in zip(*x)]
    out.append((r,g))
for i,n in enumerate(("main's requirement","own requirement","40 C at the tap")):
    for set_ in("install","table"):
        R=[g for r,g in out if r[0]==set_]; a=[g["main"][i] for g in R]; b=[g["head"][i] for g in R]
        print(f"{set_:8s}{n:20s} sum {sum(a):.1f} -> {sum(b):.1f} K*h; rows worse by 0.05: {sum(y>x+.05 for x,y in zip(a,b))}, better: {sum(y<x-.05 for x,y in zip(a,b))}; most {max(a):.2f} -> {max(b):.2f}; worst step up {max(y-x for x,y in zip(a,b)):.2f}")
w=sorted(((g["head"][2]-g["main"][2],r,g) for r,g in out),key=lambda x:-x[0])[:6]
for x in w: print(round(x[0],2),x[1],[[round(z,2) for z in x[2][s]] for s in("main","head")])
k=("install",w[0][1][1]) if w[0][1][0]=="install" else rows[0]; h=P["head",*k,0]; m=P["main",*k,0]
print(k); print("need main",[round(v,1) for v in m["need"][:96:6]]); print("need head",[round(v,1) for v in h["need"][:96:6]]); print("T head",[round(v,1) for v in O["head",*k,0][::6]])
