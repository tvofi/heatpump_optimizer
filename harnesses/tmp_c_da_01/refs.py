import json,re,sys
S=sys.argv[1]; P='custom_components/heatpump_optimizer/'
def leaves(v,path=()):
    if isinstance(v,dict):
        for k,x in v.items(): yield from leaves(x,path+(k,))
    elif isinstance(v,str): yield path,v
da=dict(leaves(json.load(open(P+'translations/da.json')))); en=dict(leaves(json.load(open(P+'translations/en.json'))))
lab={}
for p,v in en.items():
    if p not in da: continue
    if (p[0]=='entity' and p[-1]=='name') or (p[0] in('options','config') and len(p)>=2 and p[-2]=='data') or (p[0]=='services' and p[-1]=='name' and len(p)==3) or (p[0]=='options' and p[-1]=='title') or (p[-2:-1]==('menu_options',)):
        if len(v.split())>=2: lab.setdefault(v,set()).add(da[p])
m=json.load(open(S+'/tmp_c_da_01/map.json')); ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
n=0
for u in ids:
    pth,i,k,ke,d,e=m[u]
    if pth.split('/')[-1]=='name' or '/data/' in pth or pth.endswith('/title'): continue
    for el,dls in lab.items():
        if el in e and el!=e and not any(dl.lower() in d.lower() for dl in dls):
            # allow removal of trailing (optional) parenthetical
            core=[re.sub(r'\s*\((valgfri|valgfrit|anbefalet[^)]*)\)$','',dl) for dl in dls]
            if any(cx.lower() in d.lower() for cx in core): continue
            n+=1; print(u.split('#')[1],pth[-45:],'| EN ref:',el,'| da label:',sorted(dls),'| DA:',d[:200])
print('refs flagged',n)
