import json,random,collections
W="rel/"
last={}
for l in open(W+"rows.jsonl"):
    r=json.loads(l); last[r["site"],r["script"]]=r
rows=[r for r in last.values() if r.get("method")=="plain" and r["status"] in("killed","survived")]
print(len(rows),collections.Counter((r["script"],r["status"]) for r in rows).most_common(60))
random.Random(7).shuffle(rows)
cap=collections.Counter(); out=[]; t=0
lim={"tests/features.py":4,"tests/guard_pins.py":3}
for r in rows:
    k=(r["script"],r["status"])
    if r["script"] in("tests/entities.py","tests/env_drift.py","tests/typing_ruler.py","tests/structure.py","tests/doc_claims.py"): continue
    if cap[k]>=lim.get(r["script"],2) or r["secs"]>1200: continue
    cap[k]+=1; out.append((r["site"],r["script"],r["status"],r["secs"])); t+=r["secs"]
out=sorted(out[:46],key=lambda x:-x[3])
print(len(out),t,collections.Counter(x[2] for x in out))
json.dump([x[:2] for x in out],open("cmp2.json","w"))
