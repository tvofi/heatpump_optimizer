"""Round 4, attacks on the held-value rule. usage: attack.py <tree> <out.json> [procs]; judge with attack_judge.py <base.json> <head.json>
The pump and its water are tests/plants.py _sc_loop's equations, written out here so every tree gets one plant; mine are the meter (noise, lag,
slow update, steps), a plan and a load that change with the hour, an outside stop, and a restart through the real save and load of the record."""
import sys,json,asyncio,math,random,itertools; from pathlib import Path
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor
T=Path(sys.argv[1]).resolve(); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
PA=P._fb_pa; assert Path(PA.__file__).is_relative_to(T); T0=P._FB_T0
import heatpump_optimizer.arbiter_record as AR
PERSIST=AR.persist_record
class Store:
    bounded=()
    def __init__(s,d=None): s.d=d
    async def async_save(s,data): s.d=json.loads(json.dumps(data))
    async def async_load(s): return s.d
def run(step=1.,sensor=.1,stop_k=2.,start_k=2.,hyst=False,plan=.5,load=4.,low=.5,pmin=None,top=4.,hours=4.,noise=0.,lag=0.,every=0,res=0.,kill=None,reboot=(),supply=45.,kw=1.,k=2.5,cap=1.,bias=0.,seed=5,dark=(),path=None):
    """plan and load: a number or [(from hour, value), ...]."""
    at=lambda v,h: v if not isinstance(v,(list,tuple)) else [x for t,x in v if t<=h][-1]
    pmin=low if pmin is None else pmin; rng=random.Random(seed); n=int(hours*4)+8
    c=P._FbCoord(unit="flow",feedback=True,ceiling=55.,plan_kw=.5,step=step,lift=start_k+.5); c._current_state.space_start_hysteresis_k=start_k if hyst else None
    r=c._optimization_result; r.timestamps=[T0+timedelta(minutes=15*i) for i in range(n)]; r.power_schedule=[at(plan,i/4) for i in range(n)]
    r.dhw_power_schedule,r.optimal_setpoints=[0.]*n,[21.]*n
    c._thermal_model.params.min_electrical_power=c._thermal_params.min_electrical_power=low; c._thermal_params.max_electrical_power=top
    st,held=c.hass.states.get(P._FB_SET),PA.state_for(c); st.attributes.update(min=20,max=60); held.loaded=True
    disk=Store()
    async def keep(h,store,owner): await PERSIST(h,disk,type("O",(),{})())
    AR.persist_record=keep
    PW=type(st)('0',unit='kW'); c.hass.states.set('sensor.fb_power',PW)
    water,sup,reg,on,off,prog=supply-k*kw,supply,supply,True,9.,0.; meter,shown,rows,when,writes,nlow=kw,kw,[],[],0,0
    for m in range(int(hours*60)):
        if m==kill: on,off,kw=False,0.,0.
        if m in reboot:
            AR.STATES.pop(c,None); held=PA.state_for(c); asyncio.run(AR.load_record(held,lambda:disk,c.hass)); held.loaded=True
        used=0.; passes=[0]+([rng.randint(5,55)] if rng.random()<.34 else [])
        for s in range(0,60,10):
            for t in(p for p in passes if s<=p<s+10):
                true=kw if on else 0.
                if not every or m%every==0: PW.last_reported=PW.last_updated=T0+timedelta(minutes=m,seconds=t)
                if not every or m%every==0: shown=max(0.,meter+(rng.gauss(0,noise) if noise and true else 0.))
                shown=0. if m in dark else shown if not (dark and m==dark[-1]+1) else meter
                c.power=round(shown if not res else round(shown/res)*res,3)
                c.hass.states.get(P._FB_RETURN).state=f"{math.floor(sup/sensor+.5)*sensor:.2f}"; st.state=f"{reg:.1f}"
                asyncio.run(PA._arbitrate(c,held,c.arbiter_inputs(),"control",T0+timedelta(minutes=m,seconds=t)))
                for _d,_s,data in c.hass.services.calls:
                    if (data or {}).get("entity_id")==P._FB_SET: reg=min(max(float(data["value"]),20.),60.); writes+=1
                c.hass.services.calls.clear()
            dt=1/6
            if not on:
                off+=dt
                if off>=3 and sup-bias<=reg-start_k: on,prog,kw=True,3.,max(1.5,pmin); when.append(m)
            elif prog>0: prog-=dt
            elif sup-bias>=reg+stop_k: on,off,kw=False,0.,0.
            else: kw=min(max(kw+.4*(reg-sup+bias)*dt,pmin),top)
            true=kw if on else 0.; meter=true if not lag else meter+(true-meter)*min(1,dt/lag)
            used+=kw*dt; water+=(4*kw-at(load,m/60))*dt/60/cap; sup+=(water+k*kw-sup)*min(1,dt/2)
        rows.append((used,reg,sup))
        if path is not None: path.append(reg)
    e=[sum(x[0] for x in rows[i*60:i*60+60])/60 for i in range(int(hours))]
    return dict(kwh=round(sum(e),2),starts=len(when),hour=max([sum(a<=w<a+60 for w in when) for a in when] or [0]),top=max(x[1] for x in rows),writes=writes,by_hour=[round(x,2) for x in e],planned=round(sum(r.power_schedule[:int(hours*4)])/4,2),low_water=round(min(x[2] for x in rows),1),starts_at=when[:60],low_stop=str(getattr(held,"low_stop",None)))
