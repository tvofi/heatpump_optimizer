import json,os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
H=os.path.expanduser("~"); M.REPO=os.path.abspath(sys.argv[1]); rng=random.Random(77); out=[]
for r in json.load(open(H+"/probe/sample_diagnosed.json")):
    if r["origin"]=="became_false":
        rev=M.git("rev-parse",r["culprit"]+"^1").strip()
        if r["grains"]=="no part": d,k,i,t="docs/heat-curve.md","para","",r["sentence"]
        else:
            d,k,i,_=r["part"].split("|",3); t=next(x[3] for x in M.parts(M.tree(rev)[d],d) if x[3].startswith(r["part"].split("|",3)[3]) and x[1]==i)
        out.append(dict(src=r["n"],rev=rev,doc=d,id=i,text=t))
old=M.merges(200)[-1][0]
for aud,n in(("user",20),("dev",12)):
    L=[(p,x) for p,s,a in M.docs(old) if a==aud for x in M.parts(s,p) if len(x[3].split())>=8]
    for p,x in rng.sample(L,n): out.append(dict(src=aud,rev=old,doc=p,id=x[1],text=x[3]))
rng.shuffle(out)
for i,o in enumerate(out,1): o["k"]=i
json.dump(out,open(H+"/probe/hand_key.json","w"),indent=1,ensure_ascii=False)
for j in range(2): json.dump([{a:o[a] for a in("k","rev","doc","id","text")} for o in out[j::2]],open(H+f"/diag/hin{j}.json","w"),indent=1,ensure_ascii=False)
print(len(out))
