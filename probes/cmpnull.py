import json,sys,os
a,b=sys.argv[1:3]; SK=("solve_ms","duration","elapsed","computed_at","_seconds")
for f in sorted(os.listdir(a)):
    if not os.path.exists(f"{b}/{f}"): print(f,"missing"); continue
    x,y=json.load(open(f"{a}/{f}")),json.load(open(f"{b}/{f}")); d={}
    for i,(p,q) in enumerate(zip(x["cycles"],y["cycles"])):
        if p["calls"]!=q["calls"]: d.setdefault("CALLS",[]).append(i)
        if p["problems"]!=q["problems"]: d.setdefault("PROBLEMS",[]).append((i,p["problems"],q["problems"]))
        for part in("state","data"):
            for k in set(p[part])|set(q[part]):
                if p[part].get(k)!=q[part].get(k) and not any(s in k for s in SK): d.setdefault(part+"."+k,[]).append((i,str(p[part].get(k))[:60],str(q[part].get(k))[:60]))
    disk=[k for k in set(x["disk"])|set(y["disk"]) if x["disk"].get(k)!=y["disk"].get(k)]
    print(f, "stores differ:",disk, "fields differ:",len(d))
    for k,v in list(d.items())[:12]: print("    ",k,len(v),str(v[0])[:170])
