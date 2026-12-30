import json,numpy as np
L=lambda f:{(x:=json.loads(l))['id']:x for l in open(f)}
a={k:L(k+'.jsonl') for k in('bb1','bb30','hb1','hb30','bh30','hh30')}
print('errors',{k:[(i,v['err']) for i,v in d.items() if 'err' in v][:2] for k,d in a.items()})
def d(x,y): return max((float(np.abs(np.array(x['tr'][k])-np.array(y['tr'][k])).max()) for k in x['tr'] if k not in('dhw','wood') and x['tr'][k] and y['tr'][k]),default=0)
def u(x): 
    t=x['tr']; z=[t['room']] ; r=np.array(t['room']); return float(np.clip(20-r,0,None).sum()/2),float(np.clip(r-23,0,None).sum()/2)
print('id  | same plan: base30 vs fine, head30 vs fine, fine base vs fine head (max K, any node) | head plan minus base plan in the fine plants (money + end heat at low price/COP3): in base plant %, in head plant %; K.h under 20 b/h, over 23')
rows=[]
for i in a['bb1']:
    if any('err' in v[i] for v in a.values()): continue
    net=lambda p,h,b:100*((a[h][i]['cost']-a[b][i]['cost'])-(a[h][i]['end']-a[b][i]['end'])*a[h][i]['low']/3)/a[b][i]['cost'] if a[b][i]['cost'] else 0
    rows.append((i,d(a['bb1'][i],a['bb30'][i]),d(a['hb1'][i],a['hb30'][i]),d(a['bb30'][i],a['hb30'][i]),net('b','bh30','bb30'),net('h','hh30','hb30'),u(a['bb30'][i]),u(a['bh30'][i])))
rows.sort(key=lambda r:-abs(r[4]))
for r in rows[:26]: print(f"{r[0]:22s} {r[1]:.3f} {r[2]:.3f} {r[3]:.3f} | {r[4]:+.2f} {r[5]:+.2f} | under {r[6][0]:.1f}/{r[7][0]:.1f} over {r[6][1]:.1f}/{r[7][1]:.1f}")
A=np.array([[*r[1:6]] for r in rows]); print(len(rows),'median',np.median(A,0).round(3),'mean',A.mean(0).round(3),'max',A.max(0).round(3),'min',A.min(0).round(3)); print('fine base vs fine head > .05 K:',[(r[0],round(r[3],3)) for r in rows if r[3]>.05])
