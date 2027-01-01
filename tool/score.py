import json,os,collections,re
H=os.path.expanduser("~"); J=lambda p:json.load(open(H+p)); ex=lambda p:os.path.exists(H+p)
W=lambda t:set(re.findall(r"[a-z0-9_]{3,}",t.lower()))
if ex("/probe/firings.json"):
    F={o["n"]:o for o in J("/probe/firings.json")}; c=collections.Counter()
    for k in range(4):
        for d in J(f"/diag/fout{k}.json"): o=F[d["n"]]; c[o["aud"],o["set"],d["needed"]]+=1; c["related",o["set"],d["related"]]+=1
    print("PRECISION machine map",dict(c))
if ex("/diag/cout0.json") and ex("/diag/cout1.json"):
    K={o["n"]:o for o in J("/probe/control_key.json")}; c=collections.Counter(); miss=[]
    for j in(0,1):
        for d in J(f"/diag/cout{j}.json"):
            o=K[d["n"]]; known=isinstance(o["src"],int); c["known stale" if known else "hand-tag firing "+o["src"],d["needed"]]+=1
            if known and d["needed"]!="yes": miss.append((o["src"],d["needed"],d["why"][:160]))
            if not known and d["needed"]!="no": print("  hand-tag firing",d["needed"],o["doc"],o["sha"],d["why"][:200])
    print("CONTROL",dict(c)); [print("  missed",m) for m in miss]
if ex("/diag/wout0.json") and ex("/diag/wout1.json"):
    K={o["n"]:o for o in J("/probe/written_key.json")}; c=collections.Counter()
    for j in(0,1):
        for d in J(f"/diag/wout{j}.json"):
            o=K[d["n"]]; c["new text" if o["src"]=="new" else "known false",d["verdict"]]+=1; print("  ",o["src"],o["sha"],d["verdict"],"|",d["statement"][:110],"|",d["why"][:170]) if (o["src"]=="new")==(d["verdict"]=="false") or o["src"]!="new" else 0
    print("WRITE-TIME",dict(c))
if all(ex(f"/diag/dout{j}.json") for j in range(3)):
    K={b["n"]:b["sha"] for b in J("/probe/diffread_key.json")["batch"]}; cul=J("/probe/diffread_key.json")["culprits"]; f={}
    for j in range(3):
        for d in J(f"/diag/dout{j}.json"): f[K[d["n"]]]=d["found"]
    R=[r for r in J("/probe/sample_diagnosed.json") if r["origin"]=="became_false"]; got=0
    for r in R:
        b=max(((len(W(x["quote"])&W(r["sentence"]))/max(1,min(len(W(x["quote"])),len(W(r["sentence"])))),x) for x in f.get(r["culprit"],[])),key=lambda t:t[0],default=(0,None)); got+=b[0]>=.6
        print("  ",r["n"],r["culprit"],round(b[0],2),"|",r["sentence"][:80],"|",(b[1] or {}).get("quote","")[:90])
    print("MAP-FREE recall",got,"of",len(R),"; statements named in",len(f),"merges:",sum(map(len,f.values())),"; in the 4 random merges:",sum(len(v) for k,v in f.items() if k not in cul))
