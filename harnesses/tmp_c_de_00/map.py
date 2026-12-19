import json,sys,hashlib
sys.path.insert(0,'tools/audit')
import text_ledger as tl
P='custom_components/heatpump_optimizer/translations/'
def leaves(fn):
    d=json.load(open(P+fn)); out=[]
    def walk(v,p):
        if isinstance(v,dict):
            for k,x in v.items(): walk(x,p+(k,))
        elif isinstance(v,list):
            for i,x in enumerate(v): walk(x,p+(str(i),))
        elif isinstance(v,str): out.append(('/'.join(p),v))
    walk(d,()); return out
de=leaves('de.json'); en=dict(leaves('en.json'))
seen={}; rows=[]
for kp,v in de:
    ss=tl.sentences(v)
    for i,s in enumerate(ss):
        h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
        k=seen.get(h,0); seen[h]=k+1
        uid=P+'de.json#'+h+(f'.{k}' if k else '')
        rows.append(dict(uid=uid,kp=kp,idx=i,n=len(ss),de=s,deleaf=v,en=en.get(kp)))
json.dump(rows,open(sys.argv[1],'w'),ensure_ascii=False)
print(len(rows))
