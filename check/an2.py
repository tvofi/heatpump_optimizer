exec(open(__import__("os").environ["HOME"]+"/an.py").read().split('print("## 1')[0])
T={n:[p for p in A if p["round"]==n and p["full_window"]] for n in(10,11)}
def f1(x): return "-" if x is None else f"{x:.2f}" if abs(x)<10 else f"{x:.0f}"
print("net = fall of open count:",all(p["in72"]-p["out72"]==len(flow(p["round"],p["t"])[0]["todo"])-len(flow(p["round"],p["t"])[3]["todo"]) for p in A if p["full_window"]))
print("## interval cover, last 5 d and middle: truth in [base,D1], [base,1.65 D1]; no threshold")
for n in T:
    for part,P in o.split(T[n]).items():
        Q=[p for p in P if o.later(p)]; print(n,part,len(Q),*[f"{sum(o.base(p)<=o.left(p)<=k*o.later(p) for p in Q)/len(Q):.2f}" for k in(1,1.65)],"below base",sum(o.left(p)<o.base(p) for p in Q),"width h",f1(st.median(1.65*o.later(p)-o.base(p) for p in Q)))
print("## carry: r10 points refused before the mark existed (31 Oct 15:32 UTC)")
cut=1793460736; P=[p for p in T[10] if p["stranded"]]; print(D(cut),len(P),sum(p["t"]<cut for p in P)); print("r10 date stretches:",[D(p["t"]) for p in T[10] if o.date_of(p)["date"]])
print("r10 strand groups per last5",[ (D(p["t"]),len(flow(10,p["t"])[0]["strand"]),p["stranded"]) for p in T[10][-20::4]])
print("## carries counted as open work, no carry refusal; floor sensitivity; simplifications")
def rep(p):
    s,_,_,b=flow(p["round"],p["t"]); a=set(s["todo"])|set(s["strand"]); c=set(b["todo"])|set(b["strand"])
    q=dict(p); q["open"]=len(a); q["in72"]=0; q["out72"]=len(c)-len(a); q["_m"]=p["merges72"]/p["out72"] if p["out72"] else 1; return q
def core(p,chain=1,close=1,repair=1,fl=.1,lead=1):
    net=(p["out72"]-p["in72"])/72
    if net<=0 or not p["lead_h"]: return None
    m=p.get("_m",p["merges72"]/p["out72"]); parts=max(1,m)*(1+p["repair"]*repair)
    c=(3+(1/max(p["main_ok"] or 0,fl)-1) if close==1 else 3 if close==2 else 0)
    return max(p["open"]/net,chain*p["chain"]*p["lead_h"]*parts)+c
def line(name,fn,gate):
    r=[]
    ok={n:[p for p in T[n] if not gate(p) and fn(p)] for n in T}
    for n in T:
        k=o.factor(fn,ok[21-n])
        for part,P in o.split(ok[n]).items():
            d,m,s,h=o.score(fn,P,k); h65=o.score(fn,P,1.65)[3]; r.append(f"{d}:{f1(m)}h {f1(h)}/{f1(h65)}")
        r.append(f"k{k:.2f}")
    print(f"{name:34s}"," | ".join(r))
allr=lambda p:bool(o.reasons(p)); nc=lambda p:p["age_h"]>6
line("as designed",o.later,allr)
line("part 2 alone",core,allr)
line(" no main-run term, 3 h kept",lambda p:core(p,close=2),allr); line(" no closing work",lambda p:core(p,close=0),allr)
line(" no repair",lambda p:core(p,repair=0),allr); line(" no chain",lambda p:core(p,chain=0),allr); line(" open/net only",lambda p:core(p,chain=0,close=0),allr)
line(" open/net + 3 h",lambda p:core(p,chain=0,close=2),allr)
for fl in(.05,.2,.33): line(f" floor {fl}",lambda p,fl=fl:core(p,fl=fl),allr)
R_={id(p):rep(p) for n in T for p in T[n]}
line("carry groups as open, stale only",lambda p:core(R_[id(p)]),nc)
line("carry groups as open, no refusal",lambda p:core(R_[id(p)]),lambda p:False)
line("part 2, no carry, stale only",core,nc); line("part 2, no refusal",core,lambda p:False)
print("day-to-day jump of D1 (24 h), median/max h:",{n:(lambda J:(len(J),f1(st.median(J)),f1(max(J))))([abs(b["t"]/3600+o.later(b)-a["t"]/3600-o.later(a)) for a,b in zip(T[n],T[n][4:]) if o.later(a) and o.later(b)]) for n in T})
print("## r12 with carry groups as open"); 
for p in A:
    if p["round"]==12 and p["t"]>=1798502400:
        q=rep(p);x=core(q);w=core(p);print(D(p["t"]),"open",p["open"],"->",q["open"],"net72",q["out72"],"D1",D(p["t"]+x*3600) if x else None,"D2",D(p["t"]+1.65*x*3600) if x else None,"| part2",D(p["t"]+w*3600) if w else None,"base",D(p["t"]+o.base(p)*3600))
S=F[12]
print("## r12 biggest steps since 28 Dec")
for a,b in zip(S,S[1:]):
    g=a["todo"]-b["todo"];n_=b["todo"]-a["todo"]
    if b["t"]>1798416000 and len(g)+len(n_)>3: print(D(b["t"]),b["c"][:10],len(a["todo"]),"->",len(b["todo"]),"out",Counter(b["st"].get(k,"removed") for k in g),"in",Counter(b["st"][k] for k in n_),"strand",len(a["strand"]),"->",len(b["strand"]))
import json as J
last=F[12][-1]; r=J.loads(git("show",last["c"]+":dev/programme/rosters/wave-r12-groups.json")); print("## strand at",last["c"][:12])
for x in r["groups"]:
    if x["group"] in last["strand"]:
        I=[i for i,y in enumerate(x["carry"]) if not re.search(r" \[(implemented|moved|dismissed): ([^\]\n]+)\]\Z",y)]
        print(x["group"],I,"|",x["carry"][I[0]][:110])
