import json,os
S=os.environ["S"]; D={t:{(x:=json.loads(l))[0]:x for i in (0,60,120,180) for l in open(f"{S}/out/hs{i}.{t}")} for t in ("v12","main","prev","head")}
for g in (True,False):
    for t,d in D.items():
        q=[x for x in d.values() if (x[1]=="takes")==g]
        print("takes" if g else "others",t,len(q),"writes/stand/own/overcap",[sum(x[i] for x in q) for i in (3,4,5,6)],"longest",max(x[7] for x in q),"overcap longest",max(x[8] for x in q),"writes",sum(x[9] for x in q))
for b in ("v12","prev"):
    for i,n in ((3,"wrong writes"),(4,"stand"),(5,"own"),(6,"overcap"),(7,"longest wrong")):
        q=[(s,x[1],D[b][s][i],x[i]) for s,x in D["head"].items() if x[i]>D[b][s][i]]; print("head above",b,n,len(q),q[:24])
