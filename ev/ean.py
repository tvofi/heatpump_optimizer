import json,sys,numpy as np,collections
C=collections.defaultdict(dict)
for f in sys.argv[1:]:
  for x in map(json.loads,open(f)): C[x['lay'],x['truth'],x['draw']][x['arm']]=x['score']
print('row | n | head-base mean (se) median better/worse>0.1 | null-base mean (se) sd | base score | bill, comfort, end, starts, steps under, over (head-base)')
A=collections.defaultdict(list); f=lambda v:f"{v.mean():+.3f} ({v.std(ddof=1)/len(v)**.5:.3f})" if len(v)>1 else str(v)
for l in('one','two','groups'):
  for t in dict.fromkeys(k[1] for k in C):
    a=[C[k] for k in C if k[:2]==(l,t) and len(C[k])==3]
    if len(a)<2: continue
    b,n,h=(np.array([x[k] for x in a]) for k in('base','null','head')); D,N=h-b,n-b; A[l].append((D[:,0],N[:,0]))
    print(f"{l:6} {t:12} | {len(a):2} | {f(D[:,0])} {np.median(D[:,0]):+.3f} {(D[:,0]<-.1).sum()}/{(D[:,0]>.1).sum()} | {f(N[:,0])} {N[:,0].std(ddof=1):.3f} | {b[:,0].mean():.2f} | "+' '.join(f'{x:+.3f}' for x in D[:,1:].mean(0)))
for l,v in A.items(): d,n=(np.concatenate([x[i] for x in v]) for i in(0,1)); print(l,'all | head-base',f(d),'| null-base',f(n))
