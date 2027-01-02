"""Reviewer's harness: every reader the change rewrote, outside the solve, on random houses. cwd = tree. One JSON line per house."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eq,inspect; from eq import *
from types import SimpleNamespace as NS
from heatpump_optimizer import battery as bat, work, fabric_learning as fl, zone_learning as zl, emitter_learning as el, tank_memory as tm, entry_config as ec, flow_meter as fm, emitters as em_, learner_progress as lp, sysid, zone_solver as zs
def old(f,n): return n in inspect.signature(f).parameters
def house(i):
    r=np.random.default_rng(i); kind=("one","two","groups","groups beside two","zero group")[i%5]
    mode=str(r.choice(["none","manual","smart_read"])); kinds=[R,F]
    c=dict(mixing_valve_mode=mode,buffer_tank_volume=float(r.choice([35,200,750])),dhw_enabled=bool(r.random()<.3))
    if kind in("two","groups beside two"): c["two_zone_mode"]="on"
    if r.random()<.7: c.update(upper_floor_emitter=str(r.choice(kinds)),lower_floor_emitter=str(r.choice(kinds)))
    if kind in("one","two") and r.random()<.5: c["zone_emitters"]={z:[{"kind":str(k)} for k in r.permutation([R,F,"fan_convectors"])[:r.integers(1,4)]] for z in(("house",) if kind=="one" else("upper","lower"))}
    if mode!="none" and r.random()<.3: c["topology_layout"]="valve_upper_direct_slab"
    p=ThermalParameters.from_config(c)
    kw=dict(emitter_evidence=float(r.choice([0,.5,1])),house_heat_loss_scale=float(r.uniform(.6,1.5)),lower_floor_loss_ratio=float(r.uniform(.5,2)),valve_flow_written=bool(r.random()<.5),dhw_enabled=c["dhw_enabled"],radiator_power_fraction=float(r.uniform(.2,.8)))
    kw.update(heat_loss_coefficient=float(r.uniform(.05,.35)),upper_floor_heat_loss=float(r.uniform(.03,.2)),lower_floor_heat_loss=float(r.uniform(.03,.2)),slab_thermal_mass=float(r.uniform(4,20)))
    ids=("upper","lower") if kind=="two" else ("house",)
    if "group" in kind:
        n=int(r.integers(1,5)); ids=tuple(f"z{j}" for j in range(n))
        g=G(*[str(r.choice(["direct","slab"])) for _ in range(n)],ua_share=[0.0 if kind=="zero group" and j==n-1 and n>1 else float(r.uniform(.5,2)) for j in range(n)],sensor_entity=[f"sensor.g{j}" if r.random()<.7 else None for j in range(n)])
        g=tuple(replace(x,bypasses_valve=c.get("topology_layout") is not None and x.emitter_kind=="slab") for x in g)
        kw.update(zone_groups=g,zone_loss_ratios=(1.0,*map(float,r.uniform(.6,1.6,n-1))))
    if r.random()<.5: kw["emitter_output"]=tuple((z,float(r.uniform(.6,1.5))) for z in ids)
    p=replace(p,**kw); K=len(p.zone_groups)
    s=ThermalState(room_temperature=float(r.uniform(18,23)),slab_temperature=float(r.uniform(20,29)),upper_floor_temperature=float(r.uniform(18,23)),lower_floor_temperature=float(r.uniform(18,23)),buffer_tank_temperature=float(r.uniform(18,50)),outdoor_temperature=float(r.uniform(-15,12)),upper_slab_temperature=float(r.uniform(20,29)) if r.random()<.5 else None)
    if K and r.random()<.9: s=replace(s,zone_temperatures=tuple(map(float,r.uniform(18,23,K))),zone_slab_temperatures=tuple(map(float,r.uniform(20,29,K))))
    return kind,p,s,r
def read(i):
    kind,p,s,r=house(i); cfg=NS(lower_floor_temp_entity="sensor.low" if i%2 else None); out={}
    def put(n,f):
        try: out[n]=flat(f())
        except Exception as e: out[n]=f"{type(e).__name__}: {e}"
    o2=replace(s,room_temperature=s.room_temperature+.05,upper_floor_temperature=s.upper_floor_temperature-.04,lower_floor_temperature=s.lower_floor_temperature+.06,zone_temperatures=None if s.zone_temperatures is None else tuple(x+.05*(-1)**j for j,x in enumerate(s.zone_temperatures)))
    Z=zl.split_zones(p,cfg); put("split_zones",lambda:[(z.zone_id,z.base_u,z.capacity,z.sensor_keys) for z in Z])
    m=zl.measurable(Z,p,s,{}) if old(zl.measurable,"params") else zl.measurable(Z,s,{})
    put("measurable",lambda:[z.zone_id for z in m])
    put("quarter",lambda:[z.zone_id for z in zl.quarter_zones(m,p,s)])
    fold=(m,{},p.house_heat_loss_scale,p,s,o2,s,.5) if old(zl.fold_splits,"params") else (m,{},p.house_heat_loss_scale,s,o2,s,.5)
    put("fold",lambda:[(a,b.ratio,b.samples,c_,d) for a,b,c_,d in zl.fold_splits(*fold)])
    put("separable",lambda:zl.separable_zones(type("O",(),{})(),p))
    put("flow_cap",lambda:vs._written_flow_cap(p))
    put("loss_terms",lambda:fl.house_loss_terms(p)); put("learned_temp",lambda:round(fl.learned_zone_temperature(s,p),12)); put("anchor",lambda:round(fl.house_heat_loss_anchor(p,p.lower_floor_loss_ratio),12))
    put("battery",lambda:[(x.name,x.capacity_kwh_per_c,x.loss_kw_per_c,x.temperature) for x in bat.build(p,s,comfort_min=19.0,comfort_max=23.0,dhw_min=45.0,dhw_max=60.0,cop=3.0).components])
    put("specs_loss",lambda:[round(x.configured_loss_kw_per_k,12) for x in el.zone_specs(p)]); put("specs_rest",lambda:[replace(x,configured_loss_kw_per_k=0.0) if is_dataclass(x) else x._replace(configured_loss_kw_per_k=0.0) for x in el.zone_specs(p)])
    k=len(el.zone_specs(p)); put("exchange",lambda:el.make_sample(p,0.0,tank_c=40.0,outlet_c=35.0,rooms_c=(20.0,)*k,outdoor_c=0.0,pump_heat_kw=1.0,pump_on=True,has_heat_meter=True,has_outlet=True).exchange_kw_per_k)
    put("stand_in",lambda:tm.TankMemory.stand_in(NS(records={}),p,ec.EntryConfig.from_mapping({}),datetime(2026,1,3,tzinfo=timezone.utc))("buffer"))
    put("day_refusal",lambda:[work._day_refusal(p,NS(dt_hours=.25,target_temp=21.0,min_temp=19.0),NS(forecast=NS(outdoor_temps=np.full(96,float(t)),solar_radiation=None),limits=NS(power_caps_extra=None),state=s)) for t in range(-10,21,2)])
    put("zone_state",lambda:zs.zone_state(p,s)); put("zone_table",lambda:zs.zone_table(p))
    M=ThermalModel(p)
    if p.mixing_valve_mode!="none": put("valve",lambda:[vs.valve_hold_temperature(M,s,q,-5.0,2.0,0.0) for q in(.5,2.0,6.0)]+[vs.valve_charge_demand(M,s,q,-5.0,2.0,0.0,.5) for q in(.5,2.0,6.0)])
    put("step",lambda:[M.simulate_step(s,2.0,-5.0,2.0,.5,100.0,.5),M.simulate_trajectory(s,np.array([0,3.0,1.0]),om.WeatherSeries(outdoor_temps=np.array([-5.0,-4.0,0.0])))])
    put("sysid_ua",lambda:sysid.HousePlant.of_params(p))
    put("progress",lambda:lp.learner_progress_view(s,p,NS(lower_floor_temp_entity=cfg.lower_floor_temp_entity,solar_aperture_learning_enabled=False,internal_gains_learning_enabled=False),[],datetime(2026,1,3,tzinfo=timezone.utc),(400,0,0),{},{x:(3,None) for x in zl.split_keys(p)} or {zl.LOWER:(0,None)}))
    return [f"{i} {kind}",out]
if __name__=="__main__":
    for i in range(int(sys.argv[1]),int(sys.argv[2])): print(json.dumps(read(i)),flush=True)
