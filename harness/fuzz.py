"""Equality to the bit over random houses behind a valve: fuzz.py <tree> <first> <last> <out.json>; fuzz.py --cmp a b
Every case draws litres, tanks, zones, laws, ceilings, free heat, a hot-water charge, a second source and the start warmth at random."""
import sys,os,json
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
if sys.argv[1]=="--cmp":
    import collections
    a,b=(json.load(open(f)) for f in sys.argv[2:4]); c=collections.Counter(); tag=collections.Counter(); bad=[]
    for k in a:
        x,y=a[k],b.get(k)
        if y is None: continue
        if "err" in x or "err" in y: c["error same" if x.get("err")==y.get("err") else "ERROR DIFFERS"]+=1; bad+= [] if x.get("err")==y.get("err") else [(k,x.get("err"),y.get("err"))]; continue
        d=[f for f in x["h"] if x["h"][f]!=y["h"][f]]; c["equal" if not d else "DIFFERS"]+=1
        for t in x["tags"]: tag[t]+=1
        if d: bad.append((k,x["tags"],d[:6]))
    print(dict(c)); print("cases by trait:",dict(sorted(tag.items())));  [print(z) for z in bad[:25]]
    errs=collections.Counter(x["err"][-90:] for x in a.values() if "err" in x); print("errors:",errs.most_common(5)); sys.exit()
tree,lo,hi,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]); here=os.path.dirname(os.path.abspath(__file__))
os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components",tree+"/tests"]
import contextlib,io,hashlib,dataclasses
from dataclasses import replace
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import golden
from heatpump_optimizer import zone_physics as zp, cop_law, emitters as em
from heatpump_optimizer.thermal_model import WeatherSeries
from heatpump_optimizer.valve_store import SecondSource
from heatpump_optimizer.zone_groups import legacy_zone_groups, zone_arrays
class Derate:
    def factor(self,outdoor,humidity): return 0.85 if -5<outdoor<5 else 1.0
MAP=cop_law.CopMap((-15.0,-5.0,2.0,7.0,15.0),(30.0,40.0,50.0,60.0),((2.9,3.4,3.9,4.6,5.4),(2.3,2.8,3.2,3.8,4.4),(1.8,2.2,2.6,3.0,3.5),(1.4,1.7,2.0,2.4,2.8)),False)
def groups(p,k,bypass):
    g=list(legacy_zone_groups(p)); new=[replace(g[j%len(g)],group_id=f"g{j}",adjacency=()) for j in range(k)]
    if bypass: new[1]=replace(new[1],bypasses_valve=True)
    return tuple(new)
