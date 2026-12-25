"""matrix.py TREE OUT BUDGET SHARD/N: every distinct solver-visible cell of tests/plant_cells.py (432 of 992), solved with a budget;
the plan beside what the pump does alone (the thermostat reference the optimizer itself bills), both walked in the plant."""
import hashlib, json, os, sys, time
tree, outf, budget, shard = sys.argv[1:5]; outf=os.path.abspath(outf)
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
os.chdir(tree); sys.argv=["x"]; sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime
import numpy as np, plant_cells as P
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
from heatpump_optimizer.thermal_model import ThermalParameters as TP
try: from heatpump_optimizer import work
except ImportError: work=None
cells=[]; seen=set()
for l,c in P.cells():
    p=TP.from_config(c); k=repr(sorted((a,repr(b)) for a,b in vars(p).items()))
    if k not in seen: seen.add(k); cells.append((l,c))
st=TM.ThermalModel.simulate_dhw_step
if work:
    def step(self,*a,**k):
        work.current().spent+=0.25
        return st(self,*a,**k)
    TM.ThermalModel.simulate_dhw_step=step
GOT={}
bd=O.DhwPlanner._baseline_dhw_economics; bp=O.HeatPumpOptimizer._compute_baseline_power
def dhw(self,*a,**k): r=bd(self,*a,**k); GOT["dhw"]=np.array(r[0],float); return r
def base(self,*a,**k): r=bp(self,*a,**k); GOT["space"]=np.array(r[0],float); return r
so=O.HeatPumpOptimizer._solve_objectives
def objs(self,h,*a,**k): r=so(self,h,*a,**k); GOT["h"],GOT["obj"]=h,r[1]; return r
O.HeatPumpOptimizer._solve_objectives=objs
O.DhwPlanner._baseline_dhw_economics=dhw; O.HeatPumpOptimizer._compute_baseline_power=base
n=96; t=np.arange(n)/4
prices=np.where((t%24<5)|((t%24>12)&(t%24<15)),0.5,1.5)+0.1*np.sin(t); out=-2+4*np.sin(2*np.pi*(t-9)/24)
Z=np.zeros(n); W=lambda s:O.WeatherSeries(outdoor_temps=out*1.0-s,wind_speeds=Z,precipitation=Z,solar_radiation=Z)
i0,m=map(int,shard.split("/"))
EXTRA=os.environ.get("EXTRA")
if EXTRA:  # what the population lacks: zone groups, priced stops (all four descent arms), pins on both channels, and their pairs
    from heatpump_optimizer import const as K
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    L=lambda layout,d,b,**k:{K.CONF_TOPOLOGY_LAYOUT:layout,**P.DHW[d],**P.BUFFER[b],K.CONF_MIXING_VALVE_MODE:"manual",**k}
    on={K.CONF_TWO_ZONE_MODE:"on",K.CONF_MIXING_VALVE_MODE:"manual"}; wood={K.CONF_WOOD_FURNACE_ENABLED:True,K.CONF_WOOD_TANK_TOP_ENTITY:"sensor.w"}
    combi=[d for d in P.DHW if "combi" in d][0]; tank=[d for d in P.DHW if P.DHW[d].get(K.CONF_DHW_ENABLED) and "combi" not in d][0]; off=[d for d in P.DHW if not P.DHW[d].get(K.CONF_DHW_ENABLED)][0]
    shapes={"no hot water":L("single_tank_valve",off,"large"),"tank":L("single_tank_valve",tank,"large"),"combi":L("single_tank_valve",combi,"large"),
      "combi, valve, two zones":L("single_tank_valve",combi,"large",**on),"two tank":dict(P.TWO_TANK),"two tank, wood coil":{**P.TWO_TANK,K.CONF_DHW_WOOD_COIL_ENABLED:True}}
    cells=[(f"{a} | {b}",(c,b)) for a,c in shapes.items() for b in ("zone groups","priced stops","pins","priced stops, zone groups")]
if not EXTRA:  # only what OUT lacks, spread over the shards by name
    try: have={json.loads(x)["i"] for x in open(outf)}
    except OSError: have=set()
    cells=sorted((x for x in cells if x[0] not in have),key=lambda x:hashlib.md5(x[0].encode()).digest())
