import re,sys,json,urllib.request,glob,os
d=sys.argv[1]
def parse(p):
    out={};cur=None
    for line in open(p):
        m=re.match(r'^([A-Za-z0-9_.\-]+)==([^\s;\\]+)',line)
        if m: cur=(m.group(1).lower(),m.group(2)); out[cur]=set(); 
        for h in re.findall(r'sha256:([0-9a-f]{64})',line):
            if cur: out[cur].add(h)
    return out
cache={}
def pypi(n,v):
    if (n,v) not in cache:
        u=f"https://pypi.org/pypi/{n}/{v}/json"
        j=json.load(urllib.request.urlopen(u,timeout=60))
        cache[(n,v)]={x['digests']['sha256'] for x in j['urls']}
    return cache[(n,v)]
bad=0;checked=0
for f in ["build","ci","coverage","nightly-ha","typing"]:
    hb=parse(f"{d}/base-{f}.txt"); hh=parse(f"{d}/head-{f}.txt")
    bn={k[0]:k for k in hb}; 
    for k,hs in hh.items():
        if k in hb and hb[k]==hs: continue
        checked+=1
        real=pypi(*k)
        extra=hs-real
        old=hb.get(bn.get(k[0]),set())&hs if bn.get(k[0])!=k else set()
        print(f"{f}: {k[0]}=={k[1]} hashes={len(hs)} pypi_files={len(real)} not_on_pypi={len(extra)} kept_old={len(old)} missing_vs_pypi={len(real-hs)}")
        if extra or old: bad+=1
    removed=[k for k in hb if k[0] not in {x[0] for x in hh}]
    if removed: print(f"{f}: removed {removed}")
print(f"RESULT changed-pins={checked} bad={bad}")
