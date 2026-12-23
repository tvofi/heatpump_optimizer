#!/usr/bin/env python3
"""Verifier harness, D13-s3-02..06. Reads s3/window.json.xz itself; imports no production or finder code.
Population: PRs merged to main (merge_commit_sha == a first-parent commit) in the 28 days to the baseline.
Latest run per name = greatest started_at, ties to the higher id. Exclusion `record` matched both raw and bare.
Job seconds = completed - started for runs that ran (not skipped), negatives 0.  Usage: v_s3.py <xz> [workflow dir]"""
import json, lzma, sys, re, collections, statistics as st, math
from datetime import datetime
W = json.load(lzma.open(sys.argv[1])); K = lambda k: W.get(k+".json")
S = K("shas") or W["shas.json"]; shas = S["shas"]
T = lambda s: datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()
prs = []
for s in shas:
    for p in K("pl-"+s) or []:
        if p["merged_at"] and p["merge_commit_sha"]==s and p["base"]=="main": prs.append(p)
N=len(prs); print("commits", len(shas), "merges", N, "distinct", len({p["number"] for p in prs}))
def runs(s): return K("cr-"+s)
def latest(rs):
    d={}
    for r in rs or []:
        if r[1] not in d or (r[3],r[0])>(d[r[1]][3],d[r[1]][0]): d[r[1]]=r
    return d
M=[(p,latest(runs(p["merge_commit_sha"])),latest(runs(p["head"]))) for p in prs]
# s3-02
g=collections.Counter((m["gate"][2] if "gate" in m else "absent") for _,m,_ in M); print("gate@merge", g, "unconcluded", round(1-(g["success"]+g["failure"])/N,3))
g=collections.Counter((h["gate"][2] if "gate" in h else "absent") for _,_,h in M); print("gate@head", g)
anyrun=collections.Counter()
for p,_,_ in M:
    c={r[2] for r in runs(p["merge_commit_sha"]) or [] if r[1]=="gate"}; anyrun["ever concluded" if c&{"success","failure"} else "never"]+=1
print("gate any attempt", anyrun)
# next first-parent commit's concluded gate: is an unread merge covered by a later descendant?
idx={s:i for i,s in enumerate(shas)}; cov=[]
for p,m,_ in M:
    if "gate" in m and m["gate"][2] in("success","failure"): continue
    i=idx[p["merge_commit_sha"]]; j=i-1
    while j>=0:
        l=latest(runs(shas[j]))
        if "gate" in l and l["gate"][2] in("success","failure"): break
        j-=1
    cov.append(None if j<0 else (i-j,(T(l["gate"][4])-T(p["merged_at"]))/3600))
