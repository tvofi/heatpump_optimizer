"""balance3.py N SEED: two days of N random houses walked by the engine with MY pump heat, 2 min steps; the books are kept here from the published tracks.
stored = sum(C T) of air, slabs, tank, wood tank. Loss to outdoors by the trapezoid; standing losses as the engine integrates them (start of step).
LEAK=kW plants a leak the books must show; NORM is the heat turned over."""
from rh import *
from heatpump_optimizer.zone_physics import simulate_nzone, parted
from heatpump_optimizer.zone_groups import zone_arrays, zone_temperatures, zone_loss
import collections, time
N,seed=int(sys.argv[1]),int(sys.argv[2]); LEAK=float(os.environ.get('LEAK','0')); worst=collections.defaultdict(lambda:[0,0.,0.,0.,""]); err=collections.Counter()
for t in range(N):
    rng=np.random.default_rng([seed,t]); U=lambda a,b: float(rng.uniform(a,b))
    try:
        label,p=house(rng); m=tm.ThermalModel(p); s=state(rng,p); dt=1/30; n=1440; h=np.arange(n)*dt
        src=vs.SecondSource(capacity_kw=np.where((h%24>6)&(h%24<9),U(.5,3),0.),design_spread_k=10.) if p.mixing_valve_mode!="none" and rng.random()<.4 else None
        out=U(-15,8)+4*np.sin(h/24*2*np.pi); ext=np.where((h%24>17)&(h%24<21),U(0,3),0.) if rng.random()<.5 else np.zeros(n)
        room=np.tile([U(0,.5),U(0,.5)],(n,1)) if rng.random()<.4 else None
        q=np.where(np.sin(h/3+np.array([[0.],[1.3]]))>0,U(2,9),0.)
        w=tm.WeatherSeries(outdoor_temps=out,wind_speeds=np.full(n,U(0,8)),precipitation=np.zeros(n),solar_radiation=300*np.maximum(0,np.sin((h%24-6)/12*np.pi)),external_heat_kw=ext,room_heat_kw=room,second_source=src)
        r=simulate_nzone(m,s,lambda i,tank,rows:q[rows,i],w,q.shape,dt,limits=vs.direct_limits(p,dt),apart=parted(q))
        z=zone_arrays(p.zones); ul=zone_loss(m,w.wind_speeds.tolist(),w.precipitation.tolist())
        cb,cw=vs.buffer_capacity(p),p.wood_tank_thermal_mass; two=vs.two_tank_active(p,s)
        E=np.einsum("k,bkn->bn",z.c_air,r.air)+np.einsum("k,bkn->bn",np.where(z.is_slab,z.c_slab,0.),r.slab)+cb*r.buffer+(cw*r.wood if two else 0.)
        air=(r.air[:,:,1:]+r.air[:,:,:-1])/2; lossk=np.einsum("nk,bkn->bn",ul,air-out)
        free=np.array([m.compute_solar_gain(x) for x in w.solar_radiation])*z.solar_share.sum()+p.internal_gains*z.area_share.sum()+(0 if room is None else room.sum(1))
        bl=vs.buffer_loss_kw(p,(r.buffer[:,:-1]+r.buffer[:,1:])/2 if p.mixing_valve_mode!="none" else r.buffer[:,:-1]); wl=p.wood_tank_heat_loss_coefficient*((r.wood[:,:-1]+r.wood[:,1:])/2-p.tank_room_temp) if two else 0.
        net=q+ext+free+r.source-lossk-bl-wl-r.refused-r.wood_refused+LEAK
        res=np.abs(E[:,-1]-E[:,0]-net.sum(1)*dt).max(); norm=float((q+ext).sum(1).max()*dt)
        hidden=0. if two or s.wood_tank_temperature is None else 1.
        k=("groups" if p.nzone_active else label.split(",")[0].replace(" ev",""))+","+label.split(",")[1]+(" +src" if src is not None and vs.source_lifts(p,True,two) and p.mixing_valve_mode!="none" else "")
        w_=worst[k]; w_[0]+=1
        if res>w_[1]: w_[1:]=[float(res),float(res/norm),float(r.refused.sum()*dt),f"seed {t}"]
    except Exception as e: err[f"{type(e).__name__} {str(e)[:110]}"]+=1
tot=max(v[1] for v in worst.values())
for k in sorted(worst,key=lambda k:-worst[k][1]): v=worst[k]; print(f"{k:44s} n {v[0]:3d} worst residual {v[1]:.4f} kWh in 48 h ({100*v[2]:.3f} % of the heat) refused {v[3]:.1f} {v[4]}")
print("houses",sum(v[0] for v in worst.values()),"worst",round(tot,4),"errors",dict(err))
