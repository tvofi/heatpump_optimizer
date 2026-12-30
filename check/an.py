import json,pickle,os,sys,statistics as st,subprocess,re,datetime as dt
from bisect import bisect_right
from collections import Counter
H=os.environ["HOME"]; sys.path.insert(0,H+"/wt-review"); import one_date as o
A=json.load(open(H+"/wt-review/points.json")); F={n:pickle.load(open(f"{H}/facts{n}.pkl","rb")) for n in (10,11,12)}
D=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime("%d%b %H:%M")
def git(*a): return subprocess.run(["git",*a],capture_output=True,text=True,check=True).stdout
def chain(s):
    A_=s["after"]; m={}
    def d(k,sn):
        if k in sn: return 0
        if k not in m: m[k]=1+max((d(a,sn|{k}) for a in A_[k] if a!=k),default=0)
        return m[k]
    return max((d(k,frozenset()) for k in A_),default=0)
def flow(n,t):
    S=F[n];T=[s["t"] for s in S];i=bisect_right(T,t)-1;j=bisect_right(T,t-259200)-1
    q=S[max(j,0):i+1]; inn=[];out=[]
    for a,b in zip(q,q[1:]):
        inn+=[(k,a["st"].get(k)) for k in b["todo"]-a["todo"]]; out+=[(k,b["st"].get(k)) for k in a["todo"]-b["todo"]]
    return S[i],inn,out,S[max(j,0)]
M=[]
for l in git("log","--first-parent","--since=2026-10-12","--format=%ct|%P|%s","origin/main").splitlines():
    t,p,s=l.split("|",2);p=p.split()
    if len(p)>1 and "/fix/" in s: M.append((int(t),p,s))
iso=lambda s:dt.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()
R=[l.split() for l in open(H+"/wt-review/main-runs.txt") if l.strip()]
print("## 1 ten points a round: published / mine");bad=0
for n in (10,11):
    P=[p for p in A if p["round"]==n and p["full_window"]]; 
    for p in [P[round(i*(len(P)-1)/9)] for i in range(10)]:
        s,i,u,_=flow(n,p["t"]); m=[x for x in M if p["t"]-259200<x[0]<=p["t"]]; L=[]
        for t,q,_s in m:
            z=git("log","--no-merges","--format=%at",f"{q[0]}..{q[1]}").split()
            if z:L.append((t-min(map(int,z)))/3600)
        r=[x[2] for x in R if p["t"]-259200<iso(x[1])<=p["t"] and x[2] in("success","failure")]
        mine=dict(open=len(s["todo"]),chain=chain(s),stranded=sum(s["strand"].values()),in72=len(i),out72=len(u),merges72=len(L),lead_h=round(st.median(L),1),main_ok=round(r.count("success")/len(r),2) if r else None)
        d={k:(p[k],v) for k,v in mine.items() if p[k]!=v}; bad+=bool(d); print(n,D(p["t"]),"same" if not d else d)
print("differ",bad,"of 20")
print("## 2 what the exits are, whole round")
for n in F:
    S=F[n];c=Counter();e=Counter()
    for a,b in zip(S,S[1:]):
        for k in a["todo"]-b["todo"]: c[b["st"].get(k,"removed")]+=1;e[k]+=1
    print(n,"exits",sum(c.values()),"distinct",len(e),dict(c))
for t in ("30Dec 18",):
    p=[p for p in A if p["round"]==12][-1]; s,i,u,_=flow(12,p["t"]);print("r12 last",Counter(x[1] for x in u),"in from",Counter(x[1] for x in i),"distinct out",len({k for k,_ in u}),"both ways",len({k for k,_ in u}&{k for k,_ in i}))
    print("strand",len(s["strand"]),sum(s["strand"].values()),Counter(s["st"][k] for k in s["strand"]))
print("first marks by round: carry strand first/last nonzero"); 
for n in F:
    z=[(s["t"],sum(s["strand"].values())) for s in F[n]]; nz=[t for t,v in z if v]; print(n,D(nz[0]),D(nz[-1]),"end",z[-1][1], "at close",[v for t,v in z if t<=([p["close"] for p in A if p["round"]==n][0] or 9e9)][-1])
T={n:[p for p in A if p["round"]==n and p["full_window"]] for n in(10,11)}
print("## 4 refusal sets (rule later of both; inflow unavoidable: part 2 has no value). kept set -> dated, miss, held@1.65, in last 5d")
from itertools import combinations
for ks in [()]+[c for r in (1,2,3) for c in combinations(("carry","inflow","stale"),r)]:
    line=[]
    for n in T:
        for part,P in o.split(T[n]).items():
            d,m,sg,h=o.score(o.later,P,1.65,gate=lambda p:set(o.reasons(p))&set(ks)); line.append(f"{d}/{len(P)} {'-' if m is None else round(m)}h {'-' if h is None else round(h,2)}")
    print(ks or "none"," | ".join(line))
print("carry stale interplay middle only miss refused/not:",[(n,[round(st.median(abs(o.part2(p)-o.left(p)) for p in T[n] if o.part2(p) and o.left(p)>120 and bool(p["stranded"])==b)) for b in(True,False)]) for n in T])
print("## 3 end switch: use base x k once base<=thr. fit thr on one round, test on other")
def sw(th,f=o.later): return lambda p:(o.base(p) if o.base(p) and o.base(p)<=th else f(p))
for f,nm in((o.later,"later"),(o.part2,"part2")):
  for th in (0,24,36,48,60,72,96,120):
    r=[]
    for n in T:
        oth=T[21-n];k=o.factor(sw(th,f),oth)
        for part,P in o.split(T[n]).items():
            d,m,sg,h=o.score(sw(th,f),P,k); r.append(f"{d} {m:.0f}h {h:.2f}")
        r.append(f"f{k:.2f}")
    print(nm,th," | ".join(r))
print("base value ranges: middle min, last5 max",[(n,round(min(o.base(p) for p in T[n] if o.left(p)>120)),round(max(o.base(p) for p in T[n] if o.left(p)<=120))) for n in T])
print("in==out",sum(p["in72"]==p["out72"]>0 for p in A)); e=dict(T[11][20],in72=30,out72=30,stranded=0,age_h=0,merges72=30);print(o.text(e))
print("floor 0.1 active",sum((p["main_ok"] or 0)<.1 for p in A if p["round"]<12))
print("## 5 r12 28-30 Dec"); 
for p in A:
    if p["round"]==12 and p["t"]>=1798416000: print(D(p["t"]),o.text(p))
