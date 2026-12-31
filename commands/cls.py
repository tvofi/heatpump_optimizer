import os,re,json,sys,time,collections,subprocess as sp
sys.path.insert(0,"tools/audit/seat"); import prune_refs as p, ref_privacy, roster_lib
H=os.environ["HOME"];O=H+"/out"
def git(*a,inp=None): return sp.run(["git",*a],capture_output=True,text=True,check=True,input=inp,errors="replace").stdout
lines=open(H+"/heads.txt").read().split("\n")[:-1]
heads={l.split()[1][11:]:l.split()[0] for l in lines}
missing=[s for s in set(heads.values()) if sp.run(["git","cat-file","-e",s+"^{commit}"],capture_output=True).returncode]
for i in range(0,len(missing),200): git("fetch","-q","origin",*missing[i:i+200])
main=heads["main"]; inmain=set(git("rev-list",main).split())
tags={}
for l in open(H+"/tags.txt"):
    s,r=l.split()
    if r.startswith("refs/tags/archive/"):
        n=r[10:]
        if n.endswith("^{}"): tags[n[:-3]]=s
        else: tags.setdefault(n,s)
held=set(git("rev-list","--stdin",inp="\n".join(tags.values())).split())
now=time.time()
ages=p.tip_ages(heads.values(),now)
prs=json.load(open(H+"/prs.json")); pidx=p.index_prs(prs)
r13=json.load(open(H+"/r13.json")); r13p=H+"/r13.json"
open13=frozenset(roster_lib.open_groups(r13))
named=p.named_refs(heads,prs,r13)
why={}
def keep(n,w):
    why.setdefault(n,w)
names=set(heads)
for n,s in heads.items():
    if n=="main": keep(n,"main")
    if "r13" in n.lower(): keep(n,"r13-name")
    if (pidx.get(n) or {}).get("open"): keep(n,"prune:open-pr-head")
    if n.startswith("claude/"): keep(n,"prune:claude-session")
    for pre in p.DESIGN_PREFIXES:
        if n.startswith(pre) and n[len(pre):] in open13: keep(n,"prune:design-of-open-group")
    a=ages.get(s)
    if a is None or a<(p.YOUNG_DISPATCH_S if n.startswith("dispatch/") else p.YOUNG_TIP_S): keep(n,"prune:young-tip")
    if n=="handoff/audit-r12-plan": keep(n,"brief:audit-r12-plan")
    if n.startswith("toolchain/"): keep(n,"tool-ref:tools/audit/seat/toolchain.py(REF_PREFIX);beatd.py:68")
    if n=="cloud-telemetry": keep(n,"tool-ref:tools/audit/seat/cloud_dispatch.py:2292")
    if n.startswith("heartbeat/"): keep(n,"tool-ref:tools/audit/seat/heartbeat.sh:10")
    if n.startswith("inbox/"): keep(n,"brief:inbox(seat_comms)")
    if n=="dispatch/agy-cloud-queue": keep(n,"tool-ref:tools/audit/seat/agy_cloud_dispatch.py:41")
    if n in("dispatch/q12-claim","dispatch/q12-haiku","dispatch/q12-opus","dispatch/q12-sonnet","dispatch/comms-r12"): keep(n,"open-job-queue:claim.sh reads it")
# jobs claimed today or still unclaimed
exec(open(H+"/probe.py").read().split("pats=")[0].split("g=d[")[0].replace("print","(lambda *a:None)") if False else "")
claims=[l.split() for l in git("for-each-ref","refs/remotes/origin/claim/q12","--format=%(committerdate:iso-strict) %(refname:lstrip=5)").split("\n") if l]
today={n for d,n in claims if d>="2026-12-31"}
heldj={n for d,n in claims}
jobs=set(today)
for q in("haiku","opus","sonnet"):
    for f in git("ls-tree","--name-only",f"origin/dispatch/q12-{q}").split():
        if re.match(r"\d{3}-.*\.md$",f) and f[4:-3] not in heldj: jobs.add(f[4:-3])
rx=re.compile(r"(?:^|[/-])(?:\d{3}-)?(?:"+"|".join(map(re.escape,sorted(jobs,key=len,reverse=True)))+r")(?:-comms)?$")
for n in heads:
    if n.split("/")[0] in("dispatch","claim","handoff-wip","probe") and rx.search(n): keep(n,"job-claimed-since-12-31-or-open")
