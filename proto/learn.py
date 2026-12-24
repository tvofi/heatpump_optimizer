"""Store-side learner probe. Truth: radiators R30 kW at 30 K excess with exponent n, floor F kW/K (linear), one minute plant.
Learner: windows of the store's heat balance, two coefficients (radiators K x^1.3, floor F), Bayesian least squares on the first values.
Readings every 5 min; rooms rounded to 0.5 K. usage: learn.py"""
import numpy as np
N=1.3
def plant(days,seed,R30=2.7,F=.12,n=1.3,cap_l=500.,res=.1,off_gain=1.,off_level=0.,load=(.10,.08),to=0.,curve=None,fire=0,outage=False,stopped=False,swing=1.,over=0.):
    g=np.random.default_rng(seed); C=cap_l*1.163e-3; dt=1/60; K=R30/30**n
    Tu=Tl=21.; Ts=23.; Tb=36.; on=True; rows=[]
    for i in range(int(days*1440)):
        h=i/60; To=to+swing*(5*np.sin(2*np.pi*(h-9)/24)+4*np.sin(2*np.pi*h/97))
        c=(lambda x:x)(26+.65*(21-To)) if curve is None else curve
        burning=fire and (i%(2*1440))<fire*60
        if burning: c=max(c,55.); 
        hot=fire and (i%(2*1440))<(fire+6)*60
        if hot: c=max(c,55.)
        mix=min(Tb,c); q_fire=14. if burning and Tb<75 else 0.
        if on and Tb>c+over+6: on=False
        if not on and Tb<c+over-3: on=True
        if burning or hot: on=False
        Q=7.*on; gone=outage and (i%2880)>2580
        if gone: on=False;Q=0.
        k=0. if gone or (stopped and not on) else 1. if on else off_gain
        qr=k*K*max(0,mix-Tu)**n; qf=k*F*max(0,mix-Ts)
        if Tu>23.: qr*=.1   # thermostats
        Tb+=dt*(Q+q_fire-qr-qf-.003*(Tb-18))/C
        Ts+=dt*(qf-.8*(Ts-Tl))/5.;Tu+=dt*(qr+.2-load[0]*(Tu-To)-.1*(Tu-Tl))/6.;Tl+=dt*(.8*(Ts-Tl)+.1-load[1]*(Tl-To)-.1*(Tl-Tu))/6.
        if i%5==0:
            rd=lambda v:round((v+g.normal(0,.05))/res)*res
            rows.append((h,Q,np.nan if gone else rd(Tb),np.nan if gone else rd(mix),round(2*Tu)/2,round(2*Tl)/2,bool(burning),Tu>22.9,To))
    return np.array(rows,float),C
def bounded(A,b,lo,hi):
    """The minimum of x'Ax/2 - b'x in a box, two unknowns."""
    x=np.linalg.solve(A,b)
    if (x>=lo-1e-12).all() and (x<=hi+1e-12).all(): return x
    best=None
    for i in (0,1):
        for e in (lo[i],hi[i]):
            j=1-i; y=np.empty(2); y[i]=e; y[j]=np.clip((b[j]-A[j,i]*e)/A[j,j],lo[j],hi[j]); c=y@A@y/2-b@y
            if best is None or c<best[0]: best=(c,y)
    return best[1]
