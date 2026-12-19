import json,re,sys,subprocess,os
WT=sys.argv[1]; U=json.load(open(sys.argv[2]))
files=[l.strip() for l in open(sys.argv[3])]
fset=set(files)
base=set(os.path.basename(f) for f in files)
dirs=set()
for f in files:
    p=f
    while "/" in p:
        p=p.rsplit("/",1)[0]; dirs.add(p)
pathre=re.compile(r'(?<![\w/.$-])((?:[\w.-]+/)+[\w.-]+\.(?:py|mjs|js|json|md|sh|yaml|yml|txt|ts|tsv|html|css|toml|cfg|ini|mdc)|[\w-]+\.(?:py|mjs|js|json|md|sh|yaml|yml|toml))(?![\w])')
tick=re.compile(r'``?([^`\n]{2,80}?)``?')
cands={}
for u in U:
    t=u["text"]
    ps=set(m.group(1) for m in pathre.finditer(t))
    ids=set()
    for m in tick.finditer(t):
        s=m.group(1).strip().rstrip("()").strip()
        if re.fullmatch(r'[A-Za-z_][\w.]*',s) and len(s)>3: ids.add(s)
    # also bare snake identifiers with () call
    for m in re.finditer(r'\b([A-Za-z_]\w{3,})\(\)',t): ids.add(m.group(1))
    cands[u["id"]]=(sorted(ps),sorted(ids))
badp={}
for uid,(ps,ids) in cands.items():
    for p in ps:
        p2=p.lstrip("./")
        if p2 in fset or p2 in dirs: continue
        if "/" not in p2 and p2 in base: continue
        if any(f.endswith("/"+p2) for f in files): continue
        badp.setdefault(uid,[]).append(p)
allids=sorted({i for _,ids in cands.values() for i in ids})
# grep each id: count non-comment lines
missing={}
for i in allids:
    last=i.split(".")[-1]
    r=subprocess.run(["git","-C",WT,"grep","-h","-F","-w","--",last],capture_output=True,text=True)
    n=sum(1 for l in r.stdout.splitlines() if not l.strip().startswith(("#","//","*")))
    if n==0: missing[i]=0
badi={}
for uid,(ps,ids) in cands.items():
    for i in ids:
        if i in missing: badi.setdefault(uid,[]).append(i)
json.dump({"paths":badp,"ids":badi},open(sys.argv[4],"w"),indent=1)
print(len(allids),len(missing),len(badp),len(badi))
