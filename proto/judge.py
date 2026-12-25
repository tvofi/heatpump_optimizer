"""judge.py REF NEW: per install, the shortened plan (NEW) beside the pump alone and the full plan (REF), one number each: the objective on the published pair."""
import json,sys,collections
L=lambda n:{d["i"]:d for d in map(json.loads,open(f"out/{n}.jsonl"))}
r,t=L(sys.argv[1]),L(sys.argv[2]); ks=[k for k in t if k in r]
err=[k for k in ks if "error" in t[k] or "error" in r[k]]; ks=[k for k in ks if k not in err]
moved=[k for k in ks if t[k]["plan"]!=r[k]["plan"]]
print("rows",len(ks),"errors",len(err),[ (k,t[k].get("error"),r[k].get("error")) for k in err[:4]],"moved",len(moved),"distinct plans",len({r[k]["plan"] for k in ks}))
s=lambda d:d["score_after"]; al=[k for k in ks if t[k].get("alone") and t[k]["score_alone"] is not None]
w=[(round(s(t[k])-t[k]["score_alone"],2),k) for k in al if s(t[k])>t[k]["score_alone"]+1e-3]
print("against the pump alone: rows",len(al),"dearer number",len(w),sorted(w)[-3:],"gain median",sorted(t[k]["score_alone"]-s(t[k]) for k in al)[len(al)//2] if al else None)
h=[(round(t[k]["after"]["miss"]-t[k]["alone"]["miss"],1),k) for k in al if t[k]["after"]["miss"]>t[k]["alone"]["miss"]+.1]
hr=[(round(r[k]["after"]["miss"]-r[k]["alone"]["miss"],1),k) for k in al if r[k]["after"]["miss"]>r[k]["alone"]["miss"]+.1]
print("  more hot water missed than alone: shortened",len(h),"full",len(hr),sorted(h)[-3:])
hf=[(round(t[k]["after"]["miss"]-r[k]["after"]["miss"],1),k) for k in ks if t[k]["after"]["miss"]>r[k]["after"]["miss"]+.1]
print("  more hot water missed than the full plan",len(hf),sorted(hf)[-5:])
d=sorted((round(s(t[k])-s(r[k]),2),k) for k in ks); rel=sorted((s(t[k])-s(r[k]))/max(abs(s(r[k])),1) for k in ks)
print("against the full plan: number median",d[len(d)//2][0],"worst",d[-4:],"rel worst",round(100*rel[-1],1),"% p95",round(100*rel[int(.95*len(rel))],1),"%")
print("  hours under: sum",sum(r[k]["after"]["under"] for k in ks),"->",sum(t[k]["after"]["under"] for k in ks),"worst",max((t[k]["after"]["under"]-r[k]["after"]["under"],k) for k in ks),"| top max",max(r[k]["after"]["top"] for k in ks),max(t[k]["after"]["top"] for k in ks),"| starts",sum(r[k]["after"]["starts"] for k in ks),sum(t[k]["after"]["starts"] for k in ks))
dr=collections.Counter(w for k in ks for w in (t[k]["dropped"] or {})); print("  dropped",dict(dr),"spent max full",max((r[k]["spent"],k) for k in ks),"short",max((t[k]["spent"],k) for k in ks),"cpu",round(sum(r[k]["cpu"] for k in ks)),round(sum(t[k]["cpu"] for k in ks)))
