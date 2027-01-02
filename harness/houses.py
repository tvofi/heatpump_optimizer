"""Houses of the second review and more, every rule on the same real house through the prototype's own saving_house.settled; month row by the product's ledger.
Run from the prototype's tree: KINDS=<this folder> python3 houses.py SET ...   SEK; "off" is shown less true; truth = the same house under the plain thermostat.
Built on the reviewer's rev2.py. Rules: this (the design), shared (every loss cools both), before (round 2: every large loss in a warmer house its own),
mild (the same above 5 degrees outdoors only), alone (this without the quick room)."""
import os, sys, math, logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
logging.disable(50); sys.path[:0]=["tests/hastub","tests","custom_components",os.environ.get("KINDS","")]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
RULES=("this","shared","before","mild","alone")
#        mean half day-sd sun price swing month
CLIM={"jan":(-3.,3.,2.5,120.,1.1,.8,1),"apr":(6.,6.,2.5,600.,.9,.6,4),"may":(10.,6.,2.5,650.,.8,.6,5),"jul":(18.,6.,2.5,750.,.5,.4,7),"mar":(2.,4.,2.5,350.,1.,.7,3),"cst":(6.,2.,2.5,80.,1.1,.8,1),"oct":(7.,4.,2.5,250.,1.,.7,10)}
def sky(season,days,seed):
    m,a,sd,s,pr,sw,_=CLIM[season]; g=np.random.default_rng(seed); off=0.; O=[];U=[];P=[]
    for d in range(days):
        off=.7*off+g.normal(0,sd); cl=g.uniform(.15,1.); lvl=pr*g.uniform(.7,1.3)
        for q in range(48):
            h=q/2; O.append(m+off+a*math.sin((h-9)/24*2*math.pi)); U.append(s*cl*max(0.,math.sin((h-5)/15*math.pi)) if 5<h<20 else 0.)
            P.append(max(.05,lvl+pr*sw*(.55*math.exp(-((h-8)/2)**2)+.75*math.exp(-((h-18.5)/2.5)**2)-.5*math.exp(-((h-3)/3)**2))))
    return map(np.array,(O,U,P))
def living(o,h,T,out,cold):
    """kW into the room from people, stove; kW/K of open window"""
    kw=.55 if 17<=h<23 else .2; vent=0.
    if o.get("sleep") and (h>=22 or h<6): vent=o["sleep"]
    if o.get("stove") and 17.5<=h<21.5 and cold: kw+=o["stove"]
    a=o.get("air")                                       # airing: 10 minutes at these hours, whatever the room
    if a and any(x<=h<x+1/6 for x in a): vent=o.get("gust",1.2)
    if o.get("night") and (h>=21 or h<7) and T>o["night"] and out<T: vent=o.get("wide",.5)  # windows stand open on a summer night
    return kw,vent
class One:
    """air, slab, deep wall"""
    def __init__(s,o,m): s.T,s.B,s.W=21.,23.,20.5; s.o,s.m=o,m; s.k=o.get("loss",1.); s.cr=o.get("cr",3.5); s.open=False
    def run(s,kw,out,u,h,wind,cold):
        q=kw*s.m.compute_cop(out)
        for i in range(round(120*s.o.get("H",.5))):
            dt=1/120; g,v=living(s.o,(h+i/120)%24,s.T,out,cold); 
            if s.o.get("opens"): s.open=s.T>s.o["opens"] or (s.open and s.T>s.o["opens"]-.7); v+=.5 if s.open else 0.  # the first review's windows
            a=.9*(s.B-s.T); w=.7*(s.W-s.T)
            s.T+=dt*(a+w+g+.0095*u-(.11*s.k+v)*(s.T-out))/s.cr; s.B+=dt*(q-a)/5.5; s.W+=dt*(-w-.04*s.k*(s.W-out))/8.
    def state(s,out):
        from heatpump_optimizer.thermal_model import ThermalState
        return ThermalState(room_temperature=s.T,slab_temperature=s.B,upper_floor_temperature=s.T,lower_floor_temperature=s.T,outdoor_temperature=out,buffer_tank_temperature=35.)
