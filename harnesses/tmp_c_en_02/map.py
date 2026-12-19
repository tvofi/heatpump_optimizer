import json,sys,hashlib
sys.path.insert(0,'tools/audit')
from text_ledger import sentences
P='custom_components/heatpump_optimizer/translations/en.json'
d=json.load(open(P))
seen={};out={}
def walk(v,path):
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,path+[k])
    elif isinstance(v,list):
        for i,x in enumerate(v): walk(x,path+[str(i)])
    elif isinstance(v,str):
        for s in sentences(v):
            h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
            k=seen.get(h,0); seen[h]=k+1
            out[f"{P}#{h}"+(f".{k}" if k else "")]=".".join(path)
walk(d,[])
chunk=sys.argv[1]
for i,l in enumerate(open(chunk)):
    u,_,_,t=l.rstrip('\n').split('\t',3)
    print(f"{i+1}\t{out.get(u,'??')}\t{t}")
