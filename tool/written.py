"""write-time control: parts that were false the day they were written, mixed unmarked with random new or changed parts"""
import json,os,sys,random,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
H=os.path.expanduser("~"); M.REPO=os.path.abspath(sys.argv[1]); rng=random.Random(41); B=[]
W=lambda t:set(re.findall(r"[a-z0-9_]{3,}",t.lower()))
R=[r for r in json.load(open(H+"/probe/sample_diagnosed.json")) if r["origin"] in("born_false","reworded_false") and r["false"]=="yes"]; rng.shuffle(R)
for r in R:
    t=M.tree(r["culprit"]); doc=r["unit"].split("#")[0]; w=W(r["sentence"]); best=(0,)
    for p in [p for p in t if M.audience(p) or p==doc]:
        for x in M.parts(t[p],p):
            s=len(w&W(x[3]))/max(1,len(w))
            if s>best[0]: best=(s,p,x)
    if best[0]>=.6 and sum(b["src"]!="new" for b in B)<26: B.append(dict(src=r["n"],sha=r["culprit"],doc=best[1],part=best[2][1],text=best[2][3][:1800],match=round(best[0],2)))
k=len(B); ms=[m[0] for m in M.merges(200)]; rng.shuffle(ms)
for c in ms:
    A,T=M.tree(c+"^1"),M.tree(c); new=[(p,x) for p in T if M.audience(p) and A.get(p)!=T[p] for x in M.parts(T[p],p) if x[3] not in ({y[3] for y in M.parts(A[p],p)} if p in A else set()) and len(x[3].split())>7]
    if new and len(B)<2*k: p,x=rng.choice(new); B.append(dict(src="new",sha=c[:10],doc=p,part=x[1],text=x[3][:1800]))
rng.shuffle(B)
for i,b in enumerate(B,1): b["n"]=i
json.dump(B,open(H+"/probe/written_key.json","w"),indent=1,ensure_ascii=False); print(k,len(B),sum(len(b["text"].split()) for b in B))
for j in(0,1): json.dump([{a:b[a] for a in("n","sha","doc","part","text")} for b in B[j::2]],open(H+f"/diag/win{j}.json","w"),indent=1,ensure_ascii=False)