def learn(rows,C,first,meter=True,heat_bias=1.,skip_open=True,sd0=.7,k_slab=.8,rooms=None,outlet=True):
    """first=(radiator kW at 30 K, floor kW/K). Returns mean, covariance of the two in those units, hottest excess learned at.
    The slab is heated by the MEASURED draw times the floor's modelled part of it, never by the learned floor value itself.
    rooms=upper floor's configured loss kW/K: adds one observation a day, the heat that floor used (its loss, the exchange between floors, its gains)."""
    rm=None
    th0=np.array(first,float); on=th0>0; th=th0.copy(); s0=sd0*np.maximum(th0,1e-6)
    A=np.diag(1/s0**2); B=th0/s0**2; Ts=rows[0,5]+1.5; dt=5/60; draw=2.5
    acc=None; gap=-9e9; xmax=0.; nw=0; day=[]
    for a,b in zip(rows[:-1],rows[1:]):
        if len(day)==0 and b[0]>=24: day=[th.copy()]
        if np.isnan(a[2]) or np.isnan(b[2]): acc=None; rm=None; gap=b[0]; draw=0.; continue
        if rooms:
            if rm is None or a[6]: rm=None if a[6] else [a[0],a[4],0.,0.]
            if rm is not None:
                rm[2]+=dt*(max(0,a[3]-a[4])/30)**N*(.1 if a[7] else 1.); rm[3]+=dt*(rooms*(a[4]-a[8])+.1*(a[4]-a[5])-.2)
                if b[0]-rm[0]>=24-1e-9:
                    used=rm[3]+6.*(b[4]-rm[1]); s=(.3*used+1.7)**2*7   # 1.7 kWh: half a sensor step at each end; 7: the loss error repeats every day
                    if on.all() and used>0: A=A+np.outer([rm[2],0],[rm[2],0])/s; B=B+np.array([rm[2],0])*used/s; th=bounded(A,B,.1*th0,np.maximum(5*th0,1e-9))
                    rm=None
        mix=a[3]
        if not outlet:   # the mixed temperature from the model's own curve at the learned values
            lo,hi=0.,60.; need=.18*(21.-a[8])
            for _ in range(24):
                m=(lo+hi)/2; lo,hi=(m,hi) if th[0]*(m/30)**N+th[1]*max(0,m-3.)<need else (lo,m)
            mix=min(a[2],21.+lo)
        xr=max(0,mix-a[4]); xf=max(0,mix-Ts)
        qr,qf=th[0]*(xr/30)**N,th[1]*xf
        Ts+=dt*(draw*qf/max(qr+qf,1e-6)-k_slab*(Ts-a[5]))/5.
        if b[0]-gap<2 or a[6] or (not meter and a[1]>0) or (skip_open and a[7]): acc=None; continue
        if acc is None: acc=[a[0],a[2],np.zeros(2),0.,0.]
        acc[2]+=dt*np.array([(xr/30)**N,xf])*on; acc[3]+=dt*(a[1]*heat_bias-.003*(a[2]-18)); acc[4]=max(acc[4],xr)
        d=acc[3]-C*(b[2]-acc[1]); el=b[0]-acc[0]
        if el>=1-1e-9 and d>max(C,.5):
            H=acc[2]; s=(.1+.15*d)**2*4   # 4: neighbouring windows share their slab's error
            A=A+np.outer(H,H)/s; B=B+H*d/s; th=bounded(A,B,.1*th0,np.maximum(5*th0,1e-9)); nw+=1; xmax=max(xmax,acc[4]); draw=d/el
            acc=None
        elif el>=6: acc=None
    return th,np.linalg.inv(A),xmax,nw,(day or [th])[0]
def out(th,flow): return th[0]*((flow-21)/30)**N, th[1]*(flow-24)
def row(name,pk={},lk={},first=(2.7,.12),days=10):
    w=[]
    for s in range(3):
        rows,C=plant(days,s,**pk); th,P,xm,nw,d1=learn(rows,C,first,**lk)
        t=(pk.get('R30',2.7),pk.get('F',.12)); tn=pk.get('n',1.3)
        e=[]
        for f in (35.,55.):
            tr=t[0]*((f-21)/30)**tn+t[1]*(f-24); e.append(sum(out(th,f))/tr-1)
            h=np.array([((f-21)/30)**N,f-24]); e.append(np.sqrt(h@P@h+(out(th,f)[0]*.1*max(0,np.log((f-21)/max(xm,1))))**2)/sum(out(th,f)))
        w.append((e[0],e[2],e[1],e[3],th[0]/t[0]-1 if t[0] else 0.,th[1]/t[1]-1 if t[1] else th[1],xm,nw,(d1[0]*((14)/30)**N+d1[1]*11)/(t[0]*(14/30)**tn+t[1]*11)-1,np.sqrt(max(0,np.array([1/max(th[0],1e-6),-1/max(th[1],1e-6)])@P@np.array([1/max(th[0],1e-6),-1/max(th[1],1e-6)]))) if th.min()>1e-6 else 0))
    w=np.array(w); m=lambda j:w[np.argmax(abs(w[:,j])),j]
    print(f"{name:46s} total 35C {m(0):+.2f} (sd {w[:,2].max():.2f}) 55C {m(1):+.2f} (sd {w[:,3].max():.2f}) | rad {m(4):+.2f} floor {m(5):+.2f} (ratio sd {w[:,9].max():.2f}) | day1 35C {m(8):+.2f} | hottest {w[:,6].max():.0f} K, {int(w[:,7].min())} windows")
