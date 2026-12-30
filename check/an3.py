exec(open(__import__("os").environ["HOME"]+"/an2.py").read().split('print("net = fall')[0])
exec("def core"+open(H+"/an2.py").read().split("def core")[1].split("allr=")[0])
def newstrand(p,h):
    s=flow(p["round"],p["t"])[0]; S=F[p["round"]];j=bisect_right([x["t"] for x in S],p["t"]-h*3600)-1
    return bool(set(s["strand"])-set(S[max(j,0)]["strand"]))
NS={(id(p),h):newstrand(p,h) for p in A for h in(24,72)}
line("designed refusals, part 2",core,lambda p:bool(o.reasons(p)))
for h in(24,72): line(f"carry only if group new in {h} h",core,lambda p,h=h:NS[id(p),h] or p["age_h"]>6)
def nomove(p):
    q=F[p["round"]];T_=[s["t"] for s in q];i=bisect_right(T_,p["t"])-1;j=max(0,bisect_right(T_,p["t"]-259200)-1)
    mv=0
    for a,b in zip(q[j:i+1],q[j+1:i+1]): mv+=sum(b["st"].get(k) not in(None,"done","rca-done","absorbed","refused","deferred","carries-open") or (b["st"].get(k)=="carries-open" and b["c"].startswith("5d6f3f166d")) for k in a["todo"]-b["todo"])
    return mv,dict(p,out72=p["out72"]-mv)
print("exits that are moves, points touched:",{n:sum(nomove(p)[0]>0 for p in A if p["round"]==n and p["full_window"]) for n in F})
for p in A[-8:]:
    mv,q=nomove(p);x=core(q);w=core(p);g=lambda v:D(p["t"]+v*3600) if v else None
    print(D(p["t"]),"moves",mv,"of",p["out72"],"base",g(o.base(p)),"->",g(o.base(q)),"part2",g(w),"->",g(x),"queue h",f1(p["open"]/((p["out72"]-p["in72"])/72)),"->",f1(q["open"]/((q["out72"]-q["in72"])/72)) if q["out72"]>q["in72"] else None,"new carry 24h",NS[id(p),24])
print("sole-reason counts:",{n:Counter(tuple(o.reasons(p)) for p in T[n]) for n in T})
print("sole reason AND part 2 answers:",{n:Counter(tuple(o.reasons(p)) for p in T[n] if o.later(p)) for n in T})
print("dates suppressed by carry alone, miss of first date >120 h:",{n:[sum(abs(o.later(p)-o.left(p))>120 for p in T[n] if o.later(p) and o.reasons(p)==["carry"]),sum(1 for p in T[n] if o.later(p) and o.reasons(p)==["carry"])] for n in T},"kept >120:",{n:[sum(abs(o.later(p)-o.left(p))>120 for p in T[n] if o.later(p) and not o.reasons(p)),sum(1 for p in T[n] if o.later(p) and not o.reasons(p))] for n in T})
