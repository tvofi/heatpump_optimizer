import json
last={}
for l in open("rel/rows.jsonl"):
    r=json.loads(l)
    if r.get("method")=="plain": last[r["site"],r["script"]]=r
n=e=0
for l in open("rel/compare.jsonl"):
    r=json.loads(l); p=last[r["site"],r["script"]]; n+=1; e+=p["status"]==r["status"]
    print("same" if p["status"]==r["status"] else "DIFF",r["script"][6:],p["status"],r["status"],round(p["secs"]),round(r["secs"]),"" if p["check"]==r["check"] else (p["check"][:60],r["check"][:60]))
print(n,"equal",e)
