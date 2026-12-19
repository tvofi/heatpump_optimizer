import json,sys,hashlib
sys.path.insert(0,'tools/audit')
from text_ledger import sentences
P='custom_components/heatpump_optimizer/translations/en.json'
d=json.load(open(P))
seen={}
rows=[]
def walk(v,path):
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,path+[k])
    elif isinstance(v,str):
        for s in sentences(v):
            h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
            uid=P+'#'+h
            n=seen.get(uid,0); seen[uid]=n+1
            if n: uid+='.%d'%n
            rows.append((uid,'.'.join(path),s))
walk(d,[])
for r in rows: print('\t'.join(r))
