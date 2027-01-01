"""Reviewer's own healthy houses against the cold rule as the note's cold_watch.step states it (vectorised; away_scalar.py checks it against step()).
Two-node house, 10 min steps, 150 winter days; unlike the note's: undersized pumps, a room set-back by clock, a long away, owner Off windows, power cuts.
usage: sim.py"""
import numpy as np, sys
DT=1/6; H=24; N=int(150*24/DT); rng=np.random.default_rng(7)
TYPES={'light':(.15,3,0,0),'leaky':(.35,12,0,0),'default':(.15,10,0,0),'slab':(.15,10,8,.8),'heavy slab':(.10,18,14,.8)}
names=[t for t in TYPES for _ in range(20)]; M=len(names); p=np.array([TYPES[t] for t in names],float).T
ua,cr,cs,ks=p; has=cs>0; csd=np.where(has,cs,1)
e=rng.normal(0,2.2,(151,M)); w=np.zeros((151,M))
for d in range(1,151): w[d]=.8*w[d-1]+e[d]
TR=[]
def run(size_at,floor,off=lambda t:False,dead=None,cut=None,reset=True):
    """size_at: outdoor temperature the pump just holds 21 C at"""
    size=ua*(21-size_at); T=np.full(M,21.); S=np.full(M,25.); held=np.zeros(M); st=np.zeros(M,bool); n=np.zeros(M,int); first=np.full(M,np.nan)
    L=int(4/DT); ring=np.full((L+1,M),99.); F=[]; deep=0.
    for i in range(N):
        t=i*DT; d=int(t//24); h=t%24; To=-2-6*np.sin(np.pi*d/150)+w[d]-3*np.cos(2*np.pi*(h-3)/24); fl=floor(t)
        q=np.clip((fl+.3-T)*ua*6+ua*(fl+.3-To),0,size); hot=off(t)
        if hot or (dead is not None and t>=dead) or (cut and cut[0]<=t<cut[1]): q=q*0
        q1=np.where(has,ks*(S-T),q); T=T+(q1+.3-ua*(T-To))*DT/cr; S=np.where(has,S+(q-ks*(S-T))*DT/csd,S)
        x=np.round(T+rng.normal(0,.05,M),1); TR.append((x[::5].copy(),fl)); ring[i%(L+1)]=x; F.append(fl); g=min(F[-int(48/DT):])-x
        if t<72: continue
        deep=max(deep,float((fl-T).max())); cold=g>2
        held=np.where(cold & (not hot),held+1,0 if reset else np.where(cold,held,0))
        fire=cold&(not hot)&~st&(held>L)&(x<ring.min(0)+.2); st=(st&(g>.5))|fire; n+=fire
        if dead is not None and t>=dead: first=np.where(fire&np.isnan(first),t-dead,first)
    by={a:int(sum(n[j] for j in range(M) if names[j]==a)) for a in TYPES}
    return n.sum(),(n>0).sum(),by,round(deep,1),first
c=lambda t:20.
def show(k,r,dead=False):
    f=r[4]; print(f"{k:58s} alarms {r[0]:4d} in {r[1]:3d} of {M} houses, deepest {r[3]} K",r[2] if r[0] and not dead else '', f"| found {int((~np.isnan(f)).sum())}, median {np.nanmedian(f):.1f} h" if dead and (~np.isnan(f)).any() else '| found 0' if dead else '')
import warnings; warnings.filterwarnings('ignore')
every=lambda p,l:(lambda t:(t%p)<l)


sys.path.insert(0,sys.argv[1]); import cold_watch as cw
from datetime import datetime,timedelta
z=datetime(2026,1,1)
r=run(-15,lambda t:15. if 480<=t<720 else 21.); show('10 days at 15, back to 21 (vectorised)',r); tr=TR[:]
def scalar(j,keep):
    """keep: an old lower floor is forgotten only once the room has reached the new one (reviewer's variant)"""
    s=cw.Cold(); c=0; low=None; at=None
    for i,(x,f) in enumerate(tr):
        ff=f
        if keep:
            low=f if low is None or f<low or x[j]>=f-.5 else low; ff=low
        s2=cw.step(s,z+timedelta(minutes=10*i),float(x[j]),ff)
        if s2.standing and not s.standing and i*DT>=72:
            c+=1; at=at or round(i*DT-720)
        s=s2
    return c,at
n=range(len(tr[0][0])); a=[scalar(j,False) for j in n]; b=[scalar(j,True) for j in n]
print("the note's own step() on 20 of the houses: alarms",sum(c for c,_ in a),"hours after the return",[t for _,t in a if t],"| variant that keeps the old floor until the room is back:",sum(c for c,_ in b))
