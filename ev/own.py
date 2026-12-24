import subprocess,collections,json
def sh(*a): return subprocess.run(["git",*a],capture_output=True,text=True,errors="replace").stdout
def lines(a,b):
    out=collections.defaultdict(collections.Counter); f=None
    for l in sh("diff","--no-renames","-U0",a,b).splitlines():
        if l.startswith("diff --git"): f=l.split(" b/")[-1]; hdr=True
        elif l.startswith("@@"): hdr=False
        elif not hdr and l[:1] in "+-": out[f][l]+=1
    return out
o=lines("49134d9ef6","bcd41aa8cd"); 
for nm,a,b in (("m1","114a0cb4cb","ffd2a7c306"),("m2","957fc661c1","5a7fd4e224")):
    n=lines(a,b); print("==",nm,"files old/new",len(o),len(n))
    for f in sorted(set(o)|set(n)):
        if o[f]!=n[f]:
            gone=o[f]-n[f]; new=n[f]-o[f]
            print(f,"gone",sum(gone.values()),"new",sum(new.values()))
            if "closures" not in f:
                for l in list(gone)[:12]: print("   G",l[:200])
                for l in list(new)[:25]: print("   N",l[:200])
def leaves(x,p=()):
    if isinstance(x,dict):
        for k,v in x.items(): yield from leaves(v,p+(k,))
    elif isinstance(x,list): yield p+("#len",),len(x)
    elif isinstance(x,(int,float)) and not isinstance(x,bool): yield p,x
print("== numeric values over both parents")
js=[f for f in sh("ls-tree","-r","--name-only","5a7fd4e224").splitlines() if f.endswith(".json") and ("budget" in f or "ratchet" in f or "calibration" in f or "scores" in f)]
print(js)
for m in ("ffd2a7c306","5a7fd4e224"):
    p1,p2=sh("log","-1","--format=%P",m).split()
    for f in js:
        try: h,a,b=[dict(leaves(json.loads(sh("show",f"{r}:{f}") or "{}"))) for r in (m,p1,p2)]
        except Exception as e: print("skip",f,e); continue
        for k,v in h.items():
            ps=[d[k] for d in (a,b) if k in d]
            if ps and v>max(ps) or not ps: print("OVER",m,f,k,v,a.get(k),b.get(k))
            elif a.get(k)!=b.get(k) : print("  moved",m[:6],f,"/".join(map(str,k)),"P",a.get(k),"M",b.get(k),"H",v)