ok=[c for c in cov if c]; print("unconcluded",len(cov),"later descendant concluded",len(ok),"median commits",st.median(c[0] for c in ok),"median h",round(st.median(c[1] for c in ok),2))
# s3-03
FAIL={"failure"}
fail=lambda d,ex=():{n for n,r in d.items() if r[2] in FAIL and n not in ex}
bare=lambda n:n.split(" / ",1)[-1]
hf=[fail(h) for _,_,h in M]; mf=[fail(m) for _,m,_ in M]
print("record fails merge", sum(any(bare(n)=="record" for n in f) for f in mf),"names",collections.Counter(n for _,m,_ in M for n in m if bare(n)=="record"), collections.Counter(r[2] for _,m,_ in M for n,r in m.items() if bare(n)=="record"))
rec=[n for n in shas if any(bare(k)=="record" and r[2]=="failure" for k,r in latest(runs(n)).items())]; print("record latest failing on any main commit", len(rec), "any attempt", sum(any(bare(r[1])=="record" and r[2]=="failure" for r in runs(s) or []) for s in shas))
nn="tests / nightly-status"
print("head any", sum(map(bool,hf)), round(sum(map(bool,hf))/N,3),"w/o nightly",round(sum(bool(f-{nn}) for f in hf)/N,3),"only nightly",sum(f=={nn} for f in hf), "nightly red",sum(nn in f for f in hf), "nightly present", sum(nn in h for _,_,h in M))
print("merge any", sum(map(bool,mf)), round(sum(map(bool,mf))/N,3),"nightly@merge",sum(nn in f for f in mf), "names",collections.Counter(n for f in mf for n in f).most_common(14))
print("head names",collections.Counter(n for f in hf for n in f).most_common(10))
wk=collections.defaultdict(list)
for (p,_,_),f in zip(M,hf): wk[int((T(p["merged_at"])-S["since"])//(4*86400))].append(nn in f)
print("nightly-red by 4-day block",{k:round(sum(v)/len(v),2) for k,v in sorted(wk.items())})
# s3-04 : tip = name whose runs never appear at any PR head in the capture (derived from data, not from a list)
heads={p["head"] for p in prs}; allheadnames={r[1] for p in prs for r in runs(p["head"]) or []}
prcommits={x for k,v in W.items() if k.startswith("pc-") for x in v}
for s in prcommits:
    for r in (runs(s) or []): allheadnames.add(r[1])
tipnames=collections.Counter(n for f in mf for n in f if n not in allheadnames); print("fail names never seen at a PR commit",tipnames)
print("charged only by them",sum(bool(f) and all(n not in allheadnames for n in f) for f in mf))
SCHED=re.compile(r"^(sweep|selftest-absorb|record-autofix|slow|mutation-nightly|check|refresh|pages-build|pages-deploy|release|Dependabot|mutation-ledger.*|nightly-ha \(.*)$")
print("charged only by sched/tag/wfrun list",sum(bool(f) and all(SCHED.match(bare(n)) or SCHED.match(n) for n in f) for f in mf), "rate without",round(sum(bool({n for n in f if not(SCHED.match(bare(n)) or SCHED.match(n))}) for f in mf)/N,3))
only=collections.Counter(tuple(sorted(f)) for f in mf if f and all(SCHED.match(bare(n)) or SCHED.match(n) for n in f)); print(only)
# s3-05/06
GOV={"policy-docs","env-matrix","wave-script","pr-contract","record","briefs","instrument-self-tests","budget-raise-gate","sweep"}
job=lambda r:re.sub(r" \(.*$","",bare(r[1])); dur=lambda r:max(0,T(r[4])-T(r[3])) if r[3] and r[4] and r[2]!="skipped" else 0
def bill(rs,gov=GOV): return (sum(dur(r) for r in rs), sum(dur(r) for r in rs if job(r) in gov))
def listing(rs):
    d={}
    for r in rs: 
        k=(r[5],r[1]); 
        if k not in d or r[0]>d[k][0]: d[k]=r
    return list(d.values())
full=[]; miss=0
for p in prs:
    hs=set(K("pc-%d"%p["number"]) or [])|{p["head"]}
    if any(runs(h) is None for h in hs): miss+=1; continue
    full.append((p,hs))
mainsec=[bill(runs(s) or []) for s in shas]; mt=sum(a for a,_ in mainsec); mg=sum(b for _,b in mainsec)
print("full",len(full),"missing",miss,"main s/merge",round(mt/N),round(mg/N),"gov")
seen=set(); allh=govh=0
for p,hs in full:
    for h in hs-seen:
        a,b=bill(runs(h)); allh+=a; govh+=b
    seen|=hs
n=len(full); fin=[bill(listing(runs(p["head"]))) for p,_ in full]; fa=[bill(runs(p["head"])) for p,_ in full]
F=sum(a for a,_ in fin)/n; A=allh/n; Q=mt/N
print("per merge: instrument",round(F),"final all attempts",round(sum(a for a,_ in fa)/n),"all heads",round(A),"heads+main",round(A+Q),"share",round(F/(A+Q),3),"share vs heads only",round(F/A,3), "share vs final all attempts", round(F/(sum(a for a,_ in fa)/n),3))
print("gov instrument",round(sum(b for _,b in fin)/n),"all heads",round(govh/n),"main",round(mg/N))
print("commits/PR full",st.mean(len(h) for _,h in full),"all",st.mean(len(set(K("pc-%d"%p["number"]) or [])|{p["head"]}) for p in prs))
L=[listing(runs(p["head"]) or []) for p in prs]
tot=[bill(l) for l in L]; print("GOV share",round(sum(b for _,b in tot)/sum(a for a,_ in tot),3),"with arch-score",round(sum(bill(l,GOV|{"arch-score"})[1] for l in L)/sum(a for a,_ in tot),3),"arch-score s/merge",round(sum(dur(r) for l in L for r in l if job(r)=="arch-score")/N), "with nightly-status, ci-ratchet too",round(sum(bill(l,GOV|{"arch-score","nightly-status","ci-ratchet"})[1] for l in L)/sum(a for a,_ in tot),3))
print("all 497 final: listing",round(sum(a for a,_ in tot)/N),"all attempts",round(sum(bill(runs(p["head"]) or [])[0] for p in prs)/N))
print("sweep at heads",sum(job(r)=="sweep" for p in prs for r in runs(p["head"]) or []),"on main",sum(job(r)=="sweep" for s in shas for r in runs(s) or []))
c=sorted(collections.Counter(job(r) for l in L for r in l for _ in range(int(dur(r)))).items(),key=lambda x:-x[1])[:12]; print("top jobs s/merge",[(k,round(v/N)) for k,v in c])
