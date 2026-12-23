#!/usr/bin/env python3
"""Live sample against the finders' captures (gh REST). Usage: v_live.py <D13 dir> <inh.json> <out.json>"""
import json, lzma, subprocess, sys, re, random
from concurrent.futures import ThreadPoolExecutor
D, INH, OUT = sys.argv[1:4]; calls=[0]
def gh(p):
    calls[0]+=1; r=subprocess.run(["gh","api","repos/tvofi/heatpump_optimizer/"+p],capture_output=True,text=True)
    return json.loads(r.stdout) if r.returncode==0 else None
def pages(p,key=None):
    o,n=[],1
    while n<9:
        g=gh(f"{p}{'&' if '?' in p else '?'}per_page=100&page={n}")
        if g is None: return None
        r=g[key] if key else g; o+=r
        if len(r)<100: return o
        n+=1
    return o
random.seed(12)
W1=json.load(open(D+"/s1/window.json"))["prs"]; X=json.load(lzma.open(D+"/s3/window.json.xz"))
V=re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})")
out={}
# A: 20 random PRs: verdict lines live == capture
def A(n):
    c=pages(f"issues/{n}/comments"); r=pages(f"pulls/{n}/reviews")
    if c is None or r is None: return n,None
    live=sorted(m.groups() for b in c+r if (m:=V.match((b.get("body") or "").strip().split("\n")[0])))
    cap=sorted(m.groups() for l in W1[n]["lines"] if l["line"] and (m:=V.match(l["line"])))
    return n, live==cap, len(live)
# B: 20 random merges: latest gate run and total check runs live == capture
prs=[p for k,v in X.items() if k.startswith("pl-") for p in v if p["merged_at"] and p["base"]=="main" and p["merge_commit_sha"]==k[3:-5]]
def B(p):
    s=p["merge_commit_sha"]; r=pages(f"commits/{s}/check-runs?filter=all","check_runs")
    if r is None: return s,None
    cap=X["cr-"+s+".json"]; return p["number"], len(r)==len(cap), sorted((x["id"],x["conclusion"]) for x in r)==sorted((x[0],x[2]) for x in cap)
# C: each inherited block: verdict body, and whether the leaf had turned green at the head before the verdict
def Cc(x):
    n,t,h,leaves=x; c=pages(f"issues/{n}/comments"); r=pages(f"commits/{h}/check-runs?filter=all","check_runs")
    body=next((b["body"] for b in c or [] if b["created_at"]==t),None)
    st={}
    for l in leaves:
        q=sorted((a["completed_at"],a["conclusion"]) for a in r or [] if a["name"]==l and a["completed_at"] and a["completed_at"]<=t); st[l]=q[-3:]
    return dict(pr=n,at=t,head=h,leaves=st,body=body)
with ThreadPoolExecutor(6) as ex:
    out["A"]=list(ex.map(A,random.sample(sorted(W1),20))); out["B"]=list(ex.map(B,random.sample(prs,20))); out["C"]=list(ex.map(Cc,json.load(open(INH))))
out["calls"]=calls[0]; json.dump(out,open(OUT,"w"),indent=1)
print("calls",calls[0]); print("A match",sum(a[1] is True for a in out["A"]),"/20 verdicts",sum(a[2] for a in out["A"] if a[1] is not None)); print("B match",sum(b[1] is True and b[2] for b in out["B"]),"/20")
for c in out["C"]: print("##",c["pr"],c["at"],c["leaves"]); print("  ",(c["body"] or "NONE")[:650].replace("\n"," | "))
