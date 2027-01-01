"""Round 3, reviewer's own: the #3380 house for several days. usage: house3380.py <tree> <out.json>
Return set-point, 0.5 K start and stop hysteresis, option on, lift 0.5 K. Plan: heating blocks by a price shape, idle quarters, two hot-water
blocks a day (one starts on a single quarter). Same plant, same plan, same seconds in every tree; every set-point write is kept.
events: a restart, an unavailable set-point entity for 20 min, a meter at 0 kW for 1 min, all on day 2; on days 2 and 3 a new plan books hot water 8 minutes into two heating quarters (#5079)."""
import sys,json,math,asyncio,itertools
from datetime import timedelta
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
T=Path(sys.argv[1]).resolve(); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
PA=P._fb_pa; assert Path(PA.__file__).is_relative_to(T)
PUMPS={"3380 return 0.5/0.5":("return",.5,.5,.1,.5,.5),"reporting flow 2/5":("flow",2.,5.,1.,5.,.5),"flow 2/0.5":("flow",2.,.5,.1,2.5,.5),"flow 2/1":("flow",2.,1.,1.,2.5,.5)}
def go(pump,step,mild,read,events,days=3):
    unit,START,STOP,SENS,LIFT,LOW=PUMPS[pump]
    c=P._FbCoord(unit=unit,feedback=True,ceiling=40. if unit=="return" else 55.,plan_kw=.5,step=step,lift=LIFT)
    n=96*days+8; lo,hi=(.53,.9) if mild else (1.2,2.0)
    sp,dh=[],[]
    for i in range(n):
        q=i%96; h=q/4
        if 20<=q<26 or 70<=q<73 or q==50: sp.append(0.); dh.append(2.)      # hot water: 05:00-06:30, 17:30-18:15, one quarter 12:30
        elif (7<=h<9 or 17<=h<20) and mild or (17<=h<17.5): sp.append(0.); dh.append(0.)
        else: sp.append(hi if h<5 else lo); dh.append(0.)
    r=c._optimization_result; r.timestamps=[P._FB_T0+timedelta(minutes=15*i) for i in range(n)]
    r.power_schedule,r.dhw_power_schedule,r.optimal_setpoints=sp,dh,[21.]*n
    c._thermal_params.max_electrical_power=2.2; c._current_state.space_start_hysteresis_k=START if read else None
    st,held=c.hass.states.get(P._FB_SET),PA.state_for(c); st.attributes.update(min=15,max=60); held.loaded=True
    loss=.35 if mild else .65; flow=.9; ret=27. if mild else 31.; slab=ret-1; reg=ret; kw=integ=1.; ctl=ret+(3.9 if unit=="flow" else 0.); reg=ctl; on,off=True,0.; starts=0; seen=0; w=[]; e=0.; dhw=False
    for m in range(1440*days):
        if events and m==1440+600:
            sys.modules[type(held).__module__].STATES.pop(c,None); old,held=held,PA.state_for(c)
            held.written,held.dropped,held.loaded=dict(old.written),dict(old.dropped),True
            if hasattr(old,"low_stop"): held.low_stop=old.low_stop
        if events and m>1440 and m%1440 in (128,908): dh[m//15],sp[m//15]=2.,0.   # 10:08 and 23:08
        met=(kw if on else 0.) if not LAG or not m else met+((kw if on else 0.)-met)*(1-math.exp(-1/LAG)); c.power=0. if events and m==1440+700 else round(met,3)
        c.hass.states.get(P._FB_RETURN).state=f"{math.floor(ctl/SENS+.5)*SENS:.1f}"
        st.state="unavailable" if events and 1440+800<=m<1440+820 else f"{reg:.1f}"
        asyncio.run(PA._arbitrate(c,held,c.arbiter_inputs(),"control",P._FB_T0+timedelta(minutes=m,seconds=7)))
        for _d,_s,data in c.hass.services.calls[seen:]:
            if (data or {}).get("entity_id")==P._FB_SET:
                reg=min(max(float(data["value"]),15.),60.); w.append((m,reg,round(ctl,2),c.power))
        seen=len(c.hass.services.calls); dhw=dh[m//15]>0 and m%1440 not in range(128,135) and m%1440 not in range(908,915)
        for _ in range(12):
            dt=1/12
            if dhw: on,kw,q=True,2.,0.          # the compressor runs on for the tank
            else:
                ctl+=((ret+(4.5*kw/1.2 if unit=="flow" else 0.))-ctl)*min(1.,dt/1.5) if unit=="flow" else ret-ctl; err=reg-ctl
                if on:
                    if err<=-STOP: on,off,kw=False,0.,0.
                    else: integ=min(max(integ+.15*err*dt,.53),2.2); kw=min(max(integ+.25*err,.53),2.2)
                else:
                    off+=dt
                    if off>=3 and err>=START: on,starts,integ,kw=True,starts+1,1.,1.
                q=4.5*kw; e+=kw*dt/60
            ret+=(q-.9*(ret-slab))*dt/60/.25; slab+=(.9*(ret-slab)-loss*(slab-21.))*dt/60/3.
    return dict(writes=w,kwh=round(e,2),plan=round(sum(sp[:96*days])/4,2),starts=starts,low_stop=str(getattr(held,"low_stop",None)),hi=max(x[1] for x in w))
import os,json
LAG=float(os.environ.get('LAG','0'))
if LAG: PUMPS={k:v for k,v in PUMPS.items() if '/0.5' in k}
K=[(p,s,mi,rd,False) for p in PUMPS for s in(.5,1.) for mi in(True,False) for rd in(False,True)]
def f(k): return "|".join(map(str,k)),go(*k)
if __name__=="__main__":
    with ProcessPoolExecutor(int(os.environ.get("NP","2"))) as ex: json.dump(dict(ex.map(f,K)),open(sys.argv[2],"w"))
