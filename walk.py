"""Reviewer's harness, the row that moves: houses of zone groups without a valve and without a buffer reading, walked whole days in closed loop.
The tree is the cwd. arm = base: the tank stands at 40 at the first solve; head: what the tree's own stand_in says. Afterwards each solve takes the
tank from the plan before, as the coordinator does (open_loop_plan_value). Plant: the tree's model with 15 % more loss and its own weather noise, the same in both arms."""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eq; from eq import *
from datetime import timedelta
from types import SimpleNamespace
from heatpump_optimizer import tank_memory as tm, entry_config as ec
from heatpump_optimizer.zone_solver import zone_comforts
import heatpump_optimizer.thermal_model as th
HS={
 "g2 direct/slab 500":(dict(buffer_tank_volume=500.0),G("direct","slab"),{}),
 "g2 direct/slab 35":(dict(buffer_tank_volume=35.0),G("direct","slab"),{}),
 "g2 slab/slab 1000":(dict(buffer_tank_volume=1000.0),G("slab","slab"),{}),
 "g2 direct/direct 300":(dict(buffer_tank_volume=300.0),G("direct","direct"),{}),
 "g3 mixed none 300":(dict(buffer_tank_volume=300.0),G("slab","direct","none"),{}),
 "g4 slabs 200":(dict(buffer_tank_volume=200.0),G("slab","slab","slab","slab"),{}),
 "g3 dhw 300":(dict(buffer_tank_volume=300.0,dhw_enabled=True),G("direct","slab","direct"),{}),
 "g2 mild 500":(dict(buffer_tank_volume=500.0),G("direct","slab"),{"warm":9.0}),
 "g2 cold 500":(dict(buffer_tank_volume=500.0),G("direct","slab"),{"warm":-16.0}),
 "g2 spiky 500":(dict(buffer_tank_volume=500.0),G("slab","direct"),{"price":"spike"}),
 "g2 neg 500":(dict(buffer_tank_volume=500.0),G("slab","direct"),{"price":"neg"}),
 "g2 wood-free combi 400":(dict(buffer_tank_volume=400.0,dhw_enabled=True),G("direct","slab"),{"combi":True}),
}
DAYS=2; HZ=48; RE=6  # 24 h horizon at 30 min, a new plan each 3 h
def series(w,n):
    r=np.random.default_rng(11); hr=np.arange(n)*DT%24
    out=w.get("warm",-2.0)+4*np.cos((hr-15)*np.pi/12)
    pr=1+1.4*np.exp(-((hr-8)/1.5)**2)+1.8*np.exp(-((hr-18.5)/2)**2)-.45*(hr<5)
    if w.get("price")=="spike": pr=pr+25*(hr==17)
    if w.get("price")=="neg": pr=pr-1.3
    sun=np.maximum(0,200*np.cos((hr-12.5)*np.pi/8))*(abs(hr-12.5)<4)
    return hr,out,out+r.normal(0,1.0,n),pr,sun
def run(name,arm,shift=0.0):
    cfg,g,w=HS[name]; d=dict(cfg=cfg,p=dict(one_store=True,dhw_effectiveness=.85) if w.get("combi") else {},g=g,w={},s={},o={})
    p=eq.params(d); oc=om.OptimizationConfig(time_step_minutes=30.0); oc=replace(oc,zones=zone_comforts(p.zone_groups))
    o=om.HeatPumpOptimizer(ThermalModel(p),oc); plant=ThermalModel(replace(p,heat_loss_coefficient=p.heat_loss_coefficient*1.15))
    K=len(g); n=DAYS*48; hr,fc,true,pr,sun=series(w,n+HZ); t0=datetime(2026,1,16,0,tzinfo=timezone.utc)
    got=tm.TankMemory.stand_in(SimpleNamespace(records={}),p,ec.EntryConfig.from_mapping({}),t0)("buffer")[0]
    tank=40.0 if arm=="base40" else 20.0 if arm=="20" else (40.0 if got is None else got)
    s=ThermalState(room_temperature=20.5+shift,outdoor_temperature=float(fc[0]),buffer_tank_temperature=tank,dhw_temperature=50.0,
       zone_temperatures=tuple(20.5+shift for _ in g),zone_slab_temperatures=tuple(22.5+shift for _ in g),slab_temperature=22.5+shift,upper_floor_temperature=20.5+shift,lower_floor_temperature=20.5+shift)
    bill=cold=warm=0.0; starts=0; on=False; plan=None; kwh=0.0; worst=0.0; seen=[]
    lo=np.array([oc.get_temp_bounds(h,t0+timedelta(hours=i*DT))[0] for i,h in enumerate(hr[:n])]); tg=np.array([oc.get_comfort_temp(h,t0+timedelta(hours=i*DT)) for i,h in enumerate(hr[:n])])
    emit=np.array([x.emitter_share>0 for x in g]); under=0.0
    for i in range(n):
        if i%RE==0:
            if plan is not None:
                v=plan.buffer_temp_trajectory; s=replace(s,buffer_tank_temperature=float(v[i-at]) if v else tank)
            sl=slice(i,i+HZ); plan=o.optimize(inputs=solve_inputs(initial_state=s,prices=pr[sl],outdoor_temps=fc[sl],solar_radiation=sun[sl],start_time=t0+timedelta(hours=i*DT))); at=i; seen.append(round(s.buffer_tank_temperature,2))
        q=float(plan.power_schedule[i-at]); dq=float(plan.dhw_power_schedule[i-at]) if p.dhw_enabled and len(plan.dhw_power_schedule or []) else 0.0
        now=q+dq>.05; starts+=now and not on; on=now; bill+=pr[i]*(q+dq)*DT; kwh+=(q+dq)*DT
        tk=s.buffer_tank_temperature
        s=plant.simulate_step(s,q,float(true[i]),0.0,0.0,float(sun[i]),DT,hour_of_day=float(hr[i]))
        if p.dhw_enabled: s=replace(s,dhw_temperature=float(plan.dhw_temp_trajectory[i-at+1]))
        a=np.array(s.zone_temperatures)[emit]; gap=np.maximum(0,lo[i]-a).max(); cold+=gap*DT; worst=max(worst,gap); under+=float(np.abs(a-tg[i]).mean())*DT
    stored=sum(x.thermal_mass_kwh_per_k*t+x.slab_mass_kwh_per_k*b for x,t,b in zip(g,s.zone_temperatures,s.zone_slab_temperatures))
    return dict(house=name,arm=arm,bill=round(bill,4),kwh=round(kwh,3),cold_Kh=round(cold,4),worst_K=round(worst,3),off_target_Kh=round(under,3),starts=int(starts),end_store_kwh=round(stored,3),tank=seen[:3]+seen[-1:])
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    jobs=[(n,a,s) for n in HS for a,s in (("tree",0.0),)+(( ("tree",0.01),) if len(sys.argv)>1 else ())]
    with ProcessPoolExecutor(int(os.environ.get("J","2"))) as ex:
        for r in ex.map(run,*zip(*jobs)): print(json.dumps(r),flush=True)
