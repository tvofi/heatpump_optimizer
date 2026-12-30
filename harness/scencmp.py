import json,glob,os
P=os.path.expanduser('~/w/out/scen_')
rd=lambda t:{d['l']:d for f in glob.glob(P+t+'.[0-9]') for d in map(json.loads,(x for x in open(f) if x[:1]=='{'))}
c,b,m=rd('cum'),rd('b4'),rd('main'); K=('obj','cost','breach','p','d','tank')
print(len(c),len(b),len(m),'moved against 948da55b12:',[l for l in c if any(c[l][k]!=b[l][k] for k in K)])
E=lambda d:int(d['evals'])
print('evaluations: sum',sum(map(E,b.values())),'>',sum(map(E,c.values())),'main',sum(map(E,m.values())),'; differ',[(l,E(b[l]),E(c[l])) for l in c if E(b[l])!=E(c[l])])
r=sorted(((E(c[l])/max(E(m[l]),1),l,E(m[l]),E(c[l])) for l in c),reverse=True)[:10]; print('largest against main:',[(round(a,2),l,x,y) for a,l,x,y in r])
