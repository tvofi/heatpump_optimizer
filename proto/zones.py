"""One emitter learner per zone, any kind on any floor. Radiators kW at 30 K (x^1.3), floors kW/K to their own slab.
Source 1: the store's balance (all zones). Source 2: each read zone's own use over a day (its loss, the exchange, its gains).
Truth and first values per zone; rooms read in 0.5 K steps. usage: zones.py rad/slab"""
import numpy as np
N=1.3; DT=5/60; KS=.8; MS=5.; CA=6.; C=500*1.163e-3; DESIGN=.09*36
FIRST={'rad':DESIGN/(34/30)**N, 'slab':DESIGN/(14-DESIGN/KS)}
def reg(kind,x): return (max(0.,x)/30)**N if kind=='rad' else max(0.,x)
def plant(kinds,true,days,seed,loss=(.10,.08),ex=.25,close=(23.,23.)):
    g=np.random.default_rng(seed); T=np.array([21.,21.]); S=T+2; Tb=36.; on=True; rows=[]; dt=1/60
    for i in range(int(days*1440)):
        h=i/60; To=5*np.sin(2*np.pi*(h-9)/24)+4*np.sin(2*np.pi*h/97); c=26+.65*(21-To)
        if on and Tb>c+6: on=False
        if not on and Tb<c-3: on=True
        mix=min(Tb,c); shut=T>np.array(close)
        q=np.array([true[k]*reg(kinds[k],mix-(T[k] if kinds[k]=='rad' else S[k]))*(.1 if shut[k] else 1.) for k in (0,1)])
        Tb+=dt*(7.*on-q.sum()-.003*(Tb-18))/C; q_air=q.copy()
        for k in (0,1):
            if kinds[k]=='slab': f=KS*(S[k]-T[k]); S[k]+=dt*(q[k]-f)/MS; q_air[k]=f
        T=T+dt*(q_air+.15-np.array(loss)*(T-To)-ex*(T-T[::-1]))/CA
        if i%5==0: rows.append((h,7.*on,round(Tb+g.normal(0,.05),1),round(mix+g.normal(0,.05),1),*(np.round(2*T)/2),To,*shut))
    return np.array(rows,float)
def solve(A,B,lo,hi):
    x=np.clip(np.linalg.solve(A,B),lo,hi)
    for _ in range(60):
        for i in (0,1): x[i]=np.clip((B[i]-A[i]@x+A[i,i]*x[i])/A[i,i],lo[i],hi[i])
    return x
def learn(rows,kinds,first,loss,ex,rooms=(1,1),known_shut=True):
    th0=np.array(first,float); th=th0.copy(); A=np.diag(1/(.7*th0)**2); B=th0/(.7*th0)**2; S=rows[0,4:6]+1.5; draw=2.5; acc=None; rm=None
    for a,b in zip(rows[:-1],rows[1:]):
        T=a[4:6]; open_=np.where(a[7:9]>0,.1,1.) if known_shut else np.ones(2)
        x=np.array([reg(kinds[k],a[3]-(T[k] if kinds[k]=='rad' else S[k])) for k in (0,1)])*open_; q=th*x
        for k in (0,1):
            if kinds[k]=='slab': S[k]+=DT*(draw*q[k]/max(q.sum(),1e-6)-KS*(S[k]-T[k]))/MS
        if acc is None: acc=[a[0],a[2],np.zeros(2),0.]
        acc[2]+=DT*x; acc[3]+=DT*(a[1]-.003*(a[2]-18)); d=acc[3]-C*(b[2]-acc[1]); el=b[0]-acc[0]
        if rm is None: rm=[a[0],T.copy(),np.zeros(2),np.zeros(2),S.copy(),0.,np.zeros(2)]
        rm[2]+=DT*x; rm[3]+=DT*(np.array(loss)*(T-a[6])+ex*(T-T[::-1])-.15); rm[5]+=DT*ex*(T[0]-T[1]); rm[6]+=DT*np.array(loss)*(T-a[6])
        if b[0]-rm[0]>=24-1e-9:
            used=rm[3]+CA*(b[4:6]-rm[1])+np.array([MS*(S[k]-rm[4][k]) if kinds[k]=='slab' else 0. for k in (0,1)])
            for k in (0,1):
                if rooms[k]:
                    s=((.3*rm[6][k])**2+(.7*rm[5])**2+1.7**2)*7;   # wrong loss, wrong exchange, half a sensor step at each end; the first two repeat daily
                    H=np.zeros(2); H[k]=rm[2][k]; A=A+np.outer(H,H)/s; B=B+H*used[k]/s
            rm=None; th=solve(A,B,.1*th0,5*th0)
        if el>=1-1e-9 and d>max(C,.5):
            s=9*(.1+.15*d)**2; A=A+np.outer(acc[2],acc[2])/s; B=B+acc[2]*d/s; th=solve(A,B,.1*th0,5*th0); draw=d/el; acc=None
        elif el>=6: acc=None
    P=np.linalg.inv(A); return th,np.sqrt(np.diag(P))/th
def row(name,kinds,tf=(1.,1.),loss_f=(1.,1.),ex=.25,rooms=(1,1),days=20,**pk):
    t=np.array([FIRST[k] for k in kinds]); true=t*np.array(tf); o=[]
    for s in range(3):
        r=plant(kinds,true,days,s,**pk); th,sd=learn(r,kinds,t,np.array([.10,.08])*loss_f,ex,rooms); o.append((*(th/true-1),*sd))
    o=np.array(o); w=[o[np.argmax(abs(o[:,j])),j] for j in (0,1)]
    print(f"{kinds[0]:4s}/{kinds[1]:4s} {name:52s} upper {w[0]:+.2f} (says {o[:,2].max():.2f})  lower {w[1]:+.2f} (says {o[:,3].max():.2f})")
CASES=(("null: first values right",{}),("both 2x bigger",dict(tf=(2.,2.))),("upper 1.5x, lower 0.6x",dict(tf=(1.5,.6))),
    ("same, exchange configured 0.5, true 0.25",dict(tf=(1.5,.6),ex=.5)),("same, lower floor has no thermometer",dict(tf=(1.5,.6),rooms=(1,0))),
    ("same, no source 2",dict(tf=(1.5,.6),rooms=(0,0))),("same, upper loss configured 40 % high",dict(tf=(1.5,.6),loss_f=(1.4,1.))),
    ("same, thermostats that report closing",dict(tf=(1.5,.6),close=(22.,22.))))
if __name__=="__main__":
    import sys
    kinds=tuple(sys.argv[1].split("/"))
    for name,kw in CASES: row(name,kinds,**{"close":(99.,99.),**kw})
