import json,re,sys,pathlib
P=pathlib.Path(sys.argv[1])/"custom_components/heatpump_optimizer"
def flat(d,p=""):
    out={}
    for k,v in d.items():
        if isinstance(v,dict): out.update(flat(v,p+k+"."))
        else: out[p+k]=v
    return out
base=flat(json.load(open(P/"strings.json")))
ph=lambda s: sorted(set(re.findall(r"\{(\w+)\}",str(s))))
for f in sorted((P/"translations").glob("*.json")):
    t=flat(json.load(open(f)))
    miss=[k for k in base if k not in t]; extra=[k for k in t if k not in base]
    bad=[k for k in base if k in t and ph(base[k])!=ph(t[k])]
    print(f.name,"missing",len(miss),"extra",len(extra),"placeholder-mismatch",len(bad), miss[:3],extra[:3],bad[:3])
