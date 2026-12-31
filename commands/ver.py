import os,re,json,sys,random,collections,subprocess as sp
sys.path.insert(0,"tools/audit/seat"); import prune_refs as p, roster_lib
H=os.environ["HOME"];O=H+"/out"
def run(*a,inp=None): return sp.run(list(a),capture_output=True,text=True,input=inp,errors="replace")
def git(*a,inp=None): return run("git",*a,inp=inp).stdout
lines=open(H+"/heads.txt").read().split("\n")[:-1]
heads={l.split()[1][11:]:l.split()[0] for l in lines}; main=heads["main"]
inmain=set(git("rev-list",main).split())
tags={}
for l in open(H+"/tags.txt"):
    s,r=l.split()
    if r.startswith("refs/tags/archive/"):
        n=r[10:]
        if n.endswith("^{}"): tags[n[:-3]]=s
        else: tags.setdefault(n,s)
F={k:[l for l in open(f"{O}/{k}.txt").read().split("\n") if l] for k in("KEEP","TAG-THEN-DELETE","DELETE")}
# controls
got=sorted(" ".join(l.split()[:2]) for v in F.values() for l in v)
want=sorted(l.replace("\t"," ") for l in lines)
print("C1 counts",{k:len(v) for k,v in F.items()},"sum",len(got),"ls-remote",len(want),"missing",len(set(want)-set(got)),"extra",len(set(got)-set(want)))
ns=[l.split()[1] for v in F.values() for l in v]
print("C2 r13 outside KEEP",sum("r13" in l.split()[1].lower() for k in("TAG-THEN-DELETE","DELETE") for l in F[k]),"C3 duplicate names",len(ns)-len(set(ns)))
random.seed(12)
anc=lambda s: run("git","merge-base","--is-ancestor",s,main).returncode==0
t=random.sample(F["TAG-THEN-DELETE"],40); d=random.sample(F["DELETE"],40)
print("C4 TAG sample not ancestor of main",sum(not anc(l.split()[0]) for l in t),"/40")
dm=[l for l in d if l.split()[2]=="in-main"]; dt=[l for l in d if l not in dm]
print("C4 DELETE sample: in-main",len(dm),"ancestor",sum(anc(l.split()[0]) for l in dm),"; tag=",len(dt),"tag at same sha",sum(tags.get(l.split()[2][4:])==l.split()[0] for l in dt))
# cited tags
files=[f for f in git("ls-tree","-r","--name-only",main,"dev/audit","dev/programme/rosters/wave-r12-groups.json").split("\n") if f]
texts={f:git("show",f"{main}:{f}") for f in files}
texts["<r13-roster>"]=open(H+"/r13.json").read()
fams={t.split("/")[1] for t in tags if t.count("/")>1}|{n.split("/")[0] for n in heads if "/" in n}
rx=re.compile(r"(?:refs/tags/|(?<![\w/.\-]))(archive/[A-Za-z0-9_][\w./\-]*)(?![\w<{*$\[])")
out={}
for f,x in texts.items():
    for m in rx.finditer(x):
        t=m[1].rstrip("./-")
        rest=t[8:]
        if not rest or t in tags or t in out: continue
        if "/" in rest:
            if rest.split("/")[0] not in fams: continue
        elif not re.match(r"(audit|design|handoff|r\d)[\w.-]*-",rest) or re.search(r"\.(md|json|py|js|mjs|sh|txt)$",rest): continue
        if any(k.startswith(t+"/") for k in tags): continue
        sha,how=heads.get(rest),"branch tip on origin"
        if not sha:
            near=x[max(0,m.start()-200):m.end()+200]
            for h in re.findall(r"(?<![0-9a-zA-Z])[0-9a-f]{8,40}(?![0-9a-zA-Z])",near):
                r=run("git","rev-parse","--verify","-q",h+"^{commit}")
                if r.returncode==0: sha,how=r.stdout.strip(),f"near the citation in {f} (unconfirmed pairing)";break
        out[t]=f"{t} {sha} [{how}] cited in {f}" if sha else f"{t} not found, cited in {f}"
open(O+"/CITED-TAGS.txt","w").write("".join(out[k]+"\n" for k in sorted(out)))
print("cited tags missing",len(out),"with branch tip",sum("branch tip" in v for v in out.values()),"near",sum("unconfirmed" in v for v in out.values()),"notfound",sum("not found" in v for v in out.values()))
# unshipped product changes
def pids(log): return {c:i for i,c in (l.split() for l in git("patch-id","--stable",inp=log).split("\n") if l)}
mainp=set(pids(git("log","--no-merges","-p",main,"--","custom_components")).values())
ho={n:s for n,s in heads.items() if n.startswith("handoff/") and s not in inmain}
br=pids(git("log","--no-merges","-p","--stdin",inp="\n".join([*set(ho.values()),"^"+main])+"\n--\ncustom_components\n"))
par={l.split()[0]:l.split()[1:] for l in git("rev-list","--parents","--stdin",inp="\n".join([*set(ho.values()),"^"+main])+"\n").split("\n") if l}
mt=git("rev-parse",main+":custom_components").strip()
rost={}
for name,x in (("r12",git("show",main+":dev/programme/rosters/wave-r12-groups.json")),("r13",open(H+"/r13.json").read())):
    for g in json.loads(x)["groups"]:
        rost[g["group"]]=(name,(g.get("resume") or {}).get("stage"),roster_lib.branch_of(g))
def group(n):
    tail=n[8:]
    best=None
    for g,(r,st,b) in rost.items():
        slug=g.lower()
        keys=[slug,slug.split("-",1)[-1],(b or "").split("/",1)[-1].lower()]
        for k in keys:
            if k and len(k)>5 and k in tail.lower() and (not best or len(k)>best[0]): best=(len(k),g,r,st)
    return f"{best[1]} ({best[2]}: {best[3]})" if best else "no roster group matched"
res=[]
for n,s in sorted(ho.items()):
    q=[s];seen=set();un=[]
    while q:
        c=q.pop()
        if c in seen or c not in par: continue
        seen.add(c); q+=par[c]
        if c in br and br[c] not in mainp: un.append(c)
    if not un: continue
    r=run("git","merge-tree","--write-tree",main,s)
    if r.returncode==0 and git("rev-parse",r.stdout.split()[0]+":custom_components").strip()==mt: continue
    fl="KEEP" if any(l.split()[1]=="refs/heads/"+n for l in F["KEEP"]) else "listed"
    res.append((group(n),n,len(un),fl,r.returncode==0 and "merges cleanly, changes product" or "conflicts with main"))
open(O+"/UNSHIPPED.txt","w").write("".join(f"{g}\t{n}\t{c} commit(s)\t{k}\t{w}\n" for g,n,c,k,w in sorted(res)))
c=collections.Counter(g for g,*_ in res)
print("unshipped handoff refs",len(res),"groups",len(c))
for g,v in c.most_common(): print(" ",g,v)
# lossless dry run
r=run("python3","tools/audit/seat/prune_refs.py","--refs-file",H+"/heads.txt","--prs-file",H+"/prs.json","--roster-file",H+"/r13.json","--lossless","--dry-run","--main",main,"--json")
open(H+"/lossless.json","w").write(r.stdout); open(O+"/lossless.stderr","w").write(r.stderr)
print("lossless rc",r.returncode,r.stderr[:500],r.stdout[:600])
