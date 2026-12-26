import json,sys,collections as K,statistics as st
R=[json.loads(l) for l in open(sys.argv[1])]; rows=json.load(open(sys.argv[2]))["every accepted plant whole"]
print("houses",len(R),"errors",K.Counter(r["error"][:110] for r in R if "error" in r)); G=[r for r in R if "error" not in r]
print("status",K.Counter(r["status"] for r in G),"no solve",sum(not r["solve_s"] for r in G),"finite",K.Counter(r.get("finite") for r in G))
q=lambda v:[round(x,2) for x in (st.mean(v),st.median(v),sorted(v)[int(.95*len(v))],max(v))]
for k in range(3): print("cycle",k,"CPU s mean/median/p95/max",q([r["cycles"][k][0] for r in G]))
print("sum of 3 cycles, all houses, CPU s",round(sum(c[0] for r in G for c in r["cycles"])))
print("mean of cycles 2,3 by layout",{l:round(st.mean(c[0] for r in G if r["layout"]==l for c in r["cycles"][1:]),2) for l in {r["layout"] for r in G}})
print("writes nothing in 3 cycles",sum(not any(c[2] for c in r["cycles"]) for r in G)); print("services",K.Counter(w[0] for r in G for c in r["cycles"] for w in c[2]))
print("fields not as stored",K.Counter(f for r in G for f in r.get("unread",[])))
same=K.defaultdict(list)
for r in G: same[(r["kwh"],r["dhw_kwh"])].append(r["i"])
print("identical results",{str(k):v for k,v in same.items() if len(v)>1})
print("zero heat",sum((r["kwh"] or 0)==0 for r in G),"by day",K.Counter(r["day"] for r in G))