if __name__=="__main__":
    row("null: first values right")
    row("both first values 2x high",first=(5.4,.24)); row("both 2x low",first=(1.35,.06)); row("today's law, both 6x high",first=(16.,.7))
    row("split wrong: rad 2x high, floor 2x low",first=(5.4,.06)); row("split wrong: rad 2x low, floor 2x high",first=(1.35,.24))
    row("split wrong, store charged hot by a fire",{"fire":3},first=(1.35,.24)); row("same, no heat meter",{"fire":3},{"meter":False},first=(1.35,.24))
    L={"to":12.,"swing":.3}
    row("lukewarm only, 2x high",L,first=(5.4,.24)); row("lukewarm only, split wrong",L,first=(1.35,.24)); row("lukewarm, then fire",{**L,"fire":3},first=(1.35,.24))
    row("true exponent 1.2",{"n":1.2},first=(1.35,.24)); row("true exponent 1.4, lukewarm only",{**L,"n":1.4},first=(1.35,.24))
    row("floor takes nothing",{"F":0.,"load":(.18,0.)},first=(2.7,.12)); row("radiators only",{"F":0.,"load":(.18,0.)},first=(5.4,0.)); row("floor only",{"R30":0.,"F":.3,"load":(0.,.18)},first=(0.,.6))
    row("slab transfer configured 1.5x",{"fire":3},{"k_slab":1.2},first=(1.35,.24)); row("null, fire",{"fire":3})
    for c in (35.,100.,1000.): row(f"tank {c:.0f} L",{"cap_l":c},first=(5.4,.24))
    row("tank and outlet rounded to 1 K",{"res":1.},first=(5.4,.24)); row("outages",{"outage":True},first=(5.4,.24))
    row("heat 15 % high, all windows",{},{"heat_bias":1.15},first=(5.4,.24)); row("no meter, pump-off windows",{},{"meter":False},first=(5.4,.24))
    row("emitters give half when pump off",{"off_gain":.5},first=(5.4,.24)); row("circulation stops with pump",{"stopped":True},first=(5.4,.24))
    print("without an outlet sensor")
    for nm,f in (("null",(2.7,.12)),("both 1.8x high",(4.86,.216)),("both 2x low",(1.35,.06))): row(nm,{},{"outlet":False},first=f)
    for c in (32.,50.):
        for o in (False,True): row(f"valve really at {c:.0f} C, outlet {'read' if o else 'not read'}",{"curve":c},{"outlet":o},first=(4.86,.216))
        row(f"valve really at {c:.0f} C, tank kept 12 K hotter, not read",{"curve":c,"over":12.},{"outlet":False},first=(4.86,.216))
        row(f"valve really at {c:.0f} C, tank kept 12 K hotter, read",{"curve":c,"over":12.},{},first=(4.86,.216))
    print("with one observation a day of the upper floor's own use")
    for nm,u in (("loss right",.10),("loss configured 20 % low",.08),("loss configured 40 % high",.14)):
        row("split wrong: rad 2x low, floor 2x high, "+nm[:14],{},{"rooms":u},first=(1.35,.24),days=20)
    row("split wrong: rad 2x high, floor 2x low",{},{"rooms":.10},first=(5.4,.06),days=20)
    row("null",{},{"rooms":.10},days=20); row("null, loss 40 % high",{},{"rooms":.14},days=20)
    row("floor takes nothing",{"F":0.,"load":(.18,0.)},{"rooms":.18},days=20)
