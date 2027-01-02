"""frost.py <tree> <jobs.json> <procs>: a valve-outlet probe, a plan every half hour, and defrosts that cool the water the probe reads. The tree's own observe_valve_shift folds the reading.
The real house is the same in every tree. job adds: frost (defrost each 1.5 h of running, 0 none), lift (K the owner's curve really lies over the model's)."""
import sys; T=sys.argv[:]; sys.argv=["x",T[1]]
from loop import *
import inspect
from types import SimpleNamespace as NS
VS=importlib.import_module("heatpump_optimizer.valve_store"); C=importlib.import_module("heatpump_optimizer.const")
NEW="defrosted" in inspect.signature(VS.observe_valve_shift).parameters
def go(j):
    t0=time.time(); p=params(TM,j); two=p.two_zone_enabled; ids=("upper","lower") if two else ("house",); tr=j["truth"]
    rp=params(RM,j,valve_curve_shift_k=float(j.get("lift",0.)),**(dict(emitters_rated=True) if tr=="rated" else dict(emitter_output=tuple((i,1.0 if tr=="first" else float(tr)) for i in ids))))
    real=RM.ThermalModel(rp); rs=RM.ThermalState(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,slab_temperature=22.,buffer_tank_temperature=38.,outdoor_temperature=j["out"])
    out=lambda h:j["out"]+3*np.cos((np.asarray(h)%24-15)*np.pi/12); price=lambda h:1.+.5*np.sin((np.asarray(h)%24)*np.pi/12); S=D.datetime(2026,1,15,tzinfo=D.timezone.utc)
    sh=VS.ValveCurveShift(); ran=0.; kwh=cost=0.; starts=0; on=False; lo=99.; und=0.; fr=0; shifts=[]; n=0; frosted=False; zs=[20.]
    for c in range(int(j.get("hours",24)*2)):
        h0=c*.5; hs=h0+np.arange(96)*.25; o=float(out(h0)); st=fit(TM.ThermalState,rs); st.outdoor_temperature=o
        rc=float(real.flow_target_for_indoor(21.,o))+j.get("lift",0.); tank=rs.buffer_tank_temperature; outlet=min(tank,rc)-(10. if frosted else 0.)
        val={C.CONF_VALVE_OUTLET_TEMP_ENTITY:outlet,C.CONF_BUFFER_TANK_TEMP_ENTITY:tank,C.CONF_INDOOR_TEMP_ENTITY:20.,C.CONF_LOWER_FLOOR_TEMP_ENTITY:20.}
        rd=NS(read=lambda k:NS(ok=k in val,ok_value=val.get(k),problem=None if k in val else "not_configured"),read_bool=lambda k:NS(ok=True,flag=True,ok_value=True))
        k=VS.observe_valve_shift(sh,rd,TM.ThermalModel(p),st,h0,**(dict(defrosted=frosted) if NEW else {})); shifts.append(round(k,1))
        opt=HeatPumpOptimizer(TM.ThermalModel(replace(p,valve_curve_shift_k=k)),OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=20.,min_temp=18.,max_temp=22.))
        r=opt.optimize(inputs=solve_inputs(initial_state=st,prices=price(hs),outdoor_temps=out(hs),wind_speeds=np.zeros(96),precipitation=np.zeros(96),solar_radiation=np.zeros(96),start_time=S+D.timedelta(hours=h0)))
        frosted=False
        for i in(0,1):
            w=float(r.power_schedule[i]); h=float(hs[i]); rs.outdoor_temperature=float(out(h)); rs=real.simulate_step(rs,w,float(out(h)),dt_hours=.25)
            starts+=w>.1 and not on; on=w>.1; ran+=.25*on; kwh+=w*.25; cost+=w*.25*float(price(h))
            if j.get("frost") and ran>=1.5: ran=0.; frosted=True; fr+=1
            zs=[rs.upper_floor_temperature,rs.lower_floor_temperature] if two else [rs.room_temperature]; lo=min(lo,*zs); und+=max(0.,18-min(zs))*.25
    return f'{j["kind"]} {j["truth"]} frost {j.get("frost",0)} lift {j.get("lift",0)} out {j["out"]} | {T[1]:4} cost {cost:.1f} kwh {kwh:.1f} starts {starts} lo {lo:.2f} under {und:.2f} Kh defrosts {fr} shift {min(shifts)}..{max(shifts)} end {float(np.mean(zs)):.2f} tank {rs.buffer_tank_temperature:.0f} {time.time()-t0:.0f} s'
def safe(j):
    try: return go(j)
    except Exception: import traceback; return traceback.format_exc()[-600:]
if __name__=="__main__":
    with ProcessPoolExecutor(int(T[3])) as ex:
        for r in ex.map(safe,json.load(open(T[2]))): print(r,flush=True)
