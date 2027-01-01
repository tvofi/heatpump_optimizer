import harness, random, hashlib, math, json
import numpy as np
from types import SimpleNamespace as NS
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import thermal_model as tm, open_meteo as om, plan_slots, whatif, comfort_learning as cl, pv_forecast as pf, scenario_offer as so, topology
from heatpump_optimizer.sensor import SensorGapAdvisorSensor
R=random.Random(9); H=hashlib.sha256()
def f(x): H.update(repr(x).encode()); return x
for v in (0,0.0,-0.0,.5,.3,.50001,-.1,float("nan"),"0","x",None,True):
    f(tm._partload_derate(v)+0.0); f(float(tm.ThermalParameters(cop_partload_derate=v,min_electrical_power=0.,max_electrical_power=6.).cop_partload_derate)+0.0)
for _ in range(20000):
    c=R.choice([35.,40.,45.,46.1,50.,55.,65.]); inl=R.choice([5.,9.2,10.,c,c+2]); w=R.choice([c,inl,20.,60.,90.,float("nan")])
    f(tm.dhw_coil_draw_reduction(R.choice([0.0,.3,2.,-1.]),w,c,inl)); f(tm.mold_safe_room_floor(R.choice([-5.,15.,21.3]),R.choice([-5.,0.,1e-9,40.,99.9,100.0,float("nan")]),R.choice([-20.,0.,21.]),.7))
    s=tm.DhwStore(R.choice([0.,.2,.35]),.001,200.,55.,R.choice([c,65.,70.]),1.0,inl,R.choice([5.,20.,inl]))
    t=R.choice([c,inl,65.,70.,20.,5.]); dt=R.choice([0.,.25,1.])
    f(tuple(x+0.0 for x in tm.store_step(s,t,R.choice([0.,1.,8.,50.]),R.choice([0.,.5,20.]),R.choice([5.,20.]),dt)))
    f(tm.outlet_bounded_kw(NS(pump_max_outlet_c=R.choice([None,c,55.])),s,R.choice([0.0,0,2.]),t,dt))
    f(tm.partload_factor(NS(max_electrical_power=6.,min_electrical_power=1.,cop_partload_derate=.3),R.choice([0.,1.,1,6.,6,3.3,np.float64(1.0),9.])))
    f(tm.modulation_floor_flow_c(R.choice([c,None,float("nan")]),R.choice([c,inl,None]),5.0))
p=tm.ThermalParameters(wood_tank_volume=500.)
for _ in range(3000):
    p.wood_tank_volume=R.choice([300,300.,500.,1000.]); f(float(p.wood_tank_heat_loss_coefficient))
    p.dhw_inlet_current=R.choice([None,"9.1",1,True,1.0,8.2,float("nan"),"x"]); p.dhw_inlet_temp=R.choice([1,1.0,10.]); f(p.dhw_inlet_reference)
    p.dhw_inlet_seasonal_amplitude=R.choice([0,0.0,3.,-1.]); f(p.seasonal_inlet_temp(R.randrange(1,367)))
    p.emitter_design_delta_t=R.choice([1,1.0,.5,5.,float("nan")]); f(float(p.emitter_design_delta_t_floored))
T0=datetime(2026,3,29,0,tzinfo=timezone.utc)
for _ in range(3000):
    n=R.choice([0,1,2,5,30]); stp=R.choice([10,15,60]); off=[0]*n
    blk={"time":[(T0+timedelta(minutes=stp*i*R.choice([1,1,1,0]))).isoformat() for i in range(n)],"x":[R.choice([0.,-0.0,100.,None,float("nan"),500.]) for _ in range(n)]}
    s=om._parse_block(blk,"x"); f((s.times,s.values,s.resolution))
    for q in (s,om._EMPTY):
        a=T0+timedelta(minutes=R.choice([-60,0,7,30,60,600])); b=a+timedelta(minutes=R.choice([0,-15,15,60,5])); r=q.mean_over(a,b); f(None if r is None else r+0.0)
for _ in range(1500):
    n=R.choice([0,1,4,96]); z=lambda:[R.choice([0.,.5,3.]) for _ in range(n)]
    f([float(x) for x in plan_slots.paid_prices(NS(prices=[R.choice([1,1.2,-.3,0.]) for _ in range(n)],pv_surplus=R.choice([None,[],[0.]*n,z()]),pv_export_price=.2,power_schedule=z(),dhw_power_schedule=R.choice([None,z()])))])
    for spec in (""," ","06:00-08:00","Sa 06:00-08:00"):
        c,q=whatif.scratch_copies(NS(),tm.ThermalParameters(),{"dhw_windows":spec}); f((q.dhw_windows,q.dhw_weekly_windows))
    L=cl.ComfortLearner(); now=T0
    for _ in range(6):
        now+=timedelta(minutes=R.choice([0,0,-30,600])); L._decay(now) if R.random()<.5 else L.record_override(cl.OverrideEvent(now,R.choice([-1.,1.,2.]),20.,21.,R.choice([.5,1.7])))
        f(L.as_dict())
a0=T0.timestamp()
for _ in range(20000):
    edges=sorted(R.choice([-900,-300,0,300,600,900,1200,1800,0.001,899.999]) for _ in range(6))
    iv=[(a0+x,a0+y,R.choice([0.,1.5,3.])) for x,y in zip(edges,edges[1:]) if y>x]; R.shuffle(iv); f(pf._covered_step_mean(iv,a0,a0+900,900.0))
for _ in range(400):
    cfg={k:"sensor.x" for k in ("house_power_entity","outdoor_temp_entity","dhw_temp_entity","buffer_tank_temp_entity") if R.random()<.5}
    rows=topology.rank_sensor_gaps(cfg,house_kw=[R.uniform(0,8) for _ in range(20)],hp_kw=[R.uniform(0,8) for _ in range(20)],outdoor_load_kw=R.choice([0,2.]),outdoor_hours=300.,outdoor_price=R.choice([-1,0,1.]),dhw_extra_kwh=R.choice([0,30.]),dhw_price=1.)
    f(repr(SensorGapAdvisorSensor.native_value.fget(NS(_gaps=lambda rows=rows:rows))))
for pend in ([],["2026-01","2026-01"],["2026-03","2026-01","2026-02"]): f(so._backfill_cutoffs(pend,a0,T0))
row=[{"start":a0+3600*i,"mean":1.0+i,"change":.5} for i in range(4)]
for sid in (None,"","sensor.p","sensor.q"):
    f(so._extract_with_fallbacks({"sensor.p":row},{"sensor.q":(1,{"unit_of_measurement":"bogus"})},((sid,"mean","kW"),("sensor.p","mean","kW"))))
print(H.hexdigest()[:20])
