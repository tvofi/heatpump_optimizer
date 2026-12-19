import json,sys,hashlib,re
sys.path.insert(0,'tools/audit')
from text_ledger import sentences
P='custom_components/heatpump_optimizer/translations/'
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,list):
        for i,x in enumerate(v): yield from leaves(x,path+(str(i),))
    elif isinstance(v,str): yield path,v
da=json.load(open(P+'da.json')); en=json.load(open(P+'en.json'))
enl=dict(leaves(en))
seen={}; out={}
for path,v in leaves(da):
    ss=sentences(v); es=sentences(enl.get(path,''))
    for i,s in enumerate(ss):
        h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
        k=seen.get(h,0); seen[h]=k+1
        uid=P+'da.json#'+h+('' if k==0 else f'.{k}')
        e = es[i] if len(es)==len(ss) else ' || '.join(es)
        out[uid]=('/'.join(path),i,len(ss),len(es),s,e)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
