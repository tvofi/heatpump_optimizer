"""cmp.py NAME.. : each budget's table against 'none': plans moved, objective, price of missed hot water, coldest room, work, time."""
import json,sys
L=lambda n:{(d["set"],d["i"]):d for d in map(json.loads,open(f"out/{n}.jsonl"))}
ref=L("none")
print("name rows moved | obj+miss total, median, worst rel | money sum d SEK, worst | missers, miss sum | room min | spent max, spent/budget max | cpu sum,max | dropped rows")
for n in sys.argv[1:]:
    t=L(n); ks=[k for k in t if k in ref]
    tot=lambda d:d["obj"]+d["miss"]
    rel=sorted((tot(t[k])-tot(ref[k]))/abs(tot(ref[k])) for k in ks); abs_=[(round(tot(t[k])-tot(ref[k]),1),k) for k in ks]
    dc=[(round(t[k]["cost"]-ref[k]["cost"],2),k) for k in ks]
    b=t[ks[0]]["budget"]; b=None if b=="none" else float(b)
    dr={}
    for k in ks:
        for w in (t[k]["dropped"] or {}): dr[w]=dr.get(w,0)+1
    print(n,len(ks),sum(t[k]["plan"]!=ref[k]["plan"] for k in ks),"|",round(sum(a for a,_ in abs_),1),f"{100*rel[len(rel)//2]:.2f}%",f"{100*rel[-1]:.1f}%",max(abs_),"|",round(sum(a for a,_ in dc),1),max(dc),"|",sum(t[k]["miss"]>0 for k in ks),round(sum(t[k]["miss"] for k in ks),1),"|",min((t[k]["room"] or 99) for k in ks),min((round((t[k]["room"] or 0)-(ref[k]["room"] or 0),2),k) for k in ks),"|",max(t[k]["spent"] or 0 for k in ks),b and round(max(t[k]["spent"] for k in ks)/b,2),"|",round(sum(t[k]["cpu"] for k in ks),1),max(t[k]["cpu"] for k in ks),"|",dr)
