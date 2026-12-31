"""solves.py LO HI: whole solves of random houses, one optimizer living through changes; one json line a solve. cwd = tree.
Houses: 1 or 2 zones, no valve / valve / direct slab / two tanks, no hot water, own tank, each combi store, second source, outlet limit; prices, horizons, starts at random.
MODE=hot: hot water always, one solve a house (part 2). MODE=bits: a life of four solves, digest and evaluations (part 1)."""
import sys, os, json, time, hashlib
sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime
from profiles import solve_inputs
import plant_cells as pc
from heatpump_optimizer import thermal_model as tm, optimizer as om, dhw_planner as dp
MODE=os.environ.get("MODE","bits"); ONLY=os.environ.get("ONLY")
cnt=[0]; real=tm.ThermalModel.simulate_trajectory_batch
def sim(self,initial_state,power_matrix,*a,**k): cnt[0]+=np.asarray(power_matrix).size; return real(self,initial_state,power_matrix,*a,**k)
tm.ThermalModel.simulate_trajectory_batch=sim
box={}; rb=dp.DhwPlanner._build_dhw_requirements
STORES=[None,"tank","tank","layered internal_coil","layered tank_in_tank","layered external_station","layered custom"]
# FLAG=<dhw_charges.py of 948da55b12>: every call of the hold rule is also made with the old rule; "differ" counts the calls whose plans differ. 0: the plan is the old one
flag=[0,0]
if os.environ.get("FLAG"):
    import importlib.util
    from heatpump_optimizer import dhw_charges as dc
    sp=importlib.util.spec_from_file_location("heatpump_optimizer.dhw_charges_old",os.environ["FLAG"]); od=importlib.util.module_from_spec(sp); sys.modules[sp.name]=od; sp.loader.exec_module(od); new=dc.hold_to_the_hour
    def both(*x):
        r=new(*x); flag[0]+=1; flag[1]+=not np.array_equal(r,od.hold_to_the_hour(*x)); return r
    dc.hold_to_the_hour=both
# REPLAY=v5,main REPSEED=e: the plans those trees wrote for the same house, played by this tree's own model and scored by its own objective
play={}
if os.environ.get("REPLAY"):
    rp=om._played_plan
    def played(opt,h,objective,weather,draws,*x,**k): play["c"]=(h,objective,weather,draws); return rp(opt,h,objective,weather,draws,*x,**k)
    om._played_plan=played
def replay(o,d,a):
    import glob
    if not os.environ.get("REPLAY"): return
    pm=float(o.model.params.max_electrical_power)
    for tree in ["self"]+os.environ["REPLAY"].split(","):
        if tree=="self": s,h=a[0],a[1]
        else:
            got=[y for f in glob.glob(f"{os.environ['P']}/{os.environ.get('NAME','hot')}{os.environ['REPSEED']}_{tree}.[0-9][0-9]") for y in map(json.loads,(x for x in open(f) if x[:1]=="{")) if y["i"]==d["i"] and "err" not in y]
            if not got: continue
            s,h=np.array(got[0]["sp"]),np.array(got[0]["hw"])
        try:
            s2,h2,heat=om._walk_inputs(o,s.copy(),h.copy(),pm); r=rp(o,*play["c"],s2,h2,heat)
            g=np.maximum(0.,dp.owed_gaps(o._dhw_requirement,np.asarray(r.walk[4])))
            if os.environ.get("SHOW"):
                T=np.asarray(r.walk[4]); lo=np.array([q for q in h2 if q>1e-6]); print("#",d["i"],tree,"missed",round(float(g.sum()),2),"steps",int((g>0).sum()),"first/last",np.flatnonzero(g>0)[[0,-1]].tolist() if (g>0).any() else None,"tank max",round(float(T.max()),2),"need max",round(float(np.max(o._dhw_requirement)),1),"kWh hot",round(float(h2.sum()*mins/60),1),"space",round(float(s2.sum()*mins/60),1),"least hot block",round(float(lo.min()),2) if len(lo) else None,"scheduled hot kWh",round(float(np.sum(h)*mins/60),1),"objective",round(float(r.objective_value),2),"breach",round(float(r.dhw_breach_cost or 0)),flush=True)
            d["r_"+tree]=dict(miss=round(float(g.sum()),3),worst=round(float(g.max()),3),obj=float(r.objective_value),breach=float(r.dhw_breach_cost or 0),cost=round(float(np.sum(w["prices"][:len(s2)]*(np.asarray(s2)+np.asarray(h2)))*mins/60),3))
        except Exception as e: d["r_"+tree]=dict(err=repr(e)[:160])
