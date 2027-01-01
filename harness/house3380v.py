"""Round 3, reviewer's own: the #3380 house for several days. Varied: the house loses a little more or less. usage: house3380v.py <tree> <out.json>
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
def go(step,mild,read,events,f=1.,days=3):
    c=P._FbCoord(unit="return",feedback=True,ceiling=40.,plan_kw=.5,step=step,lift=.5)
    n=96*days+8; lo,hi=(.53,.9) if mild else (1.2,2.0)
    sp,dh=[],[]
    for i in range(n):
        q=i%96; h=q/4
        if 20<=q<26 or 70<=q<73 or q==50: sp.append(0.); dh.append(2.)      # hot water: 05:00-06:30, 17:30-18:15, one quarter 12:30
        elif (7<=h<9 or 17<=h<20) and mild or (17<=h<17.5): sp.append(0.); dh.append(0.)
        else: sp.append(hi if h<5 else lo); dh.append(0.)
    r=c._optimization_result; r.timestamps=[P._FB_T0+timedelta(minutes=15*i) for i in range(n)]
    r.power_schedule,r.dhw_power_schedule,r.optimal_setpoints=sp,dh,[21.]*n
    c._thermal_params.max_electrical_power=2.2; c._current_state.space_start_hysteresis_k=.5 if read else None
    st,held=c.hass.states.get(P._FB_SET),PA.state_for(c); st.attributes.update(min=15,max=60); held.loaded=True
    loss=f*(.35 if mild else .65); flow=.9; ret=27. if mild else 31.; slab=ret-1; reg=ret; kw=integ=1.; on,off=True,0.; starts=0; ed=[0.]*days; sd=[0]*days; td=[0.]*days; seen=0; w=[]; e=0.; dhw=False
    for m in range(1440*days):
        if events and m==1440+600:
            sys.modules[type(held).__module__].STATES.pop(c,None); old,held=held,PA.state_for(c)
            held.written,held.dropped,held.loaded=dict(old.written),dict(old.dropped),True
            if hasattr(old,"low_stop"): held.low_stop=old.low_stop
        if events and m>1440 and m%1440 in (128,908): dh[m//15],sp[m//15]=2.,0.   # 10:08 and 23:08
        c.power=0. if events and m==1440+700 else round(kw if on else 0.,3)
        c.hass.states.get(P._FB_RETURN).state=f"{round(ret,1):.1f}"
        st.state="unavailable" if events and 1440+800<=m<1440+820 else f"{reg:.1f}"
        asyncio.run(PA._arbitrate(c,held,c.arbiter_inputs(),"control",P._FB_T0+timedelta(minutes=m,seconds=7)))
        for _d,_s,data in c.hass.services.calls[seen:]:
            if (data or {}).get("entity_id")==P._FB_SET:
                reg=min(max(float(data["value"]),15.),60.); td[m//1440]=max(td[m//1440],reg); w.append((m,reg,round(ret,2),c.power))
        seen=len(c.hass.services.calls); dhw=dh[m//15]>0 and m%1440 not in range(128,135) and m%1440 not in range(908,915)
        for _ in range(12):
            dt=1/12
            if dhw: on,kw,q=True,2.,0.          # the compressor runs on for the tank
            else:
                err=reg-ret
                if on:
                    if err<=-.5: on,off,kw=False,0.,0.
                    else: integ=min(max(integ+.15*err*dt,.53),2.2); kw=min(max(integ+.25*err,.53),2.2)
                else:
                    off+=dt
                    if off>=3 and err>=.5: on,starts,integ,kw=True,starts+1,1.,1.; sd[m//1440]+=1
                q=4.5*kw; e+=kw*dt/60; ed[m//1440]+=kw*dt/60
            ret+=(q-.9*(ret-slab))*dt/60/.25; slab+=(.9*(ret-slab)-loss*(slab-21.))*dt/60/3.
    return dict(ed=[round(x,1) for x in ed],sd=sd,td=td,writes=w,kwh=round(e,2),plan=round(sum(sp[:96*days])/4,2),starts=starts,low_stop=str(getattr(held,"low_stop",None)),hi=max(x[1] for x in w))
K=[(s,mi,False,False,f) for s in(.5,1.) for mi in(True,) for f in(.94,.97,1.,1.03,1.06)]
def f(k): return "|".join(map(str,k)),go(*k)
if __name__=="__main__":
    with ProcessPoolExecutor(6) as ex: json.dump(dict(ex.map(f,K)),open(sys.argv[2],"w"))
