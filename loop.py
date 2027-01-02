"""trial.py <tree> <jobs.json> <procs>: closed loop. The plan comes from <tree>; the real house is the head's physics in every tree.
job: kind, kw, loss, truth (first|rated|number), leak, valve (manual|smart_write|none), out, swing, days, tank, probe (1|0), step, lag, loss0, n0, dhw, gate"""
import os, sys, json, time, importlib, dataclasses, warnings, datetime as D
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore")
tree=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.environ["WT"]+"/"+tree
sys.path[:0]=[HERE+"/"+tree, ROOT+"/tests/hastub", ROOT+"/tests"]
import numpy as np
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
def mods(n): return importlib.import_module(n+".thermal_model"), importlib.import_module(n+".fabric_learning"), importlib.import_module(n+".thermal_learning")
TM,FL,TL=mods("heatpump_optimizer"); RM,_,_=mods("hpo_real")
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.drift import Cusum
from profiles import solve_inputs
def fit(cls,src,**kw): 
    f={x.name for x in dataclasses.fields(cls)}; return cls(**{**{k:v for k,v in ((x.name,getattr(src,x.name)) for x in dataclasses.fields(src)) if k in f},**kw})
def cfg_of(j):
    two="/" in j["kind"]; c={"target_temperature":20.0,"min_temperature":18.0,"max_temperature":22.0,"heat_pump_max_power":j["kw"],"heat_pump_min_power":0.5,"dhw_enabled":bool(j.get("dhw")),
      "buffer_tank_volume":float(j.get("tank",500)),"buffer_max_temperature":55.0,"mixing_valve_mode":j["valve"],"mixing_valve_target":21.0,
      "mixing_valve_write_entity":"number.v" if j["valve"]=="smart_write" else "","mixing_valve_write_target_kind":"flow","window_area":0.0,"two_zone_mode":"on" if two else "off"}
    if j.get("dhw"): c.update(dhw_tank_volume=250.0,dhw_setpoint=52.0,dhw_min_temperature=45.0,dhw_daily_consumption=200.0,dhw_windows="06:00-08:30, 17:00-22:00")
    ks=j["kind"].split("/")
    def z(k): return [{"kind":x} for x in k.split("+")]
    c["zone_emitters"]={"upper":z(ks[0]),"lower":z(ks[1])} if two else {"house":z(ks[0])}
    for key,k in (("upper_emitter",ks[0] if two else None),("lower_emitter",ks[-1])):
        if k in("floor","radiators"): c[key]=k
    if two: c.update(upper_floor_heat_loss=j["loss"]/2,lower_floor_heat_loss=j["loss"]/2,radiator_power_fraction=0.5)
    c.update(heat_loss_coefficient=j["loss"],**j.get("cfg",{})); return c
def params(M,j,**kw):
    p=M.ThermalParameters.from_config(cfg_of(j)); 
    for k,v in dict(heat_loss_coefficient=j["loss"],wind_sensitivity=0.0,internal_gains=0.0,max_electrical_power=j["kw"],cop_nominal=3.5,valve_flow_written=j["valve"]=="smart_write",dhw_enabled=bool(j.get("dhw"))).items(): setattr(p,k,v)
    if p.two_zone_enabled: p.upper_floor_heat_loss=p.lower_floor_heat_loss=j["loss"]/2
    return replace(p,**kw)
