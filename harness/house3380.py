"""#3380's house over four days: return set-point, 0.5 K hysteresis, feedback on. usage: house3380.py <tree> <out.json>
The controller is tests/plants.py _fb_sim's (speed integrates 0.9 Hz/min per K, starts at 0.5 K under, stops stop_k over). Mine: a plan of
96 steps a day with varied heating levels, pauses, two hot-water steps, one 'both' step, one heating-on-0-kW step when zero=True, weather
that moves the water, noise, a defrost, a one-pass meter zero and a daily restart through the real store functions. Every write is kept."""
import sys,json,asyncio,random,math; from pathlib import Path
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor
T=Path(sys.argv[1]).resolve(); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
PA=P._fb_pa; assert Path(PA.__file__).is_relative_to(T); T0=P._FB_T0
import heatpump_optimizer.arbiter_record as AR
HEAD=hasattr(AR.FeedbackRun,"placed")
def house(step=.1,cold=False,read=False,stop_k=.5,days=4,sensor=.1,zero=False,lift=.5,seed=3,fb=True):
    rng,cause=random.Random(seed),[]
    c=P._FbCoord(step=step,feedback=fb,lift=lift,ceiling=38. if cold else 32.)
    c._current_state.space_start_hysteresis_k=.5 if read else None
    lv=[1.0,1.3,1.6,2.2,.8] if cold else [.53,.53,.6,.8,0.]
    sp,dh=[],[]
    for i in range(days*96+8):
        q=i%96; s=lv[(i//(10 if cold else 12))%5]; d=0.
        if q in (20,21,70,71): s,d=0.,2.
        if q==72: d=1.
        sp.append(s); dh.append(d)
    r=c._optimization_result; r.timestamps=[T0+timedelta(minutes=15*i) for i in range(len(sp))]
    r.power_schedule,r.dhw_power_schedule,r.optimal_setpoints=sp,dh,[21.]*len(sp)
    if zero:
        real=PA._step_duty
        PA._step_duty=lambda *a: "space" if int((a[2]-T0).total_seconds()//900)%96 in (20,21) else real(*a)
    held=PA.state_for(c); held.loaded=True
    if HEAD:
        o,u=AR.FeedbackRun.placed,PA._unplanned_heat_c
        def placed(self,out,under,floor,level,gap,short,now):
            v=o(self,out,under,floor,level,gap,short,now)
            if v!=out: cause.append((now.isoformat()[5:16],"placed",out,v))
            return v
        def unpl(h,i,d,now,space,b,rec):
            v=u(h,i,d,now,space,b,rec)
            if v!=space: cause.append((now.isoformat()[5:16],"unplanned",space,v))
            return v
        AR.FeedbackRun.placed,PA._unplanned_heat_c=placed,unpl
    st=c.hass.states.get(P._FB_SET); base=30. if cold else 25.; ret,reg,hz,prog,off=base+.9,base+1,0.,0.,9.
    seen,w,kwh,starts,plan=0,[],0.,0,0.
    for m in range(days*1440):
        now0=T0+timedelta(minutes=m); i=m//15; dhw=dh[i]>0 and sp[i]==0 and not(zero and i%96 in(20,21))
        if m%1440==700:
            old=held; AR.STATES.pop(c,None); held=PA.state_for(c); held.written,held.dropped,held.loaded=dict(old.written),dict(old.dropped),True
            if hasattr(old,"low_stop"): held.low_stop=old.low_stop
        for at in [0]+([rng.randint(1,5)*10+3] if rng.random()<.34 else []):
            draw=P._fb_draw_kw(hz); c.power=0. if m%1440==300 and at==0 else round(draw*(1+rng.uniform(-.02,.02)),3)
            c.defrosting=cold and m%300 in range(100,106)
            c.hass.states.get(P._FB_RETURN).state=f"{math.floor((ret+rng.uniform(-.03,.03))/sensor+.5)*sensor:.2f}"
            asyncio.run(PA._arbitrate(c,held,c.arbiter_inputs(),"control",now0+timedelta(seconds=at)))
            for _d,_s,data in c.hass.services.calls[seen:]:
                if (data or {}).get("entity_id")==P._FB_SET:
                    v=float(data["value"]); reg=min(max(v,10.),50.); w.append((m,at,v,round(ret,2),sp[i],dh[i])); st.state=f"{reg:.1f}"
            c.hass.services.calls.clear(); seen=0
        for _ in range(6):
            dt=1/6
            if dhw: hz=60.; ret+=(44-ret)*dt/6
            else:
                if hz<=0:
                    off+=dt
                    if off>=3 and ret<=reg-.5+1e-9: hz,prog,starts=52.,3.,starts+1
                elif prog>0: prog-=dt
                elif ret>=reg+stop_k-1e-9: hz,off=0.,0.
                else: hz=min(max(hz+.9*(reg-ret)*dt,26.),90.)
                b=base+1.5*math.sin(m/1440*6.283)
                ret+=(b+3*P._fb_draw_kw(hz)-ret)*dt/(60 if ret<b+8 else 8); kwh+=P._fb_draw_kw(hz)*dt/60
        plan+=sp[i]/60
    return dict(writes=w,kwh=round(kwh,2),plan=round(plan,2),starts=starts,cause=cause[:4000])
CASES={f"step{s} {'cold' if c else 'mild'} hyst-{'read' if r else 'unread'}{z and ' zero'}":dict(step=s,cold=c,read=r,zero=bool(z)) for s in(.1,.5,1.) for c in(False,True) for r in(True,False) for z in(("","zero") if r is False else ("",))}
def f(k): return k,house(**CASES[k])
if __name__=="__main__":
    with ProcessPoolExecutor(2,max_tasks_per_child=1) as ex: json.dump(dict(ex.map(f,CASES)),open(sys.argv[2],"w"))
