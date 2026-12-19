import json
b='custom_components/heatpump_optimizer/translations/'
en=json.load(open(b+'en.json')); sv=json.load(open(b+'sv.json'))
def names(d):
    out={}
    for plat,ents in d['entity'].items():
        for k,v in ents.items():
            if 'name' in v: out[(plat,k)]=v['name']
    return out
en_n,sv_n=names(en),names(sv)
sv_rev={v:k for k,v in sv_n.items()}
mm=[];ok=0
for f,v in sv['services']['simulate_plan']['fields'].items():
    s=v['name']; e=en['services']['simulate_plan']['fields'][f]['name']
    ent=sv_rev.get(s)
    if ent and en_n[ent]!=e: mm.append((f,s,ent,en_n[ent],e))
    else: ok+=1
print(f'MISMATCH={len(mm)} OK_FIELDS={ok}', mm)