with open(outf,"a") as f:
    for label,c in cells[i0::m]:
        GOT.clear(); row={"set":"install","i":label,"budget":budget}
        try:
            kind=""
            if EXTRA: c,kind=c
            if "groups" in kind:
                from heatpump_optimizer.zone_groups import serialize_zone_groups
                c={**c,K.CONF_MIXING_VALVE_MODE:"manual","zone_groups":serialize_zone_groups(tuple(ZoneGroupSpec(f"g{k}",f"g{k}",thermal_mass_kwh_per_k=3.0+k,ua_share=1.0+.1*k,
                    **({"emitter_kind":"slab","slab_mass_kwh_per_k":4.0,"slab_transfer_kw_per_k":0.6} if k==0 else {}),adjacency=((f"g{k-1}",.2),) if k else ()) for k in range(3)))}
            p=TP.from_config(c)
            model=TM.ThermalModel(p)
            o=O.HeatPumpOptimizer(model,O.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=20.0,max_temp=23.5))
            if 'priced' in kind: o.config.cycling_cost=0.5; o.config.duty_switch_stop_probability=(.6,.3); o.config.duty_switch_off_seconds=(501.0,300.0)
            if work: o.work_budget=None if budget=="none" else float(budget)
            s=P.cell_state(45.0,45.0 if p.wood_tank_configured else None); s.dhw_temperature=50.0
            if "groups" in kind: s.zone_temperatures=(20.6,21.0,21.4); s.zone_slab_temperatures=(24.0,)*3
            pins={}
            if kind=="pins":
                a=np.full(n,np.nan); a[8:24]=0.0; a[30:34]=1.0; pins={"space_pins":a}
            q=time.process_time()
            r=o.optimize(inputs=solve_inputs(initial_state=s,prices=prices,outdoor_temps=out,wind_speeds=Z,precipitation=Z,solar_radiation=Z,start_time=datetime(2026,1,15),**pins))
            q=time.process_time()-q
            space=np.asarray(r.power_schedule,float); hot=np.asarray(r.dhw_power_schedule if r.dhw_power_schedule is not None and len(r.dhw_power_schedule) else Z,float)
            two=bool(p.several_zones) if hasattr(p,"several_zones") else False
            req=o._dhw_requirement
            def look(a,b,colder):
                if p.nzone_active and not (a is space and colder==0): return None
                w=model.simulate_trajectory_with_dhw(initial_state=s,space_power_schedule=a,dhw_power_schedule=b,weather=W(colder),step_hours=t%24,dt_hours=.25,dhw_draw_rates=model.dhw_draw_rates(t%24) if p.dhw_enabled else None)
                if p.nzone_active:
                    rooms=[np.asarray(v,float) for v in r.zone_temps.values()] if a is space and colder==0 else [np.full(n,21.0)]
                else: rooms=[np.asarray(w[2],float),np.asarray(w[3],float)] if two else [np.asarray(w[0],float)]
                tot=a+b; on=tot>1e-3
                return dict(under=round(sum(float(np.sum(x[1:]<19.95))/4 for x in rooms),2),top=round(max(float(np.max(x)) for x in rooms),2),
                    starts=int(np.sum(on[1:]&~on[:-1])+on[0]),kwh=round(float(np.sum(tot))/4,2),
                    miss=round(float(O.hot_water_breach_cost(req,w[4],prices)),1) if req is not None else 0.0)
            g0=GOT.get("space",Z)[:n]; g1=GOT.get("dhw",Z); g1=np.broadcast_to(g1,(n,)) if g1.size in (1,n) else Z
            def score(a,b):
                """The product's own number: bill, comfort at its own weights, starts, stores' end heat; hot water missed is beside it."""
                if not p.dhw_enabled: return round(float(GOT["obj"](a)),3)
                fx=O._combi_dhw_exo(model,GOT["h"],b,model.dhw_draw_rates(t%24),None,space_kw=a) if p.dhw_store.combi else None
                return round(float(GOT["obj"](a,b,fx,None)),3)
            row.update(score_after=score(space,hot),score_alone=score(g0,g1) if "space" in GOT else None)
            row.update(cpu=round(q,2),obj=round(float(r.objective_value),4),cost=round(float(r.predicted_cost),3),saving=round(float(r.predicted_savings),3),
                plan=hashlib.sha1(space.tobytes()+hot.tobytes()).hexdigest()[:12],status=r.status[:40],spent=round(o.work.spent) if work else None,dropped=dict(o.work.dropped) if work else None,
                after=look(space,hot,0),after_cold=look(space,hot,2),alone=look(g0,g1,0),alone_cold=look(g0,g1,2))
        except Exception as e: row["error"]=repr(e)[:200]
        print(json.dumps(row),file=f,flush=True)
