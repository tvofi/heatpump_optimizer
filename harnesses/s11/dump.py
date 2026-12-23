import sys, json
sys.path.insert(0, "tools/audit"); import text_ledger as T
D="dev/audit/rounds/round12/D6/s11/"
def walk(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+"."+k if p else k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,f"{p}.{i}")
    else: yield p,o
NB="custom_components/heatpump_optimizer/translations/nb.json"
strs=[(k,v) for k,v in walk(json.load(open(NB))) if isinstance(v,str)]
rows=[l.split("\t") for l in open(D+"LEDGER.tsv").read().splitlines()[1:]]
bad=[r for r in rows if r[5] in("false","stale")]
units={}
for f in sorted({r[0].split("#")[0] for r in bad}):
    for u in T.units_of(f, T.read(".",f), "D6"): units[u[0]]=u
out=[]
for r in bad:
    u=units.get(r[0]); t=u[3] if u else None
    f=r[0].split("#")[0]
    ks=[k for k,v in strs if t and " ".join(t.split()) in " ".join(v.split())] if f==NB else [str(u[1]) if u else "?"]
    out.append(dict(uid=r[0],file=f.split("heatpump_optimizer/",1)[1],probe=r[3].split()[-1],keys=ks,text=t))
NBPATH=NB
_occ={}
for k,v in strs:
    for t in T.sentences(v):
        _occ.setdefault(" ".join(t.split()),[]).append(k)
for o in out:
    if o["file"].endswith("nb.json"):
        u=o["uid"].split("#")[1]; idx=int(u.split(".")[1]) if "." in u else 0
        ks=_occ[" ".join(o["text"].split())]
        o["keys"]=[ks[idx]]; o["nocc"]=len(ks)