for t in ([int(x) for x in ONLY.split(",")] if ONLY else range(int(sys.argv[1]),int(sys.argv[2]))):
    rng=np.random.default_rng([4,t]); U=lambda a,b: float(rng.uniform(a,b)); B=lambda q: rng.random()<q; pick=lambda s: s[int(rng.integers(len(s)))]
    try:
        valve=pick(["none","none","manual","direct","two tanks"]); store=pick(STORES[1:] if MODE=="hot" else STORES)
        if store and store.startswith("layered") and valve in("none",): valve="manual"
        cfg=dict(two_zone_mode="on" if valve=="direct" or B(.4) else "off",heat_loss_coefficient=U(.08,.25),slab_thermal_mass=U(3,15),room_thermal_mass=U(3,10),buffer_tank_volume=pick([50.,200.,300.,500.,750.]))
        if valve!="none": cfg["mixing_valve_mode"]="manual"
        if valve=="direct": cfg["topology_layout"]="valve_upper_direct_slab"
        if valve=="two tanks": cfg.update(topology_layout="two_tank_4way",wood_furnace_enabled=True,wood_tank_top_entity="sensor.w",buffer_tank_volume=300.)
        if store: cfg.update(dhw_enabled=True,dhw_tank_volume=pick([80.,150.,200.,300.,500.]),dhw_setpoint=pick([48.,50.,52.,55.,58.]))
        if store and store!="tank": cfg.update(combi_store="layered",dhw_combi_tank_type=store.split()[1])
        if valve!="none" and B(.25): cfg["hybrid_source_enabled"]=True
        if B(.4): cfg["heat_pump_max_outlet_temp"]=pick([50.,55.,60.])
        if B(.2) and valve=="none": cfg.update(upper_floor_emitter="radiators",lower_floor_emitter="floor")
        p=tm.ThermalParameters.from_config(cfg); p.min_electrical_power=pick([.5,1.,1.5]); p.max_electrical_power=pick([3.,4.,6.]); p.internal_gains=U(.1,.6)
        if os.environ.get("ZONES"):
            # three groups of rooms, drawn beside the house's own numbers; the generator is the reviewer's rh.py
            import dataclasses; from heatpump_optimizer import zone_groups as zg
            zr=np.random.default_rng([9,t]); V=lambda a,b: float(zr.uniform(a,b)); nm=["z0","z1","z2"]
            p.two_zone_enabled=False
            p=dataclasses.replace(p,zone_groups=tuple(zg.ZoneGroupSpec(group_id=x,label=x,rooms=(x,),thermal_mass_kwh_per_k=V(1,6),ua_share=V(.2,1),emitter_share=V(.2,1),solar_share=V(.1,1),area_share=V(.2,1),
              **(dict(emitter_kind="slab",slab_mass_kwh_per_k=V(1,10),slab_transfer_kw_per_k=V(.1,1.5)) if zr.random()<.5 else {}),adjacency=((nm[g-1],V(.05,.3)),) if g else ()) for g,x in enumerate(nm)))
        hrs,mins=pick([12,24,36]),pick([15,30]); n=hrs*60//mins; k=n*mins//60
        def day(n):
            h=np.arange(n)*mins/60; kind=pick(["step","noisy","flat","neg"]); lo,hi=U(.05,1.),U(1.,6.); cheap=U(2,10)
            pr={"step":np.where(h%24<cheap,lo,hi),"noisy":U(.3,1)+rng.uniform(0,2,n),"flat":np.full(n,U(.5,3))+1e-3*np.arange(n),"neg":np.where(h%24<cheap,-.2,hi)}[kind]
            z=np.zeros(n); return kind,dict(prices=pr,outdoor_temps=U(-12,10)+4*np.sin(h/24*2*np.pi),wind_speeds=np.full(n,U(0,6)),precipitation=z,solar_radiation=np.maximum(0,300*np.sin((h-6)/12*np.pi))*B(.5),start_time=datetime(2026,1,15,int(rng.integers(24))))
        tk=U(38,58); s=tm.ThermalState(room_temperature=U(19.5,22),slab_temperature=U(21,26),upper_floor_temperature=U(19.5,22),lower_floor_temperature=U(19.5,22),buffer_tank_temperature=tk if store and store!="tank" else U(25,45),dhw_temperature=tk,outdoor_temperature=0.,wood_tank_temperature=U(30,65) if valve=="two tanks" else None)
        if os.environ.get("ZONES"): s=dataclasses.replace(s,zone_temperatures=(21.,20.5,21.5),zone_slab_temperatures=(24.,24.,24.))
        kind,w=day(n); house=f"{valve}, {store}, z{2 if p.two_zone_enabled else 1}, {hrs}h/{mins}, {kind}, out {cfg.get('heat_pump_max_outlet_temp')}, {cfg.get('dhw_tank_volume')} l set {cfg.get('dhw_setpoint')} start {tk:.0f}, pmin {p.min_electrical_power}"
        if os.environ.get("EPS"): w["prices"]=w["prices"]*(1+float(os.environ["EPS"])*np.random.default_rng(int(os.environ["ES"])).uniform(-1,1,n))
        cyc=pick([0.,.5]); mk=lambda p,hrs: om.HeatPumpOptimizer(tm.ThermalModel(p),om.OptimizationConfig(horizon_hours=hrs,time_step_minutes=mins,cycling_cost=cyc)); o=mk(p,hrs)
        def solve(tag,o,s,w):
            flag[:]=[0,0]; cnt[0]=0; c=time.process_time(); r=o.optimize(inputs=solve_inputs(initial_state=s,**w)); c=time.process_time()-c
            a=[np.asarray(x if x is not None else [],float) for x in(r.power_schedule,r.dhw_power_schedule,r.room_temp_trajectory,r.dhw_temp_trajectory,r.buffer_temp_trajectory)]
            d=dict(zones=3 if os.environ.get('ZONES') else len(getattr(o.model.params,'zones',())),i=t,tag=tag,dig=hashlib.sha256(b"".join(x.tobytes() for x in a)+repr((float(r.objective_value),float(r.dhw_breach_cost or 0))).encode()).hexdigest()[:12],obj=float(r.objective_value),breach=float(r.dhw_breach_cost or 0),cost=float(r.predicted_cost),steps=cnt[0],status=r.status)
            if MODE=="hot":
                req=o._dhw_requirement; g=np.maximum(0.,dp.owed_gaps(req,a[3])) if req is not None and len(a[3]) else np.zeros(1)
                lo_t=np.array([o.config.get_temp_bounds((w["start_time"].hour+i*mins/60)%24)[0] for i in range(len(a[2])-1)])
                hot=a[1][a[1]>1e-6]
                d.update(miss=round(float(g.sum()),3),cold=round(float(np.maximum(0,lo_t-a[2][1:]).sum()*mins/60),3),dhw_end=round(float(a[3][-1]),2) if len(a[3]) else 0,top=round(float(a[3].max()),2) if len(a[3]) else 0,least=round(float(hot.min()),3) if len(hot) else 9.,room=round(float(a[2].mean()),3),kwh=round(float((a[0].sum()+a[1].sum())*mins/60),3),runs=int(np.sum(np.diff(np.r_[0,a[1]>1e-6].astype(int))==1)),cpu=round(c,2),house=house)
            d.update(sp=a[0].tolist(),hw=a[1].tolist()); d.update(calls=flag[0],differ=flag[1]); replay(o,d,a)
            print(json.dumps(d),flush=True)
        solve("first",o,s,w)
        if MODE=="bits":
            solve("again",o,s,w)
            o.model.params.buffer_tank_volume*=1.6
            if store: o.model.params.dhw_tank_volume*=1.4
            _,w2=day(n); solve("tank and weather",o,s,w2)
            q=tm.ThermalParameters.from_config({**cfg,"heat_loss_coefficient":.3}); solve("other house",mk(q,12),s,{k:(v[:12*60//mins] if isinstance(v,np.ndarray) else v) for k,v in w.items()}); solve("first house again",o,s,w)
    except Exception as e: print(json.dumps(dict(i=t,err=f"{type(e).__name__} {str(e)[:160]}")),flush=True)
