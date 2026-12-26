"""One row per D12 setup in a plant written for this test. Prints what the check says, right and wrongly entered.
Synthetic: no recorded install. Usage: python3 rows.py"""
import sys, dataclasses as dc, collections
import numpy as np
from setup_check import *
ROLES=("pump_supply","pump_return","loop_supply","loop_return","buffer","hot_water","indoor","outdoor")
def plant(seed,days=10,pipe="direct",emitter="floor",dhw=True,combi=False,onoff=False,wood=False,valve=None,
          power=True,water=True,signal=True,heater=False,mode=True,season="winter",zones=1,cool=False,off=0.):
    r=np.random.default_rng(seed); f=5; n=days*24*60//f; t=np.arange(n)*f/60
    base={"winter":0,"mild":7,"summer":20}[season]
    out=base+4*np.sin((t-9)*np.pi/12)+np.interp(t,np.arange(0,days*24+24,24),r.normal(0,2.5,days+1))
    UA=r.uniform(.1,.25); C=r.uniform(8,20); Mx=r.uniform(2,4); Mn=Mx*.3; flow=r.uniform(.9,1.6) # kW/K
    lflow=flow if pipe=="direct" else r.uniform(.7,1.8); HA=r.uniform(.35,.7) if emitter=="floor" else r.uniform(.15,.3)
    Vb=r.choice([100,200,300]); Vd=r.choice([180,250,300]); cb,cd=Vb*.001163,Vd*.001163
    Ti=21.;Tb=32.;Td=48.;mass=lp=26.; charge=run=False; ch=0; X={k:np.zeros(n) for k in ROLES}; E=np.zeros(n);D=np.zeros(n,bool);K=np.zeros(n,bool);H=np.zeros(n,bool)
    draws=set((np.arange(days)[:,None]*24+np.array([7,12,19,21])).ravel()*60//f)
    ps=pr=30.; dt=f/60
    for i in range(n):
        o=out[i]
        if dhw:
            Td-=dt*.0025*Vd/100*(Td-20)/3
            if i in draws: Td-=r.uniform(4,9)*200/Vd
            charge=True if Td<42 else False if Td>50 else charge
        heat=o<15; summer_cool=cool and o>21
        want=np.clip(UA*(21.3-o)*1.0+3*(21.1-Ti),0,None) if heat else 0.
        store=Tb if pipe!="direct" else mass
        setp=np.clip(24+want/HA*(1. if emitter=="floor" else 1.),22,55)
        if not charge:
            run=True if store<setp-2 and heat else False if (store>setp+2 or not heat) else run
        q=e=0.; duty=charge and dhw
        if duty: e=Mx*(1 if onoff else .85); cop=2.6; q=e*cop; ps=Td+q/flow*.6+3; pr=ps-q/flow
        elif summer_cool: e=Mx*.5; q=-e*3; pr=20-0.; ps=pr+q/flow; K[i]=1
        elif run: e=Mx if onoff else np.clip(want/3.5*1.2,Mn,Mx); q=e*3.5
        extra=3. if (heater and duty and Td<46) or (heater and heat and o<-4 and run) else 0.
        H[i]=extra>0
        if duty: Td+=dt*(q+extra)/cd
        fire=wood and (int(t[i])%24 in (18,19,20)) and pipe!="direct"
        emit=0.
        if pipe=="direct":
            if run and not duty: 
                mass+=dt*(q-HA*(mass-Ti))/ (3. if emitter=="floor" else .6); pr=mass-q/flow*.5; ps=pr+q/flow
                ls,lr=ps,pr
            else:
                mass+=dt*(-HA*(mass-Ti))/(3. if emitter=="floor" else .6)
                if duty: ls,lr=ps,pr
                elif summer_cool: ls,lr=ps,pr
                else: ls,lr=mass,mass; ps+= (mass-ps)*.1; pr+=(mass-pr)*.1
            emit=HA*(mass-Ti)
        else:
            Ls=min(setp,Tb) if pipe=="valve" else Tb
            emit=HA*max(Ls-Ti,0)*.9 if heat else 0.
            ls=Ls; lr=Ls-emit/lflow if heat else lr if i else 28.
            Tb+=dt*((q if run and not duty else 0)+(9 if fire else 0)+(extra if not duty else 0)-emit-.002*(Tb-20))/cb
            if run and not duty: pr=Tb-1; ps=pr+q/flow
            elif not duty and not summer_cool: ps+=(22-ps)*.03; pr+=(22-pr)*.03
            if fire: Tb=min(Tb,85)
        Ti+=dt*(emit+(q if summer_cool else 0)*.3+.3-UA*(Ti-o))/C
        lp+=(lr-lp)*.5
        E[i]=e+extra; D[i]=duty
        for k,v in zip(ROLES,(ps,pr,ls,lp,Tb,Td,Ti,o)): X[k][i]=v
    s=slice(None,None,15//f); g=lambda a:a[s]; o_=r.uniform(-1.5,1.5,8)*off
    c={k:np.round(g(X[k])+r.normal(0,.15,len(g(X[k])))+o_[j],1) for j,k in enumerate(ROLES)}
    if pipe=="direct": c.pop("buffer")
    if combi: c["hot_water"]=c["hot_water"]
    if not dhw: c.pop("hot_water")
    if not water: [c.pop(k) for k in ("pump_supply","pump_return","loop_supply","loop_return")]
    ent={k:"s."+k for k in c}
    return Evidence(c=c,entity=ent,kw=g(E) if power else None,hot_water=(g(D) if mode else None) if dhw else None,cooling=g(K) if mode and cool else None,
      heater=g(H) if signal else None,heater_metered=None,loop_apart={"direct":False,"buffer":True,"valve":True}[pipe],floor_heating=emitter=="floor",may_cool=cool,
      min_kw=Mn,max_kw=Mx,on_off=onoff,hot_water_min_c=42. if dhw else None)
def swap(e,a,b):
    if a not in e.c or b not in e.c: return None
    c=dict(e.c); c[a],c[b]=c[b],c[a]; return dc.replace(e,c=c)
def take(e,a,b): # slot a is given sensor b
    if a not in e.c or b not in e.c: return None
    c=dict(e.c); c[a]=c[b]; n=dict(e.entity); return dc.replace(e,c=c,entity=n)
WRONG={"supply/return swapped":lambda e:swap(e,"pump_supply","pump_return"),"in/out swapped":lambda e:swap(e,"indoor","outdoor"),
 "pump return as loop return":lambda e:take(e,"loop_return","pump_return"),"loop return as pump return":lambda e:take(e,"pump_return","loop_return"),
 "tanks swapped":lambda e:swap(e,"buffer","hot_water"),"hot water sensor outdoors":lambda e:take(e,"hot_water","outdoor"),
 "highest power at half":lambda e:dc.replace(e,max_kw=e.max_kw/2,min_kw=e.min_kw/2) if e.kw is not None else None,
 "same sensor twice":lambda e:dc.replace(e,entity={**e.entity,"loop_return":e.entity["pump_return"]}) if "loop_return" in e.c else None}
R=[("direct floor",{}),("direct radiators",dict(emitter="radiators")),("buffer, no valve, floor",dict(pipe="buffer")),("buffer, no valve, radiators",dict(pipe="buffer",emitter="radiators")),
 ("buffer and valve, floor",dict(pipe="valve")),("buffer and valve, radiators",dict(pipe="valve",emitter="radiators")),("no hot water",dict(pipe="valve",dhw=False)),
 ("on/off pump",dict(pipe="valve",onoff=True)),("wood furnace",dict(pipe="valve",wood=True)),("heater on the meter, signal",dict(pipe="valve",heater=True)),
 ("heater on the meter, no signal",dict(pipe="valve",heater=True,signal=False)),("no power sensor",dict(pipe="valve",power=False)),("no water sensors",dict(pipe="valve",water=False)),
 ("no pump mode",dict(pipe="valve",mode=False)),("cooling, mode known",dict(cool=True,season="summer")),("cooling, no mode",dict(cool=True,season="summer",mode=False)),
 ("summer",dict(pipe="valve",season="summer")),("mild",dict(pipe="valve",season="mild")),("first day",dict(pipe="valve",days=1)),("sensor offsets 1.5",dict(pipe="valve",off=1.))]
if __name__=="__main__":
    N=10
    for name,kw in R:
        es=[plant(s,**kw) for s in range(N)]; ok=[review(e) for e in es]
        fa=collections.Counter(f"{v.rule}:{'+'.join(v.roles)}" for vs in ok for v in vs if v.state==QUESTION)
        why=collections.Counter(v.why for vs in ok for v in vs if v.state==UNCHECKED)
        print(f"| {name} | false {sum(any(v.state==QUESTION for v in vs) for vs in ok)}/{N} {dict(fa) or ''} | "+"; ".join(
          f"{w} {sum(any(v.state==QUESTION for v in review(x)) for x in xs)}/{len(xs)}" for w,m in WRONG.items() if (xs:=[y for e in es if (y:=m(e)) is not None]))+f" | {', '.join(why)} |")
