"""claimed figures against two captures (main, head): name, moved or not, and each stated 'KEY up|down (a -> b)' against the capture"""
import json,re,sys
P,T=sys.argv[1:3];b,h=(json.load(open(f'{P}/{t}.json')) for t in('main','w'))
def lv(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items():yield from lv(v,p+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from lv(v,f'{p}/{i}')
    else:yield p[1:],x
c={}
for l in open(T+'/tests/golden/claimed_drift.txt'):
    m=re.match(r'^([a-z0-9_]+)  # (.*)',l)
    if m:c[m[1]]=m[2]
mv={k for k in set(b)|set(h) if b.get(k)!=h.get(k)}
print(f'captured {len(b)}/{len(h)} claimed {len(c)} moved {len(mv)} | moved unclaimed {sorted(mv-set(c))} | claimed unmoved {sorted(set(c)-mv)}')
n=bad=0
for k,r in c.items():
    x,y=dict(lv(b[k])),dict(lv(h[k]))
    for key,w,a,z in re.findall(r'(baseline_cost|predicted_savings|deferred_energy_cost) (up|down) \(([-\d.]+) -> ([-\d.]+)\)',r):
        n+=1;d=len(a.split('.')[1])
        if abs(x[key]-float(a))>.6*10**-d or abs(y[key]-float(z))>.6*10**-d:bad+=1;print(k,key,'stated',a,z,'here',round(x[key],d),round(y[key],d),'' if (y[key]>x[key])==(w=='up') else 'DIRECTION')
    for key in('baseline_cost','predicted_savings','deferred_energy_cost'):
        if key in x and round(x[key],3)!=round(y[key],3) and key not in r:print(k,key,'moves, not stated',round(x[key],3),round(y[key],3))
print(f'{n} stated figures, {bad} differ')
