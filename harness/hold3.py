"""hold3.py N SEED: is the house held at 21.0 C at the valve curve, straight and bent? Huge tank (at the curve for a direct slab, else 80 C), constant weather, walked by the engine until it stands."""
from rh import *
from heatpump_optimizer.zone_groups import zone_arrays, zone_loss
import collections
N,seed=int(sys.argv[1]),int(sys.argv[2]); rows=collections.defaultdict(list); err=collections.Counter()
for t in range(N):
    rng=np.random.default_rng([seed,t])
    try:
        label,p=house(rng,("manual","direct","wood"),bent=.6); label=("groups" if p.nzone_active else label.split(",")[0])+","+label.split(",")[1]
        from dataclasses import replace
        p=replace(p,buffer_tank_volume=5e10,wood_tank_volume=5e10,mixing_valve_target=21.0,buffer_max_temp=95.,emitter_open_part=float(rng.choice([1.,.6]))); m=tm.ThermalModel(p); out=float(rng.choice([-15.,-5.,5.])); wind=float(rng.choice([0.,6.]))
        ul=zone_loss(m,[wind],[0.]); flow=float(np.ravel(vs.nzone_flow_set(p,ul,[out],None))[0])
        if flow<=21.01 : rows[label+" (gains hold it)"].append((0.,t)); continue
        if flow>78 : rows[label+" (curve over 78 C)"].append((0.,t)); continue
        tank=flow if "direct" in label else 80.; p=replace(p,buffer_room_current=tank,tank_room_temp=tank); m=tm.ThermalModel(p)  # the store stands in its own temperature: it does not cool
        s=state(rng,p,tank=tank); n=1500; T=[]
        for part in range(6):
            w=tm.WeatherSeries(outdoor_temps=np.full(n,out),wind_speeds=np.full(n,wind))
            b=m.simulate_trajectory_batch(s,np.zeros((1,n)),w,dt_hours=1.0); z=zone_arrays(p.zones); a=b["zone_air"][0,:,-1]; mean=float(a@z.area_share/z.area_share.sum()); T.append(mean)
            if part and abs(T[-1]-T[-2])<1e-5: break
            from heatpump_optimizer.zone_physics import end_state; s=end_state(s,b,w)
        rows[label+(" bent" if p.emitter_evidence and not p.nzone_active and em.house_emitters(p).bend else " straight")].append((mean-21.0,t))
    except Exception as e: err[f"{type(e).__name__} {str(e)[:110]}"]+=1
for k in sorted(rows,key=lambda k:-max(abs(x[0]) for x in rows[k])):
    w=max(rows[k],key=lambda x:abs(x[0])); print(f"{k:50s} n {len(rows[k]):3d} over 0.05 K {sum(abs(x[0])>.05 for x in rows[k]):3d} worst {w[0]:+.4f} K (seed {w[1]})")
print("houses",sum(map(len,rows.values())),"errors",dict(err))