V={}
S=(.5,1.,2.)
for s,o,h,ld in itertools.product(S,((2.,2.),(1.,1.),(2.,.5),(4.,4.),(3.,1.)),(True,False),(3.,6.)):
    k=dict(step=s,start_k=o[0],stop_k=o[1],hyst=h,load=ld); tag=f"step{s} start{o[0]} stop{o[1]} {'read' if h else 'unread'} load{ld}"
    for d in(.45,.5,.55): V[f"hover +{d} {tag}"]=dict(k,low=.5+d,pmin=.5+d,plan=.5) if False else dict(k,low=.5,pmin=.5+d)   # the pump cannot go under plan + d, the optimizer does not know
    V[f"steady {tag}"]=dict(k)
    V[f"noise .15 {tag}"]=dict(k,noise=.15); V[f"noise .4 {tag}"]=dict(k,noise=.4)
    V[f"lag 5 min {tag}"]=dict(k,lag=5.); V[f"every 5 min {tag}"]=dict(k,every=5); V[f"lag 10, res .5 {tag}"]=dict(k,lag=10.,res=.5)
    V[f"plan 0/.5 {tag}"]=dict(k,plan=[(i/2,(0.,.5)[i%2]) for i in range(12)]); V[f"plan .5/1.2 {tag}"]=dict(k,plan=[(i/4,(.5,1.2)[i%2]) for i in range(20)])
for s,o,h in itertools.product(S,((.5,.5),(1.,1.),(2.,.5),(3.,1.),(2.,2.)),(True,False)):
    k=dict(step=s,start_k=o[0],stop_k=o[1],hyst=h,hours=27.,load=[(0,4.),(6,9.),(14,3.)],plan=[(0,.5),(6,2.),(14,.5)]); tag=f"step{s} start{o[0]} stop{o[1]} {'read' if h else 'unread'}"
    V[f"day, cold at 6 h {tag}"]=k; V[f"day, outside stop {tag}"]=dict(k,kill=20); V[f"day, restarts {tag}"]=dict(k,kill=20,reboot=(28,90,600,1380))
    V[f"day, flat plan, restarts {tag}"]=dict(k,load=4.,plan=.5,reboot=(90,600,1380))
def f(k): return k,run(**V[k])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 6) as ex: json.dump(dict(ex.map(f,V,chunksize=2)),open(sys.argv[2],"w"))
