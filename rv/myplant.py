"""The reviewer's plant, by the minute, sharing no line with the product's physics or the builder's plant: each room has air, a wall mass the
plan does not know, and a slab or a radiator; each thermostat head lags 20 minutes; the emitters, losses and the pump's COP are off the plan's figures.
The product plans (half-hours, 24 h, every 6 h) and this house lives it: the run's heat with its ceilings against the first plan's heat with open heads.
Per room: the lowest air, K h under the minimum and under the wanted temperature."""
import os, sys, pathlib
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from dataclasses import replace
from datetime import timedelta
from multiprocessing import Pool
import room_plant as rp
from heatpump_optimizer import room_alloc as ra, zone_physics as zp
from heatpump_optimizer.emitters import nzone_start_uas
from heatpump_optimizer.thermal_model import WeatherSeries
from heatpump_optimizer.zone_groups import with_zone_temperatures, zone_arrays
H={"cool room":dict(wants=(21.,17.5,21.)),"sun in a cool room":dict(wants=(21.,16.,21.),sun=(.3,4.,.3)),"sunny slab":dict(wants=(21.,21.,21.),sun=(4.,.3,.3),slabs=(0,)),
   "slabs, cool room":dict(wants=(21.,17.5,21.),slabs=(0,1)),"small emitter":dict(wants=(21.,21.,21.),emitter=(.4,1.,1.),sun=(.5,3.,.5)),"weak pump":dict(wants=(21.,18.,21.),sun=(.3,3.,.3),max_electrical_power=1.2)}
clock=np.arange(48)/2
def sky(day,kind):
    out=-3+3*np.sin((clock-9)*np.pi/12); sun=np.clip(np.sin((clock-8)*np.pi/8),0,None)*((clock>8)&(clock<16))*350
    if kind=="cold spell": out=out-[0,6,14,16][day]; sun=sun*[1,.6,.1,0][day]
    if kind=="sun then frost": out=out+[6,6,-8,-10][day]; sun=sun*[1,1,0,0][day]
    return out,sun
price=1+.8*((clock>6)&(clock<10)|(clock>16)&(clock<20))-.4*(clock<5)
def lived(house,kind,law,wrong):
    ra.MARGIN=.01 if law else np.inf
    opt,inp=rp.chosen(hours=24.,**H[house]); p=opt.model.params; z=zone_arrays(p.zones); K=len(z.c_air); want=np.array(H[house]["wants"])
    ke,kl=wrong; ua=np.array(nzone_start_uas(p))*ke; adj=z.conductance
    start=inp.start_time.replace(hour=0); air=want.copy(); wall=want-.5; slab=np.where(z.is_slab,want+4,want); head=air.copy()
    last=None; taken=0; lows=np.full(K,99.); under=np.zeros(K); short=np.zeros(K); bill=0.
    for r in range(16):
        day,q=divmod(r,4); s0=q*12
        o1,s1=sky(day,kind); o2,s2=sky(min(day+1,3),kind)
        out=np.concatenate([o1[s0:],o2[:s0]]); sun=np.concatenate([s1[s0:],s2[:s0]])
        i=replace(inp,start_time=start+timedelta(hours=6*r),state=replace(with_zone_temperatures(p,inp.state,air,slab),outdoor_temperature=float(out[0])),
                  forecast=replace(inp.forecast,prices=np.roll(price,-s0),outdoor_temps=out,solar_radiation=sun))
        live=np.asarray(opt.optimize(inputs=i).power_schedule)
        plan=ra.plan_rooms(opt,i,ra.Ask(live,None,(ra.Thermostat(None),)*K,last)); last=plan; taken+=plan.ceilings is not None
        loss=np.asarray(zp._horizon(opt.model,z,WeatherSeries(outdoor_temps=out,solar_radiation=sun),48,None).loss)*kl
        for m in range(360):
            st=m//30; dt=1/60; cap=np.full(K,99.) if plan.ceilings is None else plan.ceilings[st]
            head+=(air-head)/20; u=ua*np.clip(cap-head+.5,0,1)
            node=np.where(z.is_slab,slab,air); U=u.sum(); el=plan.heat[st]
            w=(p.flow_heat_c if U<1e-6 else 35.)
            for _ in range(4): cop=np.clip(.42*(w+275)/max(w+6-out[st],10),1,6.5); w=p.flow_heat_c if U<1e-6 else min((el*cop+u@node)/U,p.flow_heat_c)
            give=u*(w-node) if el>0 and U>1e-6 else np.zeros(K)
            bill+=price[(s0+st)%48]*give.sum()/cop*dt
            up=np.where(z.is_slab,z.k_slab*(slab-air),give); slab=np.where(z.is_slab,slab+dt*(give-up)/np.maximum(z.c_slab,1e-9),air)
            g=opt.model.compute_solar_gain(float(sun[st]))*z.solar_share/z.solar_share.sum() if z.solar_share.sum() else 0
            hw=.15; flux=hw*(wall-air)
            air=air+dt*(up+g+flux-loss[st]*(air-out[st])+adj@air-adj.sum(1)*air)/(z.c_air*.8); wall=wall-dt*flux/(z.c_air*.5)
            hr=(s0/2+m/60)%24; t=want-np.where((hr<6)|(hr>=22),1.,0.)
            lows=np.minimum(lows,air); under+=dt*np.maximum(want-2-air,0); short+=dt*np.maximum(t-air,0)
    return lows,under,short,bill,taken
def cell(c): return c,lived(*c[:2],False,c[2]),lived(*c[:2],True,c[2])
if __name__=="__main__":
    cs=[(h,k,w) for h in H for k in ("cold spell","sun then frost") for w in (((1.,1.),) if len(sys.argv)<3 else ((.8,1.15),))]
    with Pool(4) as q:
        for (h,k,w),a,b in q.imap(cell,cs):
            f=lambda v:np.round(v,1).tolist()
            print(f"{h:19s}{k:15s} taken {b[4]:2d}/16 | lowest {f(a[0])} -> {f(b[0])} | K h under minimum {f(a[1])} -> {f(b[1])} | under wanted {f(a[2])} -> {f(b[2])} | bill {a[3]:.1f} -> {b[3]:.1f}",flush=True)
