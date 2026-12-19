import json,re,sys
S=sys.argv[1]
P='custom_components/heatpump_optimizer/translations/'
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,str): yield path,v
da=dict(leaves(json.load(open(P+'da.json')))); en=dict(leaves(json.load(open(P+'en.json'))))
vals=set(v.strip() for v in da.values())
m=json.load(open(S+'/tmp_c_da_01/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
Q=re.compile(r'["“„»]([^"“”„«»]{3,80})["”“«]')
bad=0
for u in ids:
    p,i,n,ne,d,e=m[u]
    for q in Q.findall(d):
        ok = q.strip() in vals or q.strip() in e
        if not ok:
            bad+=1; print(u.split('#')[1], p, repr(q), '| EN:', Q.findall(e))
print('RESULT unmatched_quotes=%d'%bad)
