"""Read rec_*.jsonl: sure answers that are off, at the limits shipped and at others, and candidate conditions."""
import json,glob,os,sys
R=[]; own=set()
for f in glob.glob(os.path.expanduser("~/out/rec_*.jsonl")):
    L=[json.loads(l) for l in open(f) if l.startswith("{")]; by={(r["ask"],r["how"]):r for r in L}
    for (a,h),q in by.items():
        if h=="quick" and (a,"whole") in by: R.append((q["kind"],a,q,by[a,"whole"]))
off=lambda q,w: abs(q["settled"]-w["settled"])>max(.05*abs(w["cost"]),.1) or abs(q["coldest"]-w["coldest"])>.3
def sig(q,near=.03,ap=.025,ss=.02,sk=.1):
    if q["sure"] is None or "was" not in q: return None
    still=abs(q["now"]-q["was"])<=ss*q["was"] and abs(q["droom"])<=sk
    def apart(e):
        lo=min(s for s,_ in e); n=[b for s,b in e if s<=lo+near*abs(lo)]; return max(n)-min(n)>ap*max(n)
    return not still and q["short"]<=.1 and not any(apart(e) for e in q["searches"])
def gap(q): # what rounding to whole levels costs: the shipped score over the lowest search end
    lo=min(min(s for s,_ in e) for e in q["searches"]); return (q["score"]-lo)/abs(lo)
def report(tag,rows,f):
    s=[x for x in rows if f(x[2])]; bad=[x for x in s if off(x[2],x[3])]
    print(f"{tag:46s} asks {len(rows)} sure {len(s)} off {len(bad)} wait {len(rows)-len(s)} of them right {sum(not off(x[2],x[3]) for x in rows if not f(x[2]))}", [f"{x[0][:22]}/{x[1]}" for x in bad][:6])
O=[x for x in R if x[0][:1]=="o" and x[0][1:2].isdigit()]; R=[x for x in R if x[0]!="rad200"]; B=[x for x in R if x not in O]
for name,rows in (("own",O),("builder's kinds",B),("all",R)):
    print("##",name,len({x[0] for x in rows}),"kinds")
    report("as shipped",rows,lambda q:q["sure"]); report("2.5 % by my reading",rows,sig); report("5 %",rows,lambda q:sig(q,ap=.05)); report("10 %",rows,lambda q:sig(q,ap=.10)); report("no apart sign",rows,lambda q:sig(q,ap=9)); report("no still sign",rows,lambda q:sig(q,ss=-1,sk=-1))
    for g in (.005,.01,.015,.02): report(f"2.5 % and rounding under {g:.1%}",rows,lambda q:sig(q) and gap(q)<=g)
print("## each sure and off"); 
for k,a,q,w in R:
    if q["sure"] and off(q,w): print(k,"|",a,"| settled",round(q["settled"]-w["settled"],2),"of",round(w["cost"],1),"| coldest q",round(q["coldest"],2),"w",round(w["coldest"],2),"floor",q["pmin"],"| score",round(q["score"]-w["score"],2),"| gap",round(gap(q),4),"| probe",q.get("probe",[[0,0]])[-1][:2],"| ends",[[(round(s,1),round(b,1)) for s,b in e] for e in q["searches"]][:3])
print("## trades")
for ap in (.025,.05,.1):
    for g in (.005,.0075,9): report(f"apart {ap:.1%} rounding {g:.2%}",R,lambda q:sig(q,ap=ap) and gap(q)<=g)
print("own kinds at 5 % newly sure:",[(x[0][:12],x[1],round(x[2]["settled"]-x[3]["settled"],2),round(x[2]["coldest"]-x[3]["coldest"],2)) for x in O if sig(x[2],ap=.05) and not sig(x[2])])
import collections
print("signed: quick less whole, sure answers: settled mean",round(sum(x[2]["settled"]-x[3]["settled"] for x in R if x[2]["sure"])/sum(bool(x[2]["sure"]) for x in R),3))
