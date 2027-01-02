"""Healthy years and dead pumps against the cold rule: two-node houses, 10 min steps.

The plan is stood in for by its worst healthy behaviour: it rides the floor (+0.3 K), holds heat back in
dear hours only while the room is over the floor, and never preheats before a raised floor or a return.
usage: years.py <arm> <floor memory h> <clock back to zero in Off windows 0|1> <Off window's end h> [every n-th house for cold_watch.step()]
arm = calm|air|night|trip|raise|away|awaylow|quietoff|coarse|all|dead ; awaylow: 10 days at 15 and back to 21
"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import sys, time, numpy as np
arm=sys.argv[1]; rng=np.random.default_rng(13); DT=1/6; N=int(365*24/DT)
H={'light':(.15,3,.0,0),'leaky':(.35,12,0,0),'tight':(.12,4,0,0),'default':(.15,10,0,0),'slab':(.15,10,8,.8),'heavy slab':(.10,18,14,.8)}
C={'north':(2,14),'middle':(6,10),'coast':(9,7)}; K=6
cells=[(h,c,s) for h in H for c in C for s in range(K)]; M=len(cells)
ua,cr,cs,ks=[np.array([H[h][i] for h,_,_ in cells],float) for i in range(4)]
mean,sw=[np.array([C[c][i] for _,c,_ in cells],float) for i in range(2)]
has=cs>0; csd=np.where(has,cs,1)
noise=np.zeros((366,M)); e=rng.normal(0,2.,(366,M))
for d in range(1,366): noise[d]=.8*noise[d-1]+e[d]
FLOOR=21. if arm=='awaylow' else 20.; size=ua*(21-(mean-sw-14))*1.15
U=lambda p: rng.random((366,M))<p
dear=rng.integers(0,24,(366,M)); dearlen=rng.integers(2,7,(366,M)); dhw=rng.integers(0,23,(366,M))
air_d=U(.5); air_h=rng.integers(6,22,(366,M)); air_len=rng.choice([.17,.5,1,2],(366,M),p=[.5,.3,.15,.05])
nightair=U(.3); trip=U(.01); trip_h=rng.integers(0,22,(366,M)); raised=U(.03); away=np.zeros((366,M),bool)
for m in range(M):
    for s in rng.integers(0,355,4): away[s:s+rng.integers(2,9),m]=True
if arm=='awaylow':
    away[:]=False
    for m in range(M):
        for s in rng.integers(0,350,4): away[s:s+10,m]=True
SUB=int(sys.argv[5]) if len(sys.argv)>5 else 9
on=lambda a: arm==a or arm in('all','dead','deadquiet') and a not in('quietoff','coarse')
QE=int(sys.argv[4]); MEM=int(sys.argv[2]); PAUSE=int(sys.argv[3])
TR=[]; RULES=[(2.,4,1e9),(2.,4,0),(2.,0,1e9),(1.5,3,1e9)]  # the rule; without `not rising`; without the hold; lower and sooner; TR=[]  # b: hours within which the rise must bring the room back
W=len(RULES); D=np.array([r[0] for r in RULES])[:,None]; HH=[int(r[1]/DT) for r in RULES]; B=np.array([r[2] for r in RULES])[:,None]; HB=np.array([r[1] for r in RULES])[:,None]
L=36; ring=np.full((L+1,M),99.); held_n=np.zeros((W,M),int); st=np.zeros((W,M),bool); n=np.zeros((W,M),int)
first=np.full((W,M),np.nan); tr=np.full((W,M),np.nan); T=np.full(M,21.); SL=np.full(M,24.); under=np.zeros(M); truelow=np.zeros(M)
fr=np.full((max(1,int(MEM/DT)),M),99.); STOP=24*14; steps=int((STOP+24*6)/DT) if arm.startswith('dead') else N; t0=time.time()
for i in range(steps):
    t=i*DT; d=int(t//24); h=t%24
    To=mean-sw*np.cos(2*np.pi*(t/24-20)/365)+noise[d]-3.5*np.cos(2*np.pi*(h-3)/24)
    fl=np.full(M,FLOOR)
    if on('away') or arm=='awaylow': fl=np.where(away[d],16. if arm!='awaylow' else 15.,fl)
    if on('raise') and h>=8: fl=np.where(raised[d]&(fl==FLOOR),fl+2,fl)
    want=fl+.3+(.5 if 6<=h<22 else 0)
    q=np.clip((want-T)*ua*6+ua*(want-To),0,size)
    q=np.where(((h-dear[d])%24<dearlen[d])&(T>fl+.1),0,q); q=np.where((h>=dhw[d])&(h<dhw[d]+1),0,q)
    if arm in('quietoff','deadquiet') and (h>=22 or h<QE): q=0*q
    if i%9==0: q=np.where(To<5,-.3*size,q)
    u=ua
    if on('air'): u=u+np.where(air_d[d]&(h>=air_h[d])&(h<air_h[d]+air_len[d]),.30,0)
    if on('night') and (h>=22 or h<6): u=u+np.where(nightair[d]&(To>8)&(mean+noise[d]-sw*np.cos(2*np.pi*(d-20)/365)>12),.15,0)
    if arm.startswith('dead') and t>=STOP: q=0*q
    q1=np.where(has,ks*(SL-T),q); T=T+(q1+.35-u*(T-To))*DT/cr; SL=np.where(has,SL+(q-ks*(SL-T))*DT/csd,SL)
    x=T+rng.normal(0,.05,M); x=np.round(x*2)/2 if arm=='coarse' else np.round(x,1)
    if on('trip'): x=np.where(trip[d]&(h>=trip_h[d])&(h<trip_h[d]+1),12.,x)
    ring[i%(L+1)]=x
    fr[i%len(fr)]=fl; fj=fr.min(0) if MEM else fl
    TR.append((x[::SUB].copy(),fl[::SUB].copy()))
    if t==STOP: pre=st.copy()
    if t<24*5: continue
    g=fj-x; under+=(g>1)*DT; truelow=np.maximum(truelow,fl-T)
    cold=g>D; held_n=np.where(cold,held_n+1,0)
    if PAUSE and arm in('quietoff','deadquiet') and (h>=22 or h<QE): held_n[:]=0
    lows={hh:ring[[(i-j)%(L+1) for j in range(hh+1)]].min(0) for hh in set(HH)}
    low=np.stack([lows[hh] for hh in HH]); hn=np.array(HH)[:,None]
    fire=cold&~st&(held_n>hn)&(x<low+np.where(B==0,99,.2))
    st=(st&(g>.5))|fire; n+=fire
    if arm.startswith('dead') and t>=STOP:
        f=fire&np.isnan(first); first=np.where(f,t-STOP,first); tr=np.where(f,T,tr)
print(f'== {arm} floor-memory {MEM} h, pause {PAUSE}: {M} houses, hours >1 K under, median/max {np.median(under):.0f}/{under.max():.0f}; deepest {truelow.max():.1f} K; {time.time()-t0:.0f}s')
for k,(d,h,r) in enumerate(RULES):
    if arm.startswith('dead'):
        due=truelow>d+1
        print(d,h,r,'due',due.sum(),'missed',(np.isnan(first[k])&due).sum(),'h p50/p90/max',np.round(np.nanpercentile(first[k],[50,90,100]),1),'room p50/min',np.nanmedian(tr[k]).round(1),np.nanmin(tr[k]).round(1))
    else: print(d,h,r,'alarms',n[k].sum(),'houses',(n[k]>0).sum(),{a:int(sum(n[k][j] for j,c in enumerate(cells) if c[0]==a)) for a in H} if n[k].sum() else '')

if arm.startswith('dead'): print('   not alarmed after the stop',int(np.isnan(first[0]).sum()),'of which already standing before it',int((np.isnan(first[0])&pre[0]).sum()))
import cold_watch as cw; from datetime import datetime,timedelta
t1=time.time(); z=datetime(2026,1,1); tot=0; diff=0; J=range(TR[0][0].size)
for j in J:
    s=cw.Cold(); c=0
    for i,(a,b) in enumerate(TR):
        h=(i*DT)%24
        s2=cw.step(s,z+timedelta(minutes=10*i),float(a[j]),float(b[j]),not(arm in('quietoff','deadquiet') and (h>=22 or h<QE)))
        c+=(s2.standing and not s.standing and i*DT>=120); s=s2
    tot+=c; diff+=abs(int(c)-int(n[0][::SUB][j]))
print('   scalar cold_watch on',len(J),'of the houses: alarms',tot,'difference from the simulation',diff,f'{(time.time()-t1)/len(TR)/len(J)*1e6:.0f} us a step')
