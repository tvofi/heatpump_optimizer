import json,re,sys,collections
S=sys.argv[1]
P='custom_components/heatpump_optimizer/translations/'
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,str): yield path,v
da=dict(leaves(json.load(open(P+'da.json')))); en=dict(leaves(json.load(open(P+'en.json'))))
lab={}
for p,v in en.items():
    if p in da and (p[-1] in ('name','title') or (len(p)>=2 and p[-2] in ('data','state','options'))) and len(v)>=4 and len(v)<60 and not v.endswith('.'):
        lab.setdefault(v,set()).add(da[p])
m=json.load(open(S+'/tmp_c_da_01/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
res={}
for u in ids:
    p,i,n,ne,d,e=m[u]
    miss=[]
    for el,dls in lab.items():
        if len(el.split())<2 and not el[0].isupper(): continue
        if re.search(r'(?<!\w)'+re.escape(el)+r'(?!\w)',e) and el!=e:
            if not any(dl.lower() in d.lower() for dl in dls):
                miss.append((el,sorted(dls)))
    if miss: res[u]=miss
json.dump(res,open(S+'/tmp_c_da_01/labelmiss.json','w'),ensure_ascii=False)
for u,mm in res.items(): print(u.split('#')[1], m[u][0], mm, '|', m[u][4][:150])
print(len(res),file=sys.stderr)