def run(j):
    t0=time.time(); p=params(TM,j); two=p.two_zone_enabled
    ids=("upper","lower") if two else ("house",); tr=j["truth"]; n=len(j["kind"].split("/")[0].split("+"))
    rp=params(RM,j,house_heat_loss_scale=float(j.get("leak",1.0)),**(dict(emitters_rated=True) if tr=="rated" else dict(emitter_output=() if n>1 else tuple((i,1.0 if tr=="first" else float(tr)) for i in ids))))
    if tr!="rated" and n==1 and hasattr(rp,"emitters_rated"): pass
    real=RM.ThermalModel(rp); rs=RM.ThermalState(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,slab_temperature=22.,buffer_tank_temperature=40.,dhw_temperature=50.,dhw_hours_since_legionella=10.,outdoor_temperature=j["out"])
    days=j.get("days",5); dr=j.get("drift",0.0)
    out=lambda h: j["out"]+dr*np.sin(np.asarray(h)*np.pi/48)+j.get("swing",3.0)*np.cos((np.asarray(h)%24-15)*np.pi/12)
    price=lambda h: 1.0+0.5*np.sin((np.asarray(h)%24)*np.pi/12)
    scale,ns=float(j.get("loss0",1.0)),int(j.get("n0",0)); kept=rs.buffer_tank_temperature; lagT=kept; every=j.get("every",4); vent=Cusum(threshold=1.2,drift=.08,side=-1,clip=.6,reference_hours=24.0); trips=0; rej=0
    rows=[]; S=D.datetime(2026,1,15,tzinfo=D.timezone.utc); cap=p.buffer_tank_thermal_mass; step=j.get("step",0.0); probe=j.get("probe",1); dw=None; h=0.0
    q=lambda x: round(x/step)*step if step else x
    oldread=q(kept); low=j.get('low',1); ratio,nr=float(j.get('ratio0',1.0)),int(j.get('n0',0)); bl,bs,bu=rs.lower_floor_temperature,rs.slab_temperature,None
    def belief(st):
        st.slab_temperature=bs; st.upper_slab_temperature=bu
        if two and not low: st.lower_floor_temperature=bl
        return st
    for day in range(days):
        kwh=cost=0.0; rooms=[]; dh=[]; und=0.0; fl=[]
        for part in range(24//every):
            h0=24*day+every*part; hs=h0+np.arange(96)*.25; pm=replace(p,house_heat_loss_scale=scale,lower_floor_loss_ratio=ratio)
            st=belief(fit(TM.ThermalState,rs)); st.buffer_tank_temperature=oldread if probe else kept
            if dw is not None: st.dhw_temperature=dw
            opt=HeatPumpOptimizer(TM.ThermalModel(pm),OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=20.,min_temp=18.,max_temp=22.))
            r=opt.optimize(inputs=solve_inputs(initial_state=st,prices=price(hs),outdoor_temps=out(hs),wind_speeds=np.zeros(96),precipitation=np.zeros(96),solar_radiation=np.zeros(96),start_time=S+D.timedelta(hours=h0)))
            pw=np.asarray(r.power_schedule,float); dp=np.asarray(r.dhw_power_schedule,float) if j.get("dhw") else np.zeros(96); dt=np.asarray(r.dhw_temp_trajectory,float) if j.get("dhw") else None
            if dt is not None: dw=float(dt[every*4]); dh+=list(dt[1:every*4+1]); 
            for i in range(every*4):
                h=float(hs[i]); o=float(out(h)); bm=TM.ThermalModel(replace(p,house_heat_loss_scale=scale,lower_floor_loss_ratio=ratio)); rs.outdoor_temperature=o
                mine=real
                if j["valve"]=="smart_write":
                    tgt=float(bm.flow_target_for_indoor(21.0,o)); fl.append(tgt); rf=float(real.flow_target_for_indoor(21.0,o)); lo,hi=0.,80.
                    # the valve holds the written flow: the indoor target whose curve on the real house is that flow
                    free=RM.ThermalModel(replace(rp,valve_flow_written=False))
                    for _ in range(18):
                        m=(lo+hi)/2; lo,hi=(m,hi) if free.flow_target_for_indoor(m,o)<tgt else (lo,m)
                    mine=RM.ThermalModel(replace(rp,mixing_valve_target=(lo+hi)/2,valve_flow_written=False))
                new=mine.simulate_step(rs,float(pw[i]),o,dt_hours=.25)
                kwh+=(pw[i]+dp[i])*.25; cost+=(pw[i]+dp[i])*.25*float(price(h))
                zs=[new.upper_floor_temperature,new.lower_floor_temperature] if two else [new.room_temperature]; rooms.append(zs); und+=max(0.,18.-min(zs))*.25
                lagT+= (new.buffer_tank_temperature-lagT)*(min(1.,.25/j["lag"]) if j.get("lag") else 1.); newread=q(lagT)
                op=belief(fit(TM.ThermalState,rs)); op.buffer_tank_temperature=oldread if probe else kept
                a=(TM.ThermalModel(replace(p,house_heat_loss_scale=scale,lower_floor_loss_ratio=ratio)),op,float(pw[i]),o,(0.,0.),.25,h%24,None)
                bal=probe and not j.get("nobal") and tree=="head" and getattr(importlib.import_module("heatpump_optimizer.emitters"),"starts_apart",lambda q:False)(p) and not(p.two_tank_modelled or p.one_store or p.second_source or p.slab_fed_direct)
                seen=TL.replay_step(*a,*((None,None,None,newread) if bal else ()))
                if not(8<=h%24<16) and j.get("learn",1) and not(j.get("dhw") and dp[i]>0):
                    z=(lambda s:s.upper_floor_temperature) if two else (lambda s:s.room_temperature)
                    res=z(new)-z(seen); d=z(rs)-o; was=scale
                    tr_=lambda n,*b:(FL.loss_trust(n,.25,*b),) if hasattr(FL,"loss_trust") else ()
                    vent.update(S+D.timedelta(hours=h+.25),float(res),(pw[i]*.25,0.)); trips+=vent.tripped
                    if j.get("gate") and vent.tripped: pass
                    elif abs(res)>FL.HOUSE_LOSS_MAX_RESIDUAL: rej+=1
                    elif d>=6:
                        f=FL.fold_house_heat_loss(scale,replace(p,house_heat_loss_scale=scale,lower_floor_loss_ratio=ratio),res,d,.25,*tr_(ns))
                        if f: scale,ns=float(np.clip(f[1],j.get('least',.3),3.)),ns+1
                    if two and low:
                        rl=new.lower_floor_temperature-seen.lower_floor_temperature
                        if abs(rl)<=FL.HOUSE_LOSS_MAX_RESIDUAL:
                            g=FL.learner_newton_step(ratio,p.lower_floor_heat_loss*was,p.lower_floor_thermal_mass,rl,rs.lower_floor_temperature-o,.25,trust_region=(tr_(nr,.99) or (FL.LEARNER_TRUST_REGION,))[0],alpha=FL.HOUSE_LOSS_ALPHA)
                            if g: ratio,nr=float(np.clip(g[1],j.get('least',FL.LOWER_FLOOR_LOSS_RATIO_MIN),FL.LOWER_FLOOR_LOSS_RATIO_MAX)),nr+1
                bl,bs,bu=seen.lower_floor_temperature,seen.slab_temperature,getattr(seen,"upper_slab_temperature",None)
                if not probe:
                    op=fit(TM.ThermalState,rs); op.buffer_tank_temperature=kept; kept=float(bm.simulate_step(op,float(pw[i]),o,dt_hours=.25).buffer_tank_temperature)
                oldread=newread; rs=new
        A=np.array(rooms); rows.append(dict(kwh=round(kwh,1),cost=round(float(cost),1),lo=[round(float(x),1) for x in A.min(0)],mean=[round(float(x),1) for x in A.mean(0)],under=round(und,1),loss=round(scale,2),ratio=round(ratio,2),tank=round(float(rs.buffer_tank_temperature)),**({"flow":round(float(np.mean(fl)))} if fl else {}),**({"dhwlo":round(min(dh),1)} if dh else {})))
    return dict(job=j,tree=tree,rows=rows,trips=trips,rej=rej,s=round(time.time()-t0))
def safe(j):
    try: return run(j)
    except Exception as e:
        import traceback; return dict(job=j,tree=tree,err=traceback.format_exc()[-700:])
if __name__=="__main__":
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(safe,json.load(open(sys.argv[2]))): print(json.dumps(r),flush=True)
