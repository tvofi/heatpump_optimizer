"""Reviewer's equality and time per gradient batch over kinds of house the note leaves out: kinds.py <tree> <out.pkl>; kinds.py --cmp <a> <b>"""
import sys,os,pickle
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import numpy as np
if sys.argv[1]=="--cmp":
    a,b=(pickle.load(open(f,"rb")) for f in sys.argv[2:4])
    for k in a:
        x,y=a[k],b[k]
        if isinstance(x,str) or isinstance(y,str): print(f"{k:34s} ERR {str(x)[-160:]} | {str(y)[-160:]}"); continue
        bad=sorted({n for r,s in zip(x[0],y[0]) for n in r if (r[n] is None)!=(s[n] is None) or (r[n] is not None and not np.array_equal(np.asarray(r[n]),np.asarray(s[n]),equal_nan=True))})
        print(f"{k:34s} n_sub {x[3]:2d} binds {x[2]} {'EQUAL' if not bad else 'DIFFERS '+str(bad)} {x[1]:6.2f} -> {y[1]:6.2f} ms/batch, x{x[1]/y[1]:.2f} | four starts {x[4]:6.1f} -> {y[4]:6.1f} x{x[4]/y[4]:.2f}")
    sys.exit()
tree,out=sys.argv[1:3]; os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components",tree+"/tests"]
import contextlib,io,time,traceback,dataclasses
from dataclasses import replace
with contextlib.redirect_stdout(io.StringIO()): import golden
from heatpump_optimizer import zone_physics as zp, cop_law, emitters as em
from heatpump_optimizer.thermal_model import WeatherSeries
from heatpump_optimizer.valve_store import SecondSource
from heatpump_optimizer.zone_groups import legacy_zone_groups
S,W="valve_storage_small_tank","wood_two_tank"
class Derate:
    def factor(self,outdoor,humidity): return 0.85 if -5<outdoor<5 else 1.0
MAP=cop_law.CopMap((-15.0,-5.0,2.0,7.0,15.0),(30.0,40.0,50.0,60.0),((2.9,3.4,3.9,4.6,5.4),(2.3,2.8,3.2,3.8,4.4),(1.8,2.2,2.6,3.0,3.5),(1.4,1.7,2.0,2.4,2.8)),False)
def groups(p,k=3,bypass=False):
    g=list(legacy_zone_groups(p)); new=[replace(g[j%len(g)],group_id=f"g{j}") if hasattr(g[0],"group_id") else replace(g[j%len(g)]) for j in range(k)]
    f=[n.name for n in dataclasses.fields(g[0])]; key=next(n for n in f if n in("zone_id","id","name","key","group_id","slug"))
    new=[replace(n,**{key:f"g{j}","adjacency":()}) for j,n in enumerate(new)]
    if bypass: new[1]=replace(new[1],bypasses_valve=True)
    return tuple(new)
