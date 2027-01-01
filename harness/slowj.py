import json,os
d={t:json.load(open(f"../../out/slow.{t}.json")) for t in("b55","n3","n2") if os.path.exists(f"../../out/slow.{t}.json")}
H=lambda r:[sum(s//60==h for s in r["starts_at"]) for h in range(24)]
T={}
for k in d["b55"]:
    a,b=d["b55"][k],d["n3"][k]; m=max(q-p for p,q in zip(H(a),H(b))); g=k.split("|")[0]+("|grid" if "load" in k else ""); t=T.setdefault(g,[0]*6)
    for i,v in enumerate((1,a["starts"],b["starts"],a["kwh"],b["kwh"],b["starts"]-a["starts"]>12 or m>2)): t[i]+=v
    if b["starts"]-a["starts"]>12 or m>2: print(k,[(d[t][k]["starts"],d[t][k]["kwh"],d[t][k]["top"]) for t in d],m)
print(T)
