"""Live review, the second review's two findings on my own houses. argv: tree [repair]
A: single steps with a source limit, pump off: does the store gain heat from the source while a circuit gets less than it asks? B: one-zone house without a valve, room source: step against batch."""
import sys,os
t=sys.argv[1]; sys.path[:0]=[t+"/tests/hastub",t+"/tests",t+"/custom_components"]
src=open("fuzz.py").read().split("r=np.random")[0]
exec(compile(src,"f","exec"))
INF=vs.SourceStep(math.inf,None,5.0)
r=np.random.default_rng(11); tot=sh=0; worst=(0,); below=mono=0
for nm,m in houses("manual").items():
    n=c=0; w=0.
    for _ in range(40):
        s=st(r,m); out=float(r.uniform(-12,6))
        _,ask=deliver(m,s,0.,out,INF); _,q0=deliver(m,s,0.,out,None); prev=None
        for cap in (1.,2.,4.,6.5,12.):
            CAP.clear(); _,q=deliver(m,s,0.,out,vs.SourceStep(cap,None,5.0))
            stores=sum(g.stores[:,0] for g in CAP)/len(CAP); got=q.sum(); short=float(np.maximum(ask-q,0).sum()); into=float(max(-stores.sum(),0))
            n+=1; x=min(short,into)
            if x>1e-6: c+=1; w=max(w,x)
            below=max(below,float((q0-q).max()))
            if prev is not None: mono=max(mono,float((prev-q).max()))
            prev=q
    tot+=n; sh+=c; print(f"{nm:18s} short while the tank is warmed {c:3d} of {n}  most {w:.3f} kW",flush=True)
print("ALL",sh,"of",tot,"under no source, most",round(below,6),"kW; falls as capacity rises, most",round(mono,6),"kW")
n=d=0;mx=0.
for k in range(40):
    m=mk({"mixing_valve_mode":"none"},two_zone_enabled=False); s=st(r,m); ex=float(r.uniform(.2,3)); out=float(r.uniform(-15,8)); pw=float(r.uniform(0,3))
    try:
        x=m.simulate_step(s,pw,out,dt_hours=.25,room_heat_kw=ex)
        b=m.simulate_trajectory_batch(s,np.array([[pw]]),WeatherSeries(outdoor_temps=np.array([out]),room_heat_kw=np.array([ex])),dt_hours=.25)
    except TypeError as e: print("B signature",e); break
    n+=1; dd=abs(float(b["room"][0,1])-x.room_temperature); d+=dd>0; mx=max(mx,dd)
print("B differing",d,"of",n,"most",mx)
