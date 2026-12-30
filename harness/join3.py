"""join3.py N SEED: lone steps (prepared plant) walked 12 steps against the batch, alone and as one of three rows, over the axes the judges' generators leave out:
wood tank (own, joined), second source, bent evidence, curve shift, pump options (part load, outlet limit, charge offset, weather curve, humidity), valve targets, wind that changes.
And: without a valve, does the pump's heat move when only the tank's temperature does?"""
from rh import *
from dataclasses import replace
import collections
N,seed=int(sys.argv[1]),int(sys.argv[2]); worst=collections.defaultdict(lambda:[0,0.,0.,'']); err=collections.Counter(); tankread=0.; nv=0
for t in range(N):
    rng=np.random.default_rng([seed,t]); U=lambda a,b: float(rng.uniform(a,b)); B=lambda q: rng.random()<q
    try:
        label,p=house(rng); more={}
        if B(.4): more["cop_partload_derate"]=U(.05,.3)
        if B(.4): more["pump_max_outlet_c"]=U(38,60)
        if B(.4): more["charge_offset_space_k"]=U(1,8)
        if B(.4): more.update(flow_curve_cop=True)
        if B(.3): more["valve_curve_shift_k"]=U(-2,4)
        if B(.3): more["cop_flow_carnot"]=True
        p=replace(p,**more); m=tm.ThermalModel(p); s=state(rng,p); n=12; dt=float(rng.choice([1/12,.25,.5,1.])); valved=p.mixing_valve_mode!="none"
        src=vs.SecondSource(capacity_kw=np.where(rng.random(n)<.5,U(.5,3),0.),design_spread_k=10.) if valved and B(.4) else None
        w=tm.WeatherSeries(outdoor_temps=rng.uniform(-15,10,n),wind_speeds=rng.choice([0.,5.],n),precipitation=rng.choice([0.,1.],n),solar_radiation=rng.choice([0.,200.],n),humidity=rng.uniform(60,100,n) if B(.5) else None,
            external_heat_kw=rng.choice([0.,2.],n) if B(.4) else None,room_heat_kw=rng.uniform(0,.6,(n,2)) if B(.4) else None,second_source=src)
        vt=rng.choice([20.,21.,23.],n) if valved and B(.4) else None
        q=rng.uniform(0,p.max_electrical_power,(3,n))*(rng.random((3,n))<.7); q[1,:5]=q[0,:5]
        one=m.simulate_trajectory_batch(s,q[:1],w,dt_hours=dt,valve_targets=vt); three=m.simulate_trajectory_batch(s,q,w,dt_hours=dt,valve_targets=vt)
        e_row=max(float(np.abs(one[k][0]-three[k][0]).max()) for k in("room","slab","buffer","refused","zone_air","zone_slab","wood") if one[k] is not None)
        x=s; e_step=0.
        for i in range(n):
            x=m.simulate_step(x,q[0,i],float(w.outdoor_temps[i]),float(w.wind_speeds[i]),float(w.precipitation[i]),float(w.solar_radiation[i]),dt,0. if w.external_heat_kw is None else float(w.external_heat_kw[i]),None if vt is None else float(vt[i]),
                None if w.humidity is None else float(w.humidity[i]),source=None if src is None else src.at(i),room_heat_kw=None if w.room_heat_kw is None else tuple(w.room_heat_kw[i]))
            g=[abs(x.room_temperature-one["room"][0,i+1]),abs(x.buffer_tank_temperature-one["buffer"][0,i+1]),abs(x.slab_temperature-one["slab"][0,i+1]),abs(m._step_buffer_refused-one["refused"][0,i])]
            if one["wood"] is not None: g.append(abs(x.wood_tank_temperature-one["wood"][0,i+1]))
            if x.zone_temperatures is not None: g+= [float(np.abs(np.array(x.zone_temperatures)-one["zone_air"][0,:,i+1]).max())]
            e_step=max(e_step,*map(float,g))
        if not valved:
            nv+=1; h=[m.simulate_trajectory_batch(replace(s,buffer_tank_temperature=T),q[:1],w,dt_hours=dt) for T in(12.,62.)]; tankread=max(tankread,float(np.abs(h[0]["room"]-h[1]["room"]).max()),float(np.abs(h[0]["refused"]-h[1]["refused"]).max()))
        v=worst["groups" if p.nzone_active else label.split(" ")[0].rstrip(",") , label.split(", ")[1]]; v[0]+=1
        if e_step>v[1]: v[1],v[3]=e_step,f"seed {t}"
        v[2]=max(v[2],e_row)
    except Exception as e: err[f"{type(e).__name__} {str(e)[:120]}"]+=1
for k in sorted(worst): v=worst[k]; print(f"{' '.join(k):18s} n {v[0]:4d} worst step-batch {v[1]:.2e} {v[3]:10s} row alone-row of three {v[2]:.2e}")
print("houses",sum(v[0] for v in worst.values()),"without a valve",nv,"rooms or refusal moved by the tank alone",tankread,"errors",dict(err))
