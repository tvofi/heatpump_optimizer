from digest import *
import re
def num(s,p):
    m=re.search(p,s or ""); return int(m.group(1)) if m else 0
out=[]
def grp(a,key,lb,unm):
    g=collections.OrderedDict()
    for r in A[a]:
        if r["verdict"].startswith("KEEP"): g.setdefault(key(r),[]).append(r)
    for k,rs in g.items():
        if not unm(rs): continue
        L=max(lb(r)[0] for r in rs); B=max(lb(r)[1] for r in rs)
        if a in("a2","a3"): L=sum(lb(r)[0] for r in rs);B=sum(lb(r)[1] for r in rs)
        if L>10 or B>3: out.append((a,k,len(rs),L,B,rs[0]))
fi=lambda s: int(float(s)) if re.match(r"^[\d.]+$",s or "") else num(s,r"(\d+)")
grp("a1",lambda r:r["mechanism"],lambda r:(num(r["cost"],r"(\d+) lines"),num(r["cost"],r"(\d+) branch")),lambda rs:not any(re.search(r"taken out|measured|out over",r["term_and_effect"]+r["without_it"]) for r in rs))
grp("a2",lambda r:(r["file"],r["item"].split()[0]),lambda r:(fi(r["lines"]),fi(r["branches"])),lambda rs:all(r["basis"].startswith("code") for r in rs))
grp("a3",lambda r:r["group"],lambda r:(fi(r["cost_lines"]),fi(r["cost_branches"])),lambda rs:any(re.search(r"read|commit|not (taken|measured)",r["evidence"],re.I) for r in rs))
grp("a4",lambda r:r["file:line"].split(":")[0]+":"+r["in"],lambda r:(num(r["lines_branches"],r"(\d+) line"),num(r["lines_branches"],r"(\d+) branch")),lambda rs:all(r["experiment"].startswith("read") for r in rs))
grp("a6",lambda r:r["where"].split(":")[0]+":"+r["name"].split(".")[-1]+"/"+r["where"],lambda r:tuple((list(map(int,re.findall(r"\d+",r["cost"])))+[0,0])[:2]),lambda rs:not any("by reading" not in r["evidence"] for r in rs))
grp("a7",lambda r:r["group"],lambda r:(0,0),lambda rs:False)
m=rd("a5","mechanisms.tsv")
for r in m:
    if r["verdict"]!="KEEP": continue
    n=list(map(int,re.findall(r"\d+",r["lines_branches"])))+[0,0]
    if (n[0]>10 or n[1]>3): out.append(("a5",r["mechanism"],0,n[0],n[1],dict(r,item=r["name"])))
if __name__=="__main__":
    import sys
    c=collections.Counter(x[0] for x in out); print(c)
    for x in sorted(out,key=lambda x:-x[3])[:int(sys.argv[1])]:
        r=x[5]; print(x[0],x[1],"n",x[2],"L",x[3],"B",x[4],"|",(r.get("mechanism_title") or r.get("name") or r.get("item") or r.get("text") or "")[:70],"|",(r.get("without_it") or r.get("what_happens_without") or r.get("effect") or "")[:110],"|",(r.get("bar") or "")[:30])