res={}
for seed in range(lo,hi):
    r=np.random.default_rng([20270101,seed]); tags=[]; pick=lambda p,t: bool(r.random()<p) and (tags.append(t) or True)
    l=float(r.choice([10,15,20,35,35,60,100,200,500,750])); tags.append(f"{l:.0f} l")
    cfg={"mixing_valve_mode":"manual","buffer_max_temperature":float(r.choice([40,55,70,90])),"buffer_tank_volume":l}
    st={"buffer_tank_temperature":float(r.uniform(16,72))}
    kind=r.choice(["one","two","joined","4way","shunt","upper","combi"],p=[.3,.25,.12,.08,.08,.09,.08]); tags.append(str(kind))
    if kind in("two","joined","4way"): cfg|={"wood_tank_top_entity":"sensor.wood_top","wood_tank_volume":float(r.choice([100,300,500,1500]))}; st["wood_tank_temperature"]=float(r.uniform(18,95.5))
    if kind=="joined": cfg|={"tank_coupling":"joined","pump_inlet":"joining_pipe"}
    if kind=="4way": cfg["topology_layout"]="two_tank_4way"
    if kind=="shunt": cfg["topology_layout"]="slab_shunt"
    if kind=="upper": cfg["topology_layout"]="valve_upper_direct_slab"
    dhw=pick(.3,"hot water") or kind=="combi"
    if kind=="combi": cfg|={"dhw_enabled":True,"combi_store":str(r.choice(["layered","uniform","tank_in_tank"])),"buffer_tank_volume":float(r.choice([300,500]))}
    two=not pick(.25,"one zone")
    if pick(.15,"duty cycling"): cfg["compressor_modulation"]="on_off"
    try:
        b=golden.make(two_zone=two,dhw=dhw,config_overrides=cfg,state_overrides=st); m=b["optimizer"].model; n=len(b["outdoor"]); s=b["state"]
        if two and pick(.25,"three zones" ): m.params=replace(m.params,zone_groups=groups(m.params,int(r.choice([2,3,4])),pick(.4,"zone round the valve")))
        if two and not m.params.zone_groups and pick(.2,"bent"): m.params=replace(m.params,upper_floor_emitter="radiators",zone_emitters=(("upper",(em.Emitter("fan_convectors"),em.Emitter("radiators"))),))
        ch={}
        if pick(.25,"COP map"): ch["cop_map"]=MAP
        if pick(.25,"derate"): ch["defrost_derate"]=Derate()
        if pick(.35,"outlet ceiling"): ch|={"pump_max_outlet_c":float(r.choice([35,42,50,60])),"charge_offset_space_k":float(r.choice([0,5]))}
        if pick(.2,"curve shift"): ch["valve_curve_shift_k"]=float(r.uniform(-4,4))
        if pick(.2,"part load"): ch["cop_partload_derate"]=.25
        if pick(.15,"no lift law"): ch["cop_flow_carnot"]=False
        src=kind in("one","shunt","upper") and pick(.25,"second source")
        if src: ch["second_source"]=True
        for k,v in ch.items(): assert hasattr(m.params,k),k; setattr(m.params,k,v)
        p=m.params; kw={}
        if pick(.35,"free heat"): kw["external_heat_kw"]=np.where(np.arange(n)%40<14,float(r.uniform(1,14)),0.0)
        if src: kw["second_source"]=SecondSource(capacity_kw=np.where(np.arange(n)%16<8,3.0,0.0),hold_temp_c=45.0 if r.random()<.4 else None,design_spread_k=5.0)
        if pick(.2,"charge below"): kw["store_below_kw"]=np.where(np.arange(n)%30<4,float(r.uniform(.5,5)),0.0)
        w=WeatherSeries(outdoor_temps=b["outdoor"]+float(r.choice([-25,-12,0,0,10])),wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],humidity=np.full(n,90.0),**kw)
        mx=p.max_electrical_power
        qs=[np.repeat(r.random(n//6+1)<.45,6)[:n]*mx*.7,np.full(n,.25*mx),np.where(r.random(n)<.3,mx*r.random(n),0.0),np.zeros(n),np.full(n,mx)]
        Ps=[np.vstack([q,q+np.eye(n)*1e-4*np.where(q>=mx,-1,1)[:,None]]) for q in qs]
        h={}; eat=lambda name,d: [h.__setitem__(f"{name}.{k}",hashlib.sha256(np.asarray(v).tobytes()).hexdigest()[:12] if v is not None else None) for k,v in dict(d).items()]
        for i,P in enumerate(Ps[:3]): eat(f"full{i}",m.simulate_trajectory_batch(s,P,w,full_tracks=True))
        big=m.simulate_trajectory_batch(s,np.concatenate(Ps),w,full_tracks=False); eat("beside",big)
        alone=dict(m.simulate_trajectory_batch(s,Ps[2],w,full_tracks=False)); big=dict(big); k=sum(len(P) for P in Ps[:2])
        for f in alone:
            if alone[f] is not None: assert np.array_equal(big[f][k:k+len(Ps[2])],alone[f],equal_nan=True),"a batch reads its neighbours: "+f
        tags.append("sub-steps>=9" if zp.nzone_substeps(p,zone_arrays(p.zones),.25,zp.two_tank_active(p,s))>=9 else "sub-steps<9")
        t=s; tr=[]
        for i in range(30):
            t=m.simulate_step(t,float(Ps[2][0,i]),float(w.outdoor_temps[i]),wind_speed=float(b["wind"][i]),precipitation=float(b["rain"][i]),solar_radiation=float(b["solar"][i]),dt_hours=.25); tr.append([float(x) for x in dataclasses.astuple(t) if isinstance(x,float)])
        h["steps"]=hashlib.sha256(np.array(tr).tobytes()).hexdigest()[:12]
        res[str(seed)]={"tags":tags,"h":h}
    except Exception as e: res[str(seed)]={"err":type(e).__name__+": "+str(e)[:200],"tags":tags}
json.dump(res,open(out,"w")); print(len(res),sum("err" in v for v in res.values()))
