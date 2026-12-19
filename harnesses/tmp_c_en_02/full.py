import json,sys,hashlib
sys.path.insert(0,'tools/audit')
from text_ledger import sentences
P='custom_components/heatpump_optimizer/translations/en.json'
d=json.load(open(P))
seen={};out={}
def walk(v,path):
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,path+[k])
    elif isinstance(v,str):
        for s in sentences(v):
            h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
            k=seen.get(h,0); seen[h]=k+1
            out[f"{P}#{h}"+(f".{k}" if k else "")]=(".".join(path)," ".join(s.split()))
walk(d,[])
import pickle
rows=[]
for i,l in enumerate(open(sys.argv[1])):
    u=l.split('\t')[0]; rows.append((i+1,u)+out[u])
pickle.dump(rows,open(sys.argv[2],'wb'))
for r in rows:
    if len(r[3])>=200: print(r[0], r[3])
