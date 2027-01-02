"""On the days the line calls a faulty house fine: which sentence, and what did the house's own thermometers read in those cycles?"""
import sys
from multiprocessing import Pool
from datetime import timedelta
import numpy as np, replay as R, all_well as aw
from custom_components.heatpump_optimizer import cold_watch as cw
TANKS=(40.,35.,30.,25.); ROOMS=(0.5,1.,2.)
def cell(a):
    arm,j,W=a; X,FL,TW,bad,away=W; out={}
    lay=R.LAY.index(R.cells[j][2]); cold=cw.Cold(); days={}
    run={k:0. for k in TANKS}
    for c in range(len(X)):
        i=c*R.CYC; d=i//144; now=R.Z+timedelta(minutes=30*c); b=bool(bad[i]); room=float(X[c]); fl=float(FL[c])
        cold=cw.step(cold,now,room if lay!=3 else None,fl,True)
        start=c%672==0
        s=R.said(True,not start,not start,None if lay==3 else True,(),(('house_cold',False),) if cold.standing else (),bool(away[d]),'the design')
        for k in TANKS: run[k]=run[k]+.5 if TW[c]<k else 0.
        if b!=(not arm.startswith('healthy')) or s in aw.ASKS: continue
        D=days.setdefault(d,{})
        def add(k): D[k]=D.get(k,0)+.5
        add('fine'); add('says '+s)
        aiw=s in('well','away','learning')
        if aiw: add('ALLWELL')
        for k in TANKS:
            if TW[c]<k and aiw: add(f'ALLWELL tank<{k:.0f}')
            if run[k]>4 and aiw: add(f'ALLWELL tank<{k:.0f} for >4h')
        if lay!=3 and aiw:
            for k in ROOMS:
                if room<fl-k: add(f'ALLWELL room {k} K under floor')
    for D in days.values():
        for k,h in D.items():
            if h>=1: out[k]=out.get(k,0)+1
    return out
if __name__=='__main__':
    arm=sys.argv[1]; X,X2,FL,TW,TR,bad,gaps,away=R.physics(arm)
    with Pool(int(sys.argv[2])) as p: rs=p.map(cell,[(arm,j,(X[:,j],FL[:,j],TW[:,j],bad[:,j],away[:,j])) for j in range(R.M)],chunksize=3)
    t={}
    for r in rs:
        for k,v in r.items(): t[k]=t.get(k,0)+v
    print('##',arm); [print(f'  {v:6d} days  {k}') for k,v in sorted(t.items())]
