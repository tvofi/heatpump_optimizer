"""for each diagnosed sentence that a later merge made false: does that merge fire the part that holds it, per grain?"""
import json,sys,os,re,collections,datetime
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docmap as M
def words(t): return set(re.findall(r"[a-z0-9_]{3,}",t.lower()))
def one(a):
    repo,r=a; M.REPO=repo; c=r["culprit"]; doc=r["unit"].split("#")[0]; base=doc.rsplit("/",1)[-1]
    date=lambda s:M.git("log","-1","--format=%cs",s).strip()
    r["culprit_date"]=date(c); r["birth_date"]=date(r["claim_birth"]); r["base_date"]=date(r["baseline"]); r["culprit_subject"]=M.git("log","-1","--format=%s",c).strip()[:90]
    if r["origin"]!="became_false": return r
    t=M.tree(c+"^1"); W=words(r["sentence"]+" ")
    ds=[p for p in t if p==doc] or [p for p in t if p.rsplit("/",1)[-1]==base]
    best=(0,None)
    for p in ds:
        for x in M.parts(t[p],p):
            s=len(W&words(x[3]))/max(1,len(W))
            if s>best[0]: best=(s,(p,)+x)
    r["match"]=round(best[0],2)
    if not best[1]: r["grains"]="no part"; return r
    p,kind,pid,line,text=best[1]; fl,ch=M.changed(c+"^1",c); F,S,C,N=M.mapping(kind,pid,text,M.vocab(c+"^1"))
    r["part"]=f"{p}|{kind}|{pid}|{text[:120]}"; r["grains"]=("F" if F&fl else "")+("S" if S&ch else "")+("N" if N&ch else "")+("C" if C&ch else "")
    r["mapped"]=[len(F),len(S),len(N),len(C)]; fp=r["fact"].split(":")[0]; r["fact_file_mapped"]=any(f.endswith(fp.rsplit("/",1)[-1]) for f in F); r["fact_file_changed"]=any(f.endswith(fp.rsplit("/",1)[-1]) for f in fl)
    bt=M.tree(c); r["edited_then"]=p not in bt or text not in {x[3] for x in M.parts(bt[p],p)}
    return r
if __name__=="__main__":
    H=os.path.expanduser("~"); P={s["n"]:s for s in json.load(open(H+"/packets.json"))}; R=[]
    for k in range(4):
        for d in json.load(open(H+f"/diag/out{k}.json")): R.append({**{a:P[d["n"]][a] for a in("stratum","unit","sentence","baseline","text","seat")},**d})
    R.sort(key=lambda r:r["n"]); print(collections.Counter(r["false"] for r in R),collections.Counter((r["stratum"],r["origin"]) for r in R if r["false"]!="no"))
    R=[r for r in R if r["false"]!="no" and r["culprit"]]
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(one,[(os.path.abspath(sys.argv[1]),r) for r in R]))
    json.dump(R,open(H+"/probe/sample_diagnosed.json","w"),indent=1,ensure_ascii=False)
    dd=lambda a,b:(datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days
    for o in("born_false","reworded_false","became_false"):
        x=sorted(dd(r["culprit_date"],r["base_date"]) for r in R if r["origin"]==o); print(o,len(x),"days stood median",x[len(x)//2],"p90",x[int(.9*(len(x)-1))],"max",x[-1])
    for r in R:
        if r["origin"]=="became_false": print(r["n"],r["stratum"],r["unit"].split("#")[0].split("/")[-1],r["culprit"],r["culprit_date"],"fires:",r["grains"] or "-","map",r.get("mapped"),"fact",r["fact"][-60:],"file mapped",r.get("fact_file_mapped"),"match",r.get("match"),"edited",r.get("edited_then"),"|",r["sentence"][:80])
