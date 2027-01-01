"""Round 2: a hot-water step before the heating step, compressor running across the change. usage: after_dhw.py <tree>
The builder's own plant constants (tests/plants.py _sc_loop: 2.5 K/kW, COP 4, 0.4 kW per min and K), through the whole arbiter
pass (_arbitrate). Minutes 0-14 are planned hot water, then 0.5 kW heating. The pump heats the tank until the arbiter leaves the
duty, then the same compressor run goes on into the heating circuit; the supply falls from `hot` to the circuit's own."""
import sys, asyncio, math
from pathlib import Path
from datetime import timedelta
T=Path(sys.argv[1]).resolve(); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
PA=P._fb_pa; assert Path(PA.__file__).is_relative_to(T)
def go(step=1.,stop_k=2.,start_k=2.,circ=34.,hot=50.,kw0=2.,first="dhw",minutes=75,plan=.5,sensor=None,show=False,load=4.):
    c=P._FbCoord(unit="flow",feedback=True,ceiling=55.,plan_kw=plan,step=step,lift=start_k+.5)
    r=c._optimization_result
    r.power_schedule=[0. if first else plan]+[plan]*23
    r.dhw_power_schedule=[2. if first=="dhw" else 0.]+[0.]*23
    c._thermal_model.params.min_electrical_power=c._thermal_params.min_electrical_power=.53
    c._thermal_params.max_electrical_power=4.
    st,held=c.hass.states.get(P._FB_SET),PA.state_for(c); st.attributes.update(min=20,max=60); held.loaded=True
    sensor=sensor or max(step,.1); water=circ-2.5*kw0; sup=hot if first=="dhw" else circ
    reg,on,off,prog,kw,starts,seen,log,e,stops=35.,True,9.,0.,kw0,0,0,[],0.,0
    for m in range(minutes):
        dhw=first=="dhw" and m<15
        c.power=round(kw if on else 0.,3)
        c.hass.states.get(P._FB_RETURN).state=f"{math.floor(sup/sensor+.5)*sensor:.2f}"; st.state=f"{reg:.1f}"
        asyncio.run(PA._arbitrate(c,held,c.arbiter_inputs(),"control",P._FB_T0+timedelta(minutes=m,seconds=5)))
        for _d,_s,data in c.hass.services.calls[seen:]:
            if (data or {}).get("entity_id")==P._FB_SET: reg=min(max(float(data["value"]),20.),60.)
        seen=len(c.hass.services.calls); log.append((m,round(sup,1),c.power,reg))
        for _ in range(6):
            dt=1/6
            if dhw: sup+=(hot-sup)*dt/2; continue   # the tank's own thermostat rules the pump
            if not on:
                off+=dt
                if off>=3 and sup<=reg-start_k: on,prog,kw,starts=True,3.,1.5,starts+1
            elif prog>0: prog-=dt
            elif sup>=reg+stop_k: on,off,kw,stops=False,0.,0.,stops+1
            else: kw=min(max(kw+.4*(reg-sup)*dt,.53),4.)
            e+=kw*dt/60; water+=(4*kw-load)*dt/60; sup+=(water+2.5*kw-sup)*min(1,dt/2)
    return dict(stops=stops,starts=starts,kwh=round(e,2),after=[x[1:] for x in log[13:24]],setmax=max(x[3] for x in log[16:]))
if __name__=="__main__":
    for st in (.1,.5,1.,2.):
        for sk in (2.,4.,8.):
            for first in ("dhw",None):
                g=go(step=st,stop_k=sk,first=first); a=g.pop("after"); print(T.name,f"step={st} stop_k={sk} before={first}",g)
                if sk==2. and first: print("    (supply, kW, set-point) from minute 13:",a)
