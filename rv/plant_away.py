"""The reviewer's plant of rv/myplant.py (same house, same minute steps) with the house away from the start and the person back at hour 25,
one hour after a room run. House: rooms on the house's own comfort figures. From the return to the next run (hour 30) the pump follows a live plan
made at the return with the home figures, and the ceilings of the run at hour 24 still stand. Arms: ceilings never taken (open), and the head's.
argv: repo, arm (open|law)"""
import os, sys, pathlib
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
R=pathlib.Path(sys.argv[1]); ARM=sys.argv[2]; sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from dataclasses import replace
from datetime import timedelta
from multiprocessing import Pool
import room_plant as rp
from heatpump_optimizer import room_alloc as ra, zone_physics as zp, away
from heatpump_optimizer.emitters import nzone_start_uas
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
from heatpump_optimizer.zone_groups import with_zone_temperatures, zone_arrays
from heatpump_optimizer.zone_solver import zone_comforts
H={"sunny slab":(dict(wants=(21.,21.,21.),sun=(4.,.3,.3),slabs=(0,)),(0,1,2)),"sunny room":(dict(wants=(21.,21.,21.),sun=(.3,8.,.3)),(0,1,2)),
   "slabs, cool room":(dict(wants=(21.,17.5,21.),slabs=(0,1)),(0,2))}
clock=np.arange(48)/2
price=1+.8*((clock>6)&(clock<10)|(clock>16)&(clock<20))-.4*(clock<5)
def sky(day):
    out=3+3*np.sin((clock-9)*np.pi/12); sun=np.clip(np.sin((clock-8)*np.pi/8),0,None)*((clock>8)&(clock<16))*350
    return (out,sun) if day==0 else (out-4,sun*.8)
BACK=25
def lived(house,known):
    if ARM=="open": ra.MARGIN=np.inf
    kw,bare=H[house]; opt,inp=rp.chosen(hours=24.,**kw); p=opt.model.params; off=dict.fromkeys(("comfort_day_c","comfort_night_c","comfort_min_c","comfort_max_c"))
    g=tuple(replace(x,**off) if k in bare else x for k,x in enumerate(p.zone_groups)); p=replace(p,zone_groups=g)
    home=replace(opt.config,target_temp=21.,comfort_temp_day=21.,comfort_temp_night=20.,min_temp=19.,max_temp=23.,zones=zone_comforts(g))
    z=zone_arrays(p.zones); K=len(z.c_air); want=np.array(kw["wants"]); start=inp.start_time.replace(hour=0)
    def solver(t):
        if t>=BACK: s=None
        else: s=away.AwayState(active=True,target_temperature=16.,setback_temperature=16.,**(dict(return_time=start+timedelta(hours=BACK),hours_until_return=float(BACK-t)) if known else {}))
        return HeatPumpOptimizer(ThermalModel(p),replace(home,**away.solve_bands(home,p,s)[0]))
    ua=np.array(nzone_start_uas(p)); adj=z.conductance; air=np.full(K,17.); wall=air-.3; slab=np.where(z.is_slab,20.,air); head=air.copy()
    last=None; taken=[]; low=[]; under=np.zeros(K); at=[]
    for t,to in ((0,6),(6,12),(12,18),(18,24),(24,25),(25,30),(30,36),(36,42)):
        day,s0=divmod(2*t,48); o1,s1=sky(min(day,1)); o2,s2=sky(1)
        out=np.concatenate([o1[s0:],o2[:s0]]); sun=np.concatenate([s1[s0:],s2[:s0]]); o=solver(t)
        i=replace(inp,start_time=start+timedelta(hours=t),state=replace(with_zone_temperatures(p,inp.state,air,slab),outdoor_temperature=float(out[0])),
                  forecast=replace(inp.forecast,prices=np.roll(price,-s0),outdoor_temps=out,solar_radiation=sun))
        live=np.asarray(o.optimize(inputs=i).power_schedule)
        if t==BACK: heat,cap=live,(None if last.ceilings is None else last.ceilings[2:])
        else:
            last=ra.plan_rooms(o,i,ra.Ask(live,None,(ra.Thermostat(None),)*K,last)); heat,cap=last.heat,last.ceilings
            taken.append(cap is not None); low.append(None if cap is None else float(np.round(cap.min(),1)))
        loss=np.asarray(zp._horizon(o.model,z,WeatherSeries(outdoor_temps=out,solar_radiation=sun),48,None).loss)
        for m in range((to-t)*60):
            st=m//30; dt=1/60; c=np.full(K,99.) if cap is None else cap[st]
            head+=(air-head)/20; u=ua*np.clip(c-head+.5,0,1); node=np.where(z.is_slab,slab,air); U=u.sum(); el=heat[st]; w=p.flow_heat_c if U<1e-6 else 35.
            for _ in range(4): cop=np.clip(.42*(w+275)/max(w+6-out[st],10),1,6.5); w=p.flow_heat_c if U<1e-6 else min((el*cop+u@node)/U,p.flow_heat_c)
            give=u*(w-node) if el>0 and U>1e-6 else np.zeros(K)
            up=np.where(z.is_slab,z.k_slab*(slab-air),give); slab=np.where(z.is_slab,slab+dt*(give-up)/np.maximum(z.c_slab,1e-9),air)
            gain=o.model.compute_solar_gain(float(sun[st]))*z.solar_share/z.solar_share.sum(); flux=.15*(wall-air)
            air=air+dt*(up+gain+flux-loss[st]*(air-out[st])+adj@air-adj.sum(1)*air)/(z.c_air*.8); wall=wall-dt*flux/(z.c_air*.5)
            if t>=BACK: under+=dt*np.maximum(want-2-air,0)
        if to in (25,30,36,42): at.append(np.round(air,1).tolist())
    return "".join("x" if q else "." for q in taken),low,at,np.round(under,1).tolist()
def cell(c): return c,lived(*c)
if __name__=="__main__":
    with Pool(2) as q:
        for c,r in q.imap(cell,[(h,k) for h in H for k in (False,True)]):
            print(f"{c[0]:17s} return {'known  ' if c[1] else 'unknown'} taken by run {r[0]} lowest ceiling {r[1]} | rooms at 25, 30, 36, 42 h {r[2]} | K h under minimum since the return {r[3]}",flush=True)
