"""Equality to the bit and time, two trees, over houses and option rows: eq2.py <tree> <out.pkl>; eq2.py --cmp a b"""
import sys,pickle,numpy as np
if sys.argv[1]=="--cmp":
    a,b=(pickle.load(open(f,"rb")) for f in sys.argv[2:4]); bad=0
    for c in a:
        x,y=a[c],b[c]
        if isinstance(x,str) or isinstance(y,str): print(c,str(x)[:90],"|",str(y)[:90]); bad+=1; continue
        diff=[(i,k) for i,(r,s) in enumerate(zip(x[0],y[0])) for k in r if (r[k] is None)!=(s[k] is None) or (r[k] is not None and not np.array_equal(r[k],s[k]))]
        bad+=bool(diff); print(f"{c:40s} n_sub {x[2]} {'EQUAL' if not diff else 'DIFFERS '+str(sorted({k for _,k in diff}))+str(len(diff))} {x[1]:6.2f} -> {y[1]:6.2f} ms/batch x{x[1]/y[1]:.2f}")
    print("cases",len(a),"bad",bad); sys.exit()
tree,outf=sys.argv[1:3]; sys.argv=["x",tree,"-"]; sys.path.insert(0,__file__.rsplit("/",1)[0]); import solve,time,dataclasses
from heatpump_optimizer.thermal_model import WeatherSeries
from heatpump_optimizer import zone_physics as zp
from heatpump_optimizer.valve_store import SourceStep,SecondSource
rows={}
for h in("valve_storage_small_tank","valve_storage_small_tank@100","valve_storage","valve_upper_direct_slab","valve_upper_direct_slab@60","wood_two_tank","wood_two_tank@35"): rows[h]=(h,{})
S="valve_storage_small_tank@60"
rows|={"offset+outlet":(S,dict(charge_offset_space_k=5.0,pump_max_outlet_c=50.0)),"partload":(S,dict(cop_partload_derate=.25)),"shift":(S,dict(valve_curve_shift_k=3.0)),
 "low ceiling":(S,dict(buffer_max_temp=38.0)),"no carnot":(S,dict(cop_flow_carnot=False)),"deep cold low cop":(S,dict(cop_nominal=1.6)),"one zone":(S,dict(two_zone_enabled=False)),
 "joined tanks":("wood_two_tank@100",dict(tank_coupling="joined",pump_inlet="joining_pipe")),"cool wood":("wood_two_tank@100",{"!wood":31.0}),"hot wood":("wood_two_tank@100",{"!wood":89.0}),"ext heat":("wood_two_tank@100",{"!ext":8.0}),"ext heat one tank":(S,{"!ext":4.0}),
 "below":(S,{"!below":1.0}),"cold tank":(S,{"!tank":18.0}),"hot tank":(S,{"!tank":74.0}),"default ceilings wood":("wood_two_tank@35",{"!wood":40.0})}
out={}
for name,(h,ch) in rows.items():
    try:
        b=solve.build(h); model=b["optimizer"].model; p=model.params; st=b["state"]; n=len(b["outdoor"]); kw={}
        for k,v in ch.items():
            if k[0]!="!": assert hasattr(p,k),k; setattr(p,k,v)
        if "!wood" in ch: st=dataclasses.replace(st,wood_tank_temperature=ch["!wood"])
        if "!tank" in ch: st=dataclasses.replace(st,buffer_tank_temperature=ch["!tank"])
        if "!ext" in ch: kw["external_heat_kw"]=np.where(np.arange(n)%40<14,ch["!ext"],0.0)
        if "!below" in ch: kw["store_below_kw"]=np.where(np.arange(n)%30<4,ch["!below"],0.0)
        w=WeatherSeries(outdoor_temps=b["outdoor"]-(25 if "deep" in name else 0),wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],**kw); mx=p.max_electrical_power
        rng=np.random.default_rng(7)
        bases=[np.zeros(n),np.full(n,mx),np.where(rng.random(n)<.5,0,mx*rng.random(n)),np.repeat(rng.random(n//8+1)<.4,8)[:n]*mx*.8,np.full(n,.3*mx)]
        Ps=[np.vstack([q,q+np.eye(n)*1e-4*np.where(q>=mx,-1,1)[:,None]]) for q in bases]
        go=lambda full:[dict(model.simulate_trajectory_batch(st,P,w,full_tracks=full)) for P in Ps]
        res=go(True)+go(False)+[dict(model.simulate_trajectory_batch(st,P[:1],w)) for P in Ps]
        ts=[]
        for _ in range(4): t=time.process_time(); go(False); ts.append((time.process_time()-t)/5e-3)
        # the single step against the walk
        s=st; track=[]
        for i in range(24):
            s=model.simulate_step(s,float(Ps[2][0,i]),float(w.outdoor_temps[i]),wind_speed=float(b["wind"][i]),precipitation=float(b["rain"][i]),solar_radiation=float(b["solar"][i]),dt_hours=.25); track.append([s.room_temperature,s.buffer_tank_temperature])
        res.append({"steps":np.array(track)})
        out[name]=(res,min(ts),zp.nzone_substeps(p,zp.zone_arrays(p.zones),.25,zp.two_tank_active(p,st)))
    except Exception as e:
        import traceback; out[name]=repr(e)+traceback.format_exc()[-200:]
pickle.dump(out,open(outf,"wb"))