class Model:
    """the product's own step on other parameters than it is given (tank, floors), people, stove and airing on top"""
    def __init__(s,o,m,start,names,mass): s.o,s.m,s.s,s.names,s.mass=o,m,start,names,mass
    def run(s,kw,out,u,h,wind,cold):
        for i in range(round(12*s.o.get("H",.5))):
            s.s=s.m.simulate_step(s.s,kw,out,wind,0.,u,1/12)
            new={}
            for n,c in zip(s.names,s.mass):
                T=getattr(s.s,n); g,v=living(s.o,(h+i/12)%24,T,out,cold)
                if s.o.get("opens"):
                    op=s.__dict__.setdefault("op",{}); op[n]=T>s.o["opens"] or (op.get(n,False) and T>s.o["opens"]-.7); v+=.5 if op[n] else 0.
                share=1. if len(s.names)==1 else (.3 if "upper" in n else .7)
                new[n]=T+(g*share-min(1.,v*share/c/12)*c*12*(T-out))/12/c
            if len(new)==2: new["room_temperature"]=sum(new.values())/2
            s.s=replace(s.s,**new)
    def state(s,out): return replace(s.s,outdoor_temperature=out)
def one(job):
    name,season,ctl,o=job
    from heatpump_optimizer import saving_house as SH, ledger as L
    from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries, ThermalState
    import kinds; from profiles import solve_inputs
    opt,_c,_g=kinds.build({"two_zone":False,"dhw":False,"buffer_tank_volume":0.,**o.get("conf",{})},{}); p=opt.model.params; opt.config.min_temp=o.get("floor",opt.config.min_temp); quick,share=SH.__dict__.setdefault('_own_rules',(SH._quicker,SH._FOLLOWS_WARMTH))  # a worker process runs several houses
    rules=RULES; days,lead,WATER,wind=o.get("days",30),3,.2,2.; H=o.get("H",.5); N=round(24/H); O,U,P=(v[(np.arange((days+lead+2)*N)*48)//N] for v in sky(season,days+lead+2,o.get("seed",21))); mon=CLIM[season][6]
    t0=datetime(2026,mon,1,tzinfo=timezone.utc)-timedelta(days=lead); hr=np.arange(N)*H; want=np.where((hr>=22)|(hr<6.5),o.get("low",19.5),21.)
    s0=ThermalState(room_temperature=21.,slab_temperature=22.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=35.)
    def mk():
        if "real" not in o: return One(o,opt.model)
        two=p.two_zone_enabled; names=("upper_floor_temperature","lower_floor_temperature") if two else ("room_temperature",)
        rp=replace(p,**{k:getattr(p,k)*f for k,f in o["real"].items()})
        return Model(o,ThermalModel(rp),s0,names,(rp.upper_floor_thermal_mass,rp.lower_floor_thermal_mass) if two else (rp.room_thermal_mass,))
    a,b=mk(),mk(); heat=opt._stored_thermal_energy; rng=np.random.default_rng(3); stp=o.get("step",0.)
    def seen(st):
        if not stp: return st
        f=lambda x: round(x/stp)*stp
        return replace(st,**{n:f(getattr(st,n)) for n in ("room_temperature","upper_floor_temperature","lower_floor_temperature")})
    n4=round(4*H)
    ser=lambda x,y:WeatherSeries(outdoor_temps=np.full(n4,x),wind_speeds=np.full(n4,wind),precipitation=np.zeros(n4),solar_radiation=np.full(n4,y))
    thermo=lambda st,x,y,g,start:float(np.mean(opt._compute_baseline_power(ser(x,y),st,.25,np.full(n4,g),**({"start":start} if start is not None else {}))[0]))
    led={r:L.MonthlyLedger() for r in RULES}; house=dict.fromkeys(RULES); tot=dict.fromkeys("paid kwh twin today th dh".split(),0.); cops=[]; gaps=[]; res=None; s=seen(a.state(float(O[0])))
    for k in range((days+lead)*N):
        q=k%N; x,y,pr=float(O[k]),float(U[k]),float(P[k]); when=t0+timedelta(minutes=60*H*k); book=k>=lead*N; t=seen(b.state(x)); cold=O[k-q:k-q+N].mean()<o.get("stove_below",0.)
        goal=float(want[q]); day=P[k-q:k-q+N]; r=np.argsort(np.argsort(day,kind="stable"),kind="stable")[q]*48/N
        if ctl=="solver":
            goal=21.
            if k%8==0:
                w=slice(k,k+48); res=opt.optimize(inputs=solve_inputs(initial_state=s,prices=P[w],outdoor_temps=O[w],wind_speeds=np.full(48,wind),precipitation=np.zeros(48),solar_radiation=U[w],start_time=when.replace(tzinfo=None)))
            kw=float(res.power_schedule[k%8])
        elif ctl=="tank":                                # the tank is charged in the cheap third to 50 degrees and carries the day
            kw=min(p.max_electrical_power,4.) if r<16 and s.buffer_tank_temperature<50. and s.room_temperature<23. else 0.
        else: kw=thermo(s,x,y,goal+(0. if ctl=="plain" else o.get("up",1.) if r<16 else -o.get("down",1.) if r>=32 else 0.),s)
        tkw=thermo(t,x,y,goal,t); held=thermo(s,x,y,goal,None); pred=s
        for _ in range(round(4*H)): pred=opt.model.simulate_step(pred,kw,x,wind,0.,y,.25)
        fa,fb=a.state(x),b.state(x); a.run(kw,x,y,q*H,wind,cold); b.run(tkw,x,y,q*H,wind,cold); nx=float(O[k+1]); e=seen(a.state(nx)); cop=opt.model.compute_cop(x)
        pend={"when":when,"diag":{"rain":0.,"state":s,"planned":{"electrical_power":kw,"outdoor_temp":x,"wind_speed":wind,"precipitation":0.,"solar_radiation":y,"external_heat_kw":0.,"humidity":None}},"reference_target":goal,"reference_dhw_kw":WATER,"comfort_kw":0.,"steady_cop":cop,"power":kw+WATER,"spot_price":pr,"grid_fee":0.,"wood_heated":None,"valve_target":None}
        for r_ in rules:
            SH._FOLLOWS_WARMTH={"this":share,"shared":1e9,"before":-1.,"mild":-1. if x>5. else 1e9,"alone":share}[r_]; SH._quicker=quick if r_!="alone" else (lambda t_:np.zeros(t_.shape[1]))
            done=SH.settled(house[r_],opt,pend,e,H,2.); house[r_]=done["reference_house"]
            if book: led[r_].observe_spot_and_settle_savings(when,pr,done,(kw+WATER)*H,H)
        if book:
            E=H*pr; tot["paid"]+=(kw+WATER)*E; tot["kwh"]+=(kw+WATER)*H; tot["twin"]+=(tkw+WATER)*E; tot["today"]+=(held+WATER)*E; cops.append(cop)
            tot["dh"]+=heat(a.state(nx))-heat(fa)-heat(b.state(nx))+heat(fb); tot["th"]+=heat(pred)-heat(s); gaps.append(fa.room_temperature-fb.room_temperature)
        s=e
    each=tot["paid"]/tot["kwh"]/np.mean(cops); true=tot["twin"]-tot["paid"]+tot["dh"]*each; now=datetime(2026,mon+2,1,tzinfo=timezone.utc)
    rows={r:L.build_savings_row(led[r],f"2026-{mon:02d}",now) for r in RULES}; said=rows["this"]; off={r:round(w["baseline_sek"]-w["actual_sek"],2)-true for r,w in rows.items()}
    U_=np.array(house["this"]["taught"]); how=" ".join(f"{b/max(a_,1e-9):.2f}" for a_,b in zip(U_[7],U_[8]))
    unseen=led['this'].meta_mean(f'2026-{mon:02d}','heat_unseen')/max(led['this'].meta_mean(f'2026-{mon:02d}','heat_given'),1e-9)
    return (f"{name:46s} bill {tot['paid']:6.0f} true {true:7.1f} {'none stated' if said['savings_sek'] is None else 'stated     '} | off: today {tot['today']-tot['paid']+tot['th']*each-true:+7.1f}  "+"  ".join(f"{r} {v:+6.1f}" for r,v in off.items())
        +f" | {100*off['this']/tot['paid']:+5.1f}% of bill | warmer {np.mean(gaps):+.1f} unseen {unseen:+.2f} follows warmth {how}")
T2={"conf":{"two_zone":True}}; TK={"conf":{"buffer_tank_volume":750.,"mixing_valve_mode":"manual"}}; TK2={"conf":{"two_zone":True,"buffer_tank_volume":750.,"mixing_valve_mode":"manual"}}
UN={"upper_floor_heat_loss":1.4,"lower_floor_heat_loss":.75}; WORSE={"buffer_tank_volume":.8,"room_thermal_mass":.7,"heat_loss_coefficient":1.15}
SETS={
"null":[("jan plain",  "jan","plain",{}),("jan plain, airing 7 and 21","jan","plain",{"air":(7.,21.)}),("two floors unequal, plain","jan","plain",{**T2,"real":UN}),("tank, plain","jan","plain",{**TK,"real":WORSE}),("stove, plain","jan","plain",{"stove":2.5}),("summer nights open, plain","jul","plain",{"night":21.}),("tank as modelled, carries the day (null)","jan","tank",{**TK,"real":{}})],
"window":[(f"{s} windows open at night, +{u:g}/-1","%s"%s,"shift",{"night":21.,"up":u}) for s in("jul","may") for u in(1.,2.)],
"airing":[(f"jan airing {len(a)} a day, +{u:g}/-1, night {n}","jan","shift",{"air":a,"up":u,"low":n}) for a,u,n in(((7.,),1.,19.5),((7.,21.),1.,19.5),((7.,21.),2.,19.5),((7.,13.,21.),2.,21.),((7.,21.),2.,21.))]+[("mar airing 2 a day, +2/-1","mar","shift",{"air":(7.,21.),"up":2.})],
"stove":[(f"jan stove 2.5 kW evenings, +{u:g}/-1, night {n}","jan","shift",{"stove":2.5,"up":u,"low":n,"stove_below":c}) for u,n,c in((1.,19.5,0.),(2.,19.5,0.),(1.,21.,0.),(1.,19.5,-4.))],
"floors":[(f"jan two floors unequal, +{u:g}/-1, mass x{m}","jan","shift",{**T2,"up":u,"real":{**UN,"upper_floor_thermal_mass":m,"lower_floor_thermal_mass":m}}) for u,m in((1.,1.),(2.,1.),(1.,.5),(2.,.5))]+[("  the same, airing 2 a day, +2/-1, mass x0.5","jan","shift",{**T2,"up":2.,"air":(7.,21.),"real":{**UN,"upper_floor_thermal_mass":.5,"lower_floor_thermal_mass":.5}})],
"tank":[("jan 750 l carries the day","jan","tank",{**TK,"real":WORSE}),("jan 750 l carries the day, airing 2","jan","tank",{**TK,"real":WORSE,"air":(7.,21.)}),("mar 750 l carries the day","mar","tank",{**TK,"real":WORSE}),("jan 750 l two floors unequal, +2/-1","jan","shift",{**TK2,"up":2.,"real":{**UN,"buffer_tank_volume":.8}})],
"coarse":[(f"jan thermometer in {d} K steps{t}","jan","shift",{"step":d,**e}) for d in(.1,.5) for t,e in(("",{}),(", airing 2",{"air":(7.,21.)}))],
"opens":[(f"{z} opens at {w}, +{u:g}/-1, seed {d}",z,"shift",{"opens":w,"up":u,"seed":d}) for z,w,u,d in(("apr",23.,2.,11),("apr",22.,2.,11),("apr",22.,1.,5),("jan",23.,2.,11))],
"seed5":[(f"jan airing 2 a day, +{u:g}/-1, night {n}, seed 5","jan","shift",{"air":(7.,21.),"up":u,"low":n,"seed":5}) for u,n in((1.,19.5),(2.,21.))]+[("mar 750 l carries the day, seed 5","mar","tank",{**TK,"real":WORSE,"seed":5})],
"gust":[(f"jan airing 2, one change of air x{g/.5:g}, +{u:g}/-1, night {n}","jan","shift",{"air":(7.,21.),"gust":g,"up":u,"low":n}) for g in(.35,.5) for u,n in((1.,19.5),(2.,21.))],
"held":[(f"solver 8 days, never under {m}: {n}","jan","solver",{"days":8,"floor":m,**e}) for m in(20.5,21.) for n,e in(("no airing",{}),("airing 2",{"air":(7.,21.)}))],
"solver":[(f"solver 8 days: {n}",s,"solver",{"days":8,**e}) for n,s,e in(("jan airing 2","jan",{"air":(7.,21.)}),("jan stove","jan",{"stove":2.5}),("jan two floors unequal","jan",{**T2,"real":UN}),("jan 750 l","jan",{**TK,"real":WORSE}),("may nights open","may",{"night":21.}))],
}

A={"air":(7.,21.)}
SETS["new"]=[("jan opens at 22, +2/-1","jan","shift",{"opens":22.,"up":2.}),("jan opens at 21.5, +1/-1","jan","shift",{"opens":21.5}),("mar opens at 22, +2/-1","mar","shift",{"opens":22.,"up":2.}),
("coast, airing 2, +2/-1, night 21","cst","shift",{**A,"up":2.,"low":21.}),("coast, airing 2, +1/-1","cst","shift",A),("coast, opens at 22, +2/-1","cst","shift",{"opens":22.,"up":2.}),
("apr airing 2, +2/-1","apr","shift",{**A,"up":2.}),("apr airing 2, +1/-1","apr","shift",A),("may airing 2, +2/-1","may","shift",{**A,"up":2.}),("oct airing 2, +2/-1, night 21","oct","shift",{**A,"up":2.,"low":21.}),("oct opens 22, +2/-1","oct","shift",{"opens":22.,"up":2.}),
("jan two floors airing 2, +2/-1, night 21","jan","shift",{**T2,**A,"up":2.,"low":21.,"real":UN}),("jan two floors opens 22, +2/-1","jan","shift",{**T2,"opens":22.,"up":2.,"real":UN}),("apr two floors opens 22, +2/-1","apr","shift",{**T2,"opens":22.,"up":2.,"real":UN}),
("apr plain opens 22","apr","plain",{"opens":22.}),("apr no window, +2/-1","apr","shift",{"up":2.})]

Y={"up":2.,"low":21.}
SETS["hab"]=[("jan airing 5 a day, +2/-1, night 21","jan","shift",{**Y,"air":(7.,10.,13.,17.,21.)}),("coast airing 5 a day, +2/-1, night 21","cst","shift",{**Y,"air":(7.,10.,13.,17.,21.)}),
("jan airing 3, hour cycle","jan","shift",{**Y,"air":(7.,13.,21.),"H":1.}),("jan airing 3, quarter cycle","jan","shift",{**Y,"air":(7.,13.,21.),"H":.25}),
("mar opens 22, +2/-1, hour cycle","mar","shift",{"up":2.,"opens":22.,"H":1.}),("mar opens 22, +2/-1, quarter cycle","mar","shift",{"up":2.,"opens":22.,"H":.25}),
("apr opens 22, +2/-1, hour cycle","apr","shift",{"up":2.,"opens":22.,"H":1.,"seed":11}),("apr opens 22, +2/-1, quarter cycle","apr","shift",{"up":2.,"opens":22.,"H":.25,"seed":11}),
("mar opens 22 and airing 2, +2/-1","mar","shift",{"up":2.,"opens":22.,**A}),("apr opens 22 and airing 2, +2/-1","apr","shift",{"up":2.,"opens":22.,**A}),
("jan window ajar all night, +2/-1","jan","shift",{**Y,"sleep":.08}),("jan window open all night, +2/-1","jan","shift",{**Y,"sleep":.3}),
("jan plain, opens 21.5","jan","plain",{"opens":21.5}),("apr opens 24, +2/-1","apr","shift",{"up":2.,"opens":24.}),
("jan airing 3 a day 20 min","jan","shift",{**Y,"air":(7.,7.17,13.,13.17,21.,21.17)}),("jan two floors opens 23, +2/-1","jan","shift",{**T2,"opens":23.,"up":2.,"real":UN})]
SETS["solver2"]=[(f"solver 8 days: {n}",s,"solver",{"days":8,**e}) for n,s,e in(("jan opens at 22","jan",{"opens":22.}),("apr opens at 22","apr",{"opens":22.}),("mar two floors opens at 22","mar",{**T2,"opens":22.,"real":UN}),("coast airing 2, never under 21","cst",{**A,"floor":21.}),("jan two floors airing 2","jan",{**T2,**A,"real":UN}),("may airing 2","may",A))]
SETS["nights"]=[(f"{z} windows open every night, +{u:g}/-1, seed {d}",z,"shift",{"night":21.,"up":u,"seed":d}) for z in("oct","apr","may") for u,d in((2.,1),(2.,4),(1.,1))]
SETS["leak"]=[(f"{z} loses {k:g} times as much, +{u:g}/-1","%s"%z,"shift",{"loss":k,"up":u,"low":n}) for z in("jan","mar") for k,u,n in((1.25,2.,19.5),(1.5,2.,21.),(1.5,1.,19.5))]
SETS["ajar"]=[(f"{z} windows a {n} as wide every night, +2/-1, seed {d}",z,"shift",{"night":21.,"up":2.,"seed":d,"wide":w}) for z,d in(("oct",1),("oct",5),("mar",1),("apr",1)) for n,w in(("half",.25),("fifth",.1))]
SETS["snight"]=[(f"solver 8 days: {z} windows open every night{t}",z,"solver",{"days":8,"night":21.,"seed":1,**e}) for z,t,e in(("jan","",{}),("jan",", never under 21",{"floor":21.}),("oct","",{}),("mar","",{}),("apr","",{}),("oct",", never under 20.5",{"floor":20.5}),("mar",", never under 20.5",{"floor":20.5}))]
SETS["jnight"]=[(f"jan windows {n} every night, +{u:g}/-1, night {lo}","jan","shift",{"night":21.,"up":u,"seed":1,"wide":w,"low":lo}) for n,w in(("open",.5),("a fifth as wide",.1)) for u,lo in((2.,19.5),(1.,19.5),(1.,21.))]
if __name__=="__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS","4"))) as ex:
        for r in ex.map(one,[j for a in sys.argv[1:] for j in SETS[a]]): print(r,flush=True)