KINDS={"three groups":(S,100,{"*groups":(3,False)},{}),"three groups, one round the valve":(S,100,{"*groups":(3,True)},{}),"three groups, two tanks":(W,100,{"*groups":(3,False)},{}),
"bent emitters":(S,60,{"*bend":1},{}),"bent emitters, two tanks":(W,60,{"*bend":1},{}),"COP map":(S,35,{"cop_map":MAP},{}),"COP map, two tanks":(W,100,{"cop_map":MAP},{}),
"learned derate":(S,35,{"defrost_derate":Derate()},{}),"learned derate, two tanks":(W,100,{"defrost_derate":Derate()},{}),
"second source":(S,60,{"second_source":True},{"src":3.0}),"second source that holds":(S,60,{"second_source":True},{"src":3.0,"hold":45.0}),
"outlet ceiling, no offset":(S,60,{"pump_max_outlet_c":45.0,"charge_offset_space_k":0.0},{}),"outlet ceiling 40, offset 5":(S,35,{"pump_max_outlet_c":40.0,"charge_offset_space_k":5.0},{}),
"ceiling 40, two tanks":(W,100,{"pump_max_outlet_c":40.0,"charge_offset_space_k":5.0},{}),"joined, 35 l":(W,35,{"tank_coupling":"joined","pump_inlet":"joining_pipe"},{}),
"tank at room warmth, 35 l":(S,35,{},{"tank":20.5}),"pump off all day, 35 l":(S,35,{},{"off":1}),"two tanks, pump off, 35 l":(W,35,{},{"off":1}),"two tanks, cool wood, 60 l":(W,60,{},{"wood":30.0}),"two tanks, wood on the curve, 60 l":(W,60,{},{"wood":36.0}),
"two tanks, wood at its ceiling":(W,60,{},{"wood":94.5,"ext":12.0}),"large ceiling refusal, 35 l":(S,35,{"buffer_max_temp":36.0},{"full":1}),"750 l":(S,750,{},{}),"one tank 35 l":(S,35,{},{}),"one tank 100 l":(S,100,{},{}),"two tanks 35 l":(W,35,{},{}),"two tanks 100 l":(W,100,{},{}),"two tanks 750 l":(W,750,{},{}),"wood coil":("wood_coil",100,{},{}),"upper valved, slab direct, 60 l":("valve_upper_direct_slab",60,{},{})}
res={}
if len(sys.argv)>3: KINDS={k:v for k,v in KINDS.items() if sys.argv[3] in k}
for name,(case,lit,ch,st) in KINDS.items():
    try:
        spec=dict(golden.SCENARIOS[case]); spec["config_overrides"]={**spec["config_overrides"],"buffer_tank_volume":float(lit)}
        b=golden.make(**spec); m=b["optimizer"].model; n=len(b["outdoor"]); s=b["state"]
        for k,v in ch.items():
            if k=="*groups": m.params=replace(m.params,zone_groups=groups(m.params,*v));
            elif k=="*bend": m.params=replace(m.params,upper_floor_emitter="radiators",zone_emitters=(("upper",(em.Emitter("fan_convectors"),em.Emitter("radiators"))),))
            else:
                assert hasattr(m.params,k),k; setattr(m.params,k,v)
        p=m.params
        if "tank" in st: s=replace(s,buffer_tank_temperature=st["tank"])
        if "wood" in st: s=replace(s,wood_tank_temperature=st["wood"])
        kw={}
        if "ext" in st: kw["external_heat_kw"]=np.where(np.arange(n)%40<20,st["ext"],0.0)
        if "src" in st: kw["second_source"]=SecondSource(capacity_kw=np.where(np.arange(n)%16<8,st["src"],0.0),hold_temp_c=st.get("hold"),design_spread_k=5.0)
        w=WeatherSeries(outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],humidity=np.full(n,90.0),**kw)
        mx=p.max_electrical_power; r=np.random.default_rng(20270101)
        plans=[np.repeat(r.random(n//6+1)<.45,6)[:n]*mx*.7,np.full(n,.25*mx),np.where(r.random(n)<.3,mx*r.random(n),0.0)]
        if "off" in st: plans=[np.zeros(n)]
        if "full" in st: plans=[np.full(n,mx)]
        Ps=[np.vstack([q,q+np.eye(n)*1e-4*np.where(q>=mx,-1,1)[:,None]]) for q in plans]
        many=np.concatenate(Ps*2)  # the starts of several descents in one batch
        go=lambda full:[dict(m.simulate_trajectory_batch(s,P,w,full_tracks=full)) for P in Ps]
        R=go(True)+go(False)+[dict(m.simulate_trajectory_batch(s,many,w,full_tracks=False))]
        one=[dict(m.simulate_trajectory_batch(s,P[5:6],w)) for P in Ps]
        for a_,o in zip(R,one): assert all(o[k] is None or np.array_equal(o[k][0],a_[k][5]) for k in("room","buffer","wood")), "a row alone differs from the row in its batch"
        ends=dict(R[-1]); assert all(ends[k] is None or np.array_equal(ends[k][:len(Ps[0])],R[len(Ps)][k]) for k in("room","buffer","wood")), "a row in six batches differs"
        ts=[]
        for _ in range(4): t=time.process_time(); go(False); ts.append((time.process_time()-t)*1e3/len(Ps))
        four=np.concatenate([P*(1-1e-3*k) for k in range(4) for P in Ps[:1]]); tf=[]
        for _ in range(3): t=time.process_time(); m.simulate_trajectory_batch(s,four,w,full_tracks=False); tf.append((time.process_time()-t)*1e3)
        ref=sum(float(np.sum(x["refused"]>0)) for x in R[:len(Ps)]) if "refused" in R[0] and R[0]["refused"] is not None else -1
        from heatpump_optimizer.zone_groups import zone_arrays
        res[name]=(R,min(ts),int(ref),zp.nzone_substeps(p,zone_arrays(p.zones),.25,zp.two_tank_active(p,s)),min(tf))
    except Exception: res[name]=traceback.format_exc()
pickle.dump(res,open(out,"wb"))
