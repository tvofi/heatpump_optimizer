import json,re,sys
b,h=(json.load(open(p)) for p in sys.argv[1:3])
def leaves(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from leaves(v,p+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from leaves(v,p+f'/{i}')
    else: yield p,x
for n in sorted(set(b)|set(h)):
    lb,lh=dict(leaves(b.get(n))),dict(leaves(h.get(n)))
    mv=sorted(k for k in set(lb)|set(lh) if lb.get(k,'<none>')!=lh.get(k,'<none>'))
    if not mv: continue
    groups={}
    for k in mv: groups.setdefault(re.sub(r'/\d+(?=/|$)','/*',k),[]).append(k)
    print(f'### {n} ({len(mv)})')
    for g,ks in groups.items():
        num=[(lb[k],lh[k]) for k in ks if isinstance(lb.get(k),(int,float)) and isinstance(lh.get(k),(int,float))]
        if num:
            up=sum(y>x for x,y in num); dn=sum(y<x for x,y in num); mx=max(num,key=lambda t:abs(t[1]-t[0]))
            print(f'  {g} n={len(ks)} up={up} dn={dn} max {mx[0]}->{mx[1]}')
        else:
            print(f'  {g} n={len(ks)} e.g. {str(lb.get(ks[0],"<none>"))[:50]} -> {str(lh.get(ks[0],"<none>"))[:50]}')
