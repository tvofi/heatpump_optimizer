import json,re,sys
b,h=(json.load(open(p)) for p in sys.argv[1:3])
def leaves(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from leaves(v,p+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from leaves(v,p+f'/{i}')
    else: yield p,x
K=('baseline_cost','predicted_savings','savings_percentage','deferred_energy_cost','spread_c','dhw_floor_breach_c','expected_cost','total_cost','optimal_cost','predicted_cost','planned_cost')
for n in sorted(b):
    lb,lh=dict(leaves(b[n])),dict(leaves(h.get(n)))
    out=[]
    for k in lb:
        t=k.rsplit('/',1)[1]
        if t in K and lb[k]!=lh.get(k,None): out.append(f'{t} {round(lb[k],4) if isinstance(lb[k],float) else lb[k]}->{round(lh[k],4) if isinstance(lh.get(k),float) else lh.get(k)}')
    if lb!=lh: print(n, '; '.join(out[:12]))
