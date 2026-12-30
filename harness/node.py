import json,numpy as np
L=lambda f:{(x:=json.loads(l))['id']:x for l in open(f)}
b1,b,h1,h=map(L,('bb1.jsonl','bb30.jsonl','hb1.jsonl','hb30.jsonl')); cf={str(r['i']):r['cfg'] for r in json.load(open('cfg_base.json'))+json.load(open('hand.json'))}
for i in('h4_radiators_1zone','h2_no_dhw_no_tank','h3_floor_1zone','31','5','h9_warm_no_demand'):
    print(i,cf[i].get('mixing_valve_mode'),cf[i].get('buffer_tank_volume'),{k:round(float(np.abs(np.array(b[i]['tr'][k])-np.array(h[i]['tr'][k])).max()),4) for k in b[i]['tr'] if b[i]['tr'][k]})
i='h4_radiators_1zone'
for n,x in(('base 30min',b1),('base fine',b),('head 30min',h1),('head fine',h)): print(n,'slab',np.round(x[i]['tr']['slab'][:12],2),'room',np.round(x[i]['tr']['room'][:6],2),'buf',np.round(x[i]['tr']['buffer'][:6],2))
