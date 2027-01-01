import json,sys
W="@ROOT@/work/"
S={s["id"]:s for s in json.load(open(W+"sites.json"))}
O=json.load(open(W+"order.json"))
rows=[json.loads(l) for l in open(W+"rows.jsonl")]
for n in ("features","features_plan","features_model","features_actuation","entities","guard_pins"):
    d=json.load(open(W+"trace/%s.json"%n)); t=d["times"]; c=[0]
    for x in t: c.append(c[-1]+x)
    print("==",n)
    for r in rows:
        if r.get("batch")=="011837" and r["script"]=="tests/%s.py"%n and r["status"]=="killed":
            u=d["reach"].get(r["site"]); 
            print("  secs",round(r["secs"]),"firstreach",u and (u[0],round(c[u[0]]),"of",round(c[-1])),"nreach",u and len(u), r["check"][:50])
    f=[c[min(d["reach"][i])] for i in O if S[i]["kb"]=="tests/%s.py"%n and i in d["reach"]]
    al=[i for i in O if S[i]["kb"]=="tests/%s.py"%n]
    print(n,"sites",len(al),"reached",len(f),"mean prefix",round(sum(f)/max(1,len(f))),"at unit0..import",sum(1 for x in f if x<20))
