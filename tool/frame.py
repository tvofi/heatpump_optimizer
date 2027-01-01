"""the sampling frame: every unit a round-13 D5/D6 ledger row calls false or stale, in README, docs, dev, strings, services, blueprints"""
import subprocess, collections, json, hashlib, re, sys
def g(*a): return subprocess.run(["git","-C",sys.argv[1],*a],capture_output=True,text=True).stdout
U={}; tot=collections.Counter(); rows=collections.Counter()
for d in("D5","D6"):
  for n in range(1,11):
    r=f"origin/handoff-wip/finder-r13-{d}-s{n}"
    rep=g("show",f"{r}:status/{d}-s{n}").strip()[:20]
    for f in g("ls-tree","-r","--name-only",r).split("\n"):
      if not("ledger" in f.lower() and f.endswith(".tsv")): continue
      for l in g("show",f"{r}:{f}").splitlines()[1:]:
        c=l.split("\t")
        if len(c)<7: continue
        p=c[0].split("#")[0]; p=re.sub(r":\d+.*","",p)
        k=("user-doc" if p=="README.md" or re.match(r"docs/(?!CONTRIB|archit|design)",p) and not p.startswith("docs/img") else "image" if p.startswith("docs/img") else
           "string" if p.endswith(("strings.json","services.yaml")) or p.startswith("blueprints/") else "translation" if "/translations/" in p else
           "dev-doc" if re.match(r"(dev/|CLAUDE|AGENTS|docs/|tools/.*\.md|tests/.*\.md|\.claude/)",p) and p.endswith((".md",".mdc")) else "comment/other")
        rows[k]+=1
        if c[5] in("false","stale"):
          tot[k,d,c[5]]+=1
          U.setdefault((k,c[6].strip()),dict(stratum=k,unit=c[0],seat=f"{d}-s{n}",status=rep,evidence=c[4][:600],command=c[3][:200],verdict=c[5],text=c[6]))
print("rows read",dict(rows)); 
for k in sorted(tot): print(k,tot[k])
fr=collections.defaultdict(list)
for (k,t),v in U.items(): v["key"]=hashlib.sha256(("r13-doc-map|"+t).encode()).hexdigest(); fr[k].append(v)
S=[]
for k,n in(("user-doc",26),("string",20),("dev-doc",20)):
  L=sorted(fr[k],key=lambda v:v["key"]); print(k,"distinct",len(L),collections.Counter(v["unit"].split("#")[0] for v in L).most_common(12)); S+=L[:n]
for i,s in enumerate(S,1): s["n"]=i
json.dump(S,open(sys.argv[2],"w"),indent=1)
json.dump({k:v for k,v in fr.items() if k in("user-doc","string","dev-doc")},open(sys.argv[2]+".frame","w"))