for n in named: keep(n,"cited:r13-roster-or-open-pr")
# citations on main and in the r13 roster
files=git("ls-tree","-r",main).split("\n")
blobs=[(l.split()[2],l.split("\t")[1]) for l in files if l and l.split()[1]=="blob"]
pr=sp.run(["git","cat-file","--batch"],input="\n".join(b for b,_ in blobs).encode()+b"\n",capture_output=True).stdout
texts={}; pos=0
for b,f in blobs:
    nl=pr.index(b"\n",pos); size=int(pr[pos:nl].split()[2]); texts[f]=pr[nl+1:nl+1+size].decode("utf8","replace"); pos=nl+2+size
texts["<r13-roster>"]=open(r13p).read()
namecite={}; shacite={}
HEX=re.compile(r"(?<![0-9a-zA-Z_])[0-9a-f]{8,40}(?![0-9a-zA-Z_])")
for f,t in texts.items():
    for n in p.names_in(t,names):
        if n!="main": namecite.setdefault(n,f)
    for h in HEX.findall(t):
        if re.search("[a-f]",h) and re.search("[0-9]",h): shacite.setdefault(h,f)
tokens=list(shacite)
chk=git("cat-file","--batch-check",inp="\n".join(t+"^{commit}" for t in tokens)+"\n").split("\n")
cited={}
for t,o in zip(tokens,chk):
    q=o.split()
    if len(q)==3 and q[1]=="commit" and q[0] not in inmain and q[0] not in held: cited.setdefault(q[0],shacite[t])
for n,f in namecite.items():
    if heads[n] not in inmain and heads[n] not in held: keep(n,"cited-by-name:"+f)
tips=collections.defaultdict(list)
for n,s in heads.items(): tips[s].append(n)
print("cited unheld",len(cited),flush=True)
kids=collections.defaultdict(list)
for l in git("rev-list","--parents","--stdin",inp="\n".join([*set(heads.values()),"^"+main])+"\n").split("\n"):
    q=l.split()
    for par in q[1:]: kids[par].append(q[0])
unheld_nobranch=[]
for c,f in cited.items():
    seen={c}; q=collections.deque([c]); found=[]; ok=False
    while q:
        x=q.popleft()
        if x in tips:
            if any(n in why for n in tips[x]): ok=True; break
            found=found or tips[x]
        for k in kids.get(x,()):
            if k not in seen: seen.add(k); q.append(k)
    if ok: continue
    if found: keep(sorted(found)[0],f"cited-sha:{c[:12]}:{f}")
    else: unheld_nobranch.append((c,f))
for n,s in heads.items():
    if ages.get(s,0)<86400: keep(n,"moved-24h")
# archive tag naming
def tagname(n,s):
    t=p.archive_tag(n)
    if tags.get(t,s)!=s: t=p.sha_tag(t,s)
    return t
K=[];T=[];D=[];priv=[]
for l in lines:
    s,r=l.split(); n=r[11:]
    if n in why: K.append(f"{s} {r} {why[n]}"); continue
    if s in inmain: D.append(f"{s} {r} in-main"); continue
    ex=[t for t in (p.archive_tag(n),p.sha_tag(p.archive_tag(n),s)) if tags.get(t)==s]
    if ex: D.append(f"{s} {r} tag={ex[0]}"); continue
    t=tagname(n,s)
    if ref_privacy.refusal(t): priv.append(n)
    first=re.match(r"(probe/ci-|ciproxy/|verdict/)(\d+)",n)
    T.append((0 if first and 4975<=int(first[2])<=5035 else 1,n,f"{s} {r} {t}"))
T.sort(key=lambda x:(x[0],x[1]))
# tag dir/file conflicts
allt=set(tags)|{x[2].split()[2] for x in T}
conf=[t for t in allt for i in range(len(t)) if t[i]=="/" and t[:i] in allt]
open(O+"/KEEP.txt","w").write("".join(x+"\n" for x in K))
open(O+"/TAG-THEN-DELETE.txt","w").write("".join(x[2]+"\n" for x in T))
open(O+"/DELETE.txt","w").write("".join(x+"\n" for x in D))
json.dump({"priv":len(priv),"conf":conf,"first":sum(x[0]==0 for x in T),"unheld":unheld_nobranch},open(H+"/meta.json","w"))
print("keep",len(K),"tag",len(T),"delete",len(D),"priv",len(priv),"conf",len(conf),conf[:4],"first",sum(x[0]==0 for x in T),"unheld",len(unheld_nobranch))
c=collections.Counter(w.split(":")[0]+(":"+w.split(":")[1] if w.startswith(("prune","brief")) else "") for w in why.values()); print(c)
c2=collections.Counter((n.split("/")[0],w.split(":")[0]) for n,w in why.items()); print(sorted(c2.items(),key=lambda x:-x[1])[:30])
