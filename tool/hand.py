"""the blind hand tags: recall on the 24 sentences a merge made false, load on 32 random parts, and the blind control batch"""
import json,os,sys,collections,random
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
H=os.path.expanduser("~")
def ch(a):
    M.REPO,c=a; fl,x=M.changed(c+"^1",c); raw={p for p in set(M.tree(c+"^1"))|set(M.tree(c)) if M.tree(c+"^1").get(p)!=M.tree(c).get(p)}
    nm={}
    for p,k,n in x: nm.setdefault(p,set()).update((n,n.split("[")[0].split("#")[0]))
    return c,0,nm,raw,M.git("log","-1","--format=%s",c).strip()[:100]
def hit(tags,fl,x,raw):
    """symbol grain, file grain"""
    nm=x; S=[]
    for t in tags:
        p,_,s=t.partition(":"); s=s.strip("() ")
        if not s: S+= [t] if p in raw else []
        elif any(n==s or n.endswith("."+s) or n.startswith(s+".") for n in nm.get(p,())): S.append(t)
    return S,[t for t in tags if t.split(":")[0] in raw]
if __name__=="__main__":
    M.REPO=repo=os.path.abspath(sys.argv[1]); K={o["k"]:o for o in json.load(open(H+"/probe/hand_key.json"))}
    for j in(0,1):
        for d in json.load(open(H+f"/diag/hout{j}.json")): K[d["k"]]["tags"]=d["tags"]
    D={r["n"]:r for r in json.load(open(H+"/probe/sample_diagnosed.json"))}; ms=[m[0] for m in M.merges(200)]; cul=sorted({D[o["src"]]["culprit"] for o in K.values() if isinstance(o["src"],int)})
    with ProcessPoolExecutor(4) as ex: C={c:(a,b,r,s) for c,a,b,r,s in ex.map(ch,[(repo,c) for c in cul+ms],chunksize=8)}
    rs=rf=0; pos=[]
    for o in K.values():
        if isinstance(o["src"],int):
            d=D[o["src"]]; S,F=hit(o["tags"],*C[d["culprit"]][:3]); rs+=bool(S); rf+=bool(F); print(o["src"],d["culprit"],"symbol",bool(S),"file",bool(F),"| fact",d["fact"][-50:],"| tags",[t.rsplit("/",1)[-1] for t in o["tags"]][:6])
            pos.append(dict(src=o["src"],sha=d["culprit"],subject=C[d["culprit"]][3],doc=o["doc"],line=0,part=o["id"],text=o["text"][:1500],hit=S or F))
    print("RECALL hand tags symbol",rs,"file",rf,"of",len(pos))
    neg=[]; load=collections.defaultdict(list)
    for o in K.values():
        if not isinstance(o["src"],int):
            hh={c:hit(o["tags"],*C[c][:3]) for c in ms}; n=[c for c in ms if hh[c][0]]; f=sum(bool(hh[c][1]) for c in ms); load[o["src"]].append((len(n),f,len(o["tags"])))
            for c in n: neg.append(dict(src=o["src"],sha=c[:10],subject=C[c][3],doc=o["doc"],line=0,part=o["id"],text=o["text"][:1500],hit=hh[c][0]))
    for a,l in load.items(): print("LOAD",a,"parts",len(l),"symbol firings per part over 200 merges",sum(x[0] for x in l)/len(l),"file",sum(x[1] for x in l)/len(l),"tags per part",sum(x[2] for x in l)/len(l),"parts with no tag",sum(x[2]==0 for x in l))
    rng=random.Random(5); print("hand firings",len(neg)); neg=rng.sample(neg,min(36,len(neg))); B=pos+neg; rng.shuffle(B)
    for i,b in enumerate(B,1): b["n"]=i
    json.dump(B,open(H+"/probe/control_key.json","w"),indent=1,ensure_ascii=False)
    for j in(0,1): json.dump([{a:b[a] for a in("n","sha","subject","doc","line","part","text","hit")} for b in B[j::2]],open(H+f"/diag/cin{j}.json","w"),indent=1,ensure_ascii=False)
