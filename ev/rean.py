import json,sys,numpy as np,collections
C=collections.defaultdict(dict)
for x in map(json.loads,open(sys.argv[1])): C[x['truth'],x['draw']][x['arm']]=x['score']
f=lambda v:f"{v.mean():+.3f} (se {v.std(ddof=1)/len(v)**.5:.3f}, median {np.median(v):+.3f}, better/worse>0.1 {(v<-.1).sum()}/{(v>.1).sum()})"
for t in dict.fromkeys(k[0] for k in C):
    a=[v for k,v in C.items() if k[0]==t and len(v)==4]; b,n,h,u=(np.array([x[k] for x in a]) for k in('base','null','head','true'))
    print(t,'draws',len(a),'base',b[:,0].mean().round(2)); [print('   ',nm,f(x[:,0]-b[:,0])) for nm,x in (('head-base',h),('null-base',n),('exact-truth-base',u))]
    z=(b[:,5]+n[:,5]+h[:,5])==0; print('    draws with no step under the floor',z.sum(),'head-base',f((h-b)[z,0]),'null',f((n-b)[z,0])); print('    steps under, mean base/null/head/truth',*(x[:,5].mean().round(2) for x in(b,n,h,u)),'| kWh-bill+end head-base',((h-b)[:,1]-(h-b)[:,3]).mean().round(3))
