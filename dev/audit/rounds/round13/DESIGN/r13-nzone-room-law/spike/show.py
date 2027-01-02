import json,sys,numpy as np
f,*keys=sys.argv[1:]; R=[json.loads(l) for l in open(f) if l[0]=='{']
ks=[k for k,v in R[0].items() if isinstance(v,dict) and 'd' in v]
thr=lambda r:max(1.,.003*r['P'])
for k in ks:
    d=np.array([r[k]['d'] for r in R]); P=np.array([r['P'] for r in R]); w=int(d.argmax())
    print(f"{k:12s} n={len(d)} mean {d.mean():+7.2f} med {np.median(d):+6.2f} worst {d.max():+7.2f} ({R[w]['house']}, {R[w]['weather']}, {R[w]['pump']}, {R[w]['found']}, P {P[w]}) >0.5:{(d>.5).sum()} >1:{(d>1).sum()} >1 and >0.3%:{sum(x>thr(r) for x,r in zip(d,R))}")
if 'bad' in keys:
    for r in R:
        b={k:(r[k]['d'],r[k]['bill'],r[k]['under'],r[k]['mn'],r[k]['took']) for k in ks if r[k]['d']>.5}
        if b: print(r['house'],r['weather'],r['pump'],r['found'],r.get('err'),r['P'],b)
