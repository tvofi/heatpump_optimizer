import json,sys
L=lambda n:{(d["set"],d["i"]):d for d in map(json.loads,open(f"out/{n}.jsonl"))}
r=L(sys.argv[2] if len(sys.argv)>2 else "none"); t=L(sys.argv[1])
for k in sorted(t,key=lambda k:-(t[k]["obj"]+t[k]["miss"]-r[k]["obj"]-r[k]["miss"]))[:9]:
    a,b=r[k],t[k]; print(k,b.get("what"),"full",a["spent"],"spent",b["spent"],"obj",a["obj"],b["obj"],"miss",a["miss"],b["miss"],"cost",a["cost"],b["cost"],b["dropped"])
