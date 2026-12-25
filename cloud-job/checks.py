"""Plain-arithmetic setup checks: 14 made-up days per house, with sensor noise, then the same with one thing wrong.
Counts false alarms on right set-ups and hits on wrong ones. No language model anywhere."""
from simrun import *; from houses import H,CLIM
rng=np.random.default_rng(1)
def series(cfg,clim,days=14,seed=0):
    rng=np.random.default_rng(seed); p,o=mk(cfg); m=ThermalModel(p); W=weather(clim,START); n=days*96
    drift=np.repeat(rng.normal(0,2.5,days),96); out=np.tile(W[0],days)+drift+rng.normal(0,.3,n)
    s=ThermalState(room_temperature=21,slab_temperature=23,outdoor_temperature=float(out[0]),upper_floor_temperature=21,lower_floor_temperature=21,dhw_temperature=50,buffer_tank_temperature=38,wood_tank_temperature=40. if p.wood_tank_configured else None,dhw_hours_since_legionella=20.)
    onoff=cfg.get("compressor_modulation")=="on_off"; sp=False; dh=False; R={k:[] for k in("indoor","outdoor","tank","elec","heat","dhwmode","supply","return")}
    M,L=p.max_electrical_power,p.min_electrical_power
    for i in range(n):
        hr=(i%96)/4; room=min(s.upper_floor_temperature,s.lower_floor_temperature) if p.two_zone_enabled else s.room_temperature
        if p.dhw_enabled: dh=True if s.dhw_temperature<p.dhw_min_temp else False if s.dhw_temperature>=p.dhw_setpoint-1 else dh
        sp=True if room<20.7 else False if room>21.3 else sp
        pd=(.8*M if not onoff else M) if dh else 0.; ps=0. if dh else (M if onoff else float(np.clip((21.4-room)*M,L,M))) if sp else 0.
        w=WeatherSeries(outdoor_temps=out[i:i+1],wind_speeds=np.tile(W[1],days)[i:i+1],precipitation=np.tile(W[2],days)[i:i+1],solar_radiation=np.tile(W[3],days)[i:i+1])
        if p.dhw_enabled: r=m.simulate_trajectory_with_dhw(initial_state=s,space_power_schedule=np.array([ps]),dhw_power_schedule=np.array([pd]),weather=w,step_hours=np.array([hr]),dt_hours=.25)
        else: r=m.simulate_trajectory(initial_state=s,power_schedule=np.array([ps]),weather=w,dt_hours=.25)
        v=[float(np.asarray(x)[-1]) for x in (r[:6] if p.dhw_enabled else r[:5])]
        cop=m.compute_cop_dhw(out[i],s.dhw_temperature) if dh else m.compute_cop(out[i]); q=(ps+pd)*cop
        t0=s.dhw_temperature
        s=dataclasses.replace(s,room_temperature=v[0],slab_temperature=v[1],upper_floor_temperature=v[2],lower_floor_temperature=v[3],dhw_temperature=v[4] if p.dhw_enabled else 50.,buffer_tank_temperature=v[5] if p.dhw_enabled else v[4],outdoor_temperature=float(out[i]))
        ret=s.slab_temperature+rng.normal(0,.2)
        for k,x in zip(R,(room+rng.normal(0,.1),out[i],s.dhw_temperature+rng.normal(0,.2),ps+pd,q,float(dh),ret+q/1.2+rng.normal(0,.2),ret)): R[k].append(round(x,2))
    return {k:np.array(v) for k,v in R.items()}
def checks(R,cfg):
    p,_=mk(cfg); f={}; on=R["elec"]>.1
    a,b=R["indoor"],R["outdoor"]
    ht=on&(R["dhwmode"]==0)
    if ht.sum()>20 and np.median((a-b)[ht])<0: f["indoor and outdoor look swapped"]=1
    if on.sum()>20 and np.median((R["supply"]-R["return"])[on])<0: f["supply and return look swapped"]=1
    for k in("indoor","outdoor")+(("tank",) if p.dhw_enabled else ()):
        if len(set(R[k][-192:]))==1: f[k+" sensor stands still"]=1
    if p.dhw_enabled:
        if np.median(R["tank"])<30: f["tank sensor is not a hot-water tank"]=1
        T=R["tank"]; d=(R["dhwmode"][1:]>0)&(R["dhwmode"][:-1]>0); run=0;caps=[];i=0
        while i<len(d):
            if d[i]:
                j=i
                while j<len(d) and d[j]: j+=1
                rise=T[j]-T[i]
                if rise>4: caps.append(R["heat"][i+1:j+1].sum()*.25/rise)
                i=j
            else: i+=1
        if len(caps)>=5:
            v=np.median(caps)/.001163; f["_vol"]=v; ent=p.buffer_tank_volume if p.combi_tank_active else p.dhw_tank_volume
            if not .6<v/ent<1.67: f["tank size does not fit"]=1
    if on.any():
        top=np.percentile(R["elec"][on],99); 
        if top<.7*p.max_electrical_power and np.mean(a<20.5)>.2: f["pump never reaches its entered power"]=1
        if top>1.15*p.max_electrical_power: f["pump draws more than entered"]=1
        mid=np.mean((R["elec"][on]>1.2*np.min(R["elec"][on]))&(R["elec"][on]<.75*top)); f["_mid"]=mid
        if cfg.get("compressor_modulation")=="on_off" and mid>.3: f["pump modulates"]=1
    return f
if __name__=="__main__":
    fa=tot=0; hit={}
    for hn,cfg in H.items():
        no=hn.split()[0]
        for seed in range(3):
            clim=["winter_cold","winter_mild","shoulder"][seed]; R=series(cfg,clim,seed=seed); f=checks(R,cfg); tot+=1; al=[k for k in f if k[0]!="_"]
            fa+=bool(al); print(no,clim,"ALARM" if al else "quiet",al,{k:round(float(v),2) for k,v in f.items() if k[0]=="_"},flush=True)
            p,_=mk(cfg); bad={"indoor/outdoor swapped":({**R,"indoor":R["outdoor"],"outdoor":R["indoor"]},cfg),"supply/return swapped":({**R,"supply":R["return"],"return":R["supply"]},cfg),
              "dead indoor sensor":({**R,"indoor":np.full(len(R["indoor"]),21.)},cfg),"pump power entered 2x":(R,{**cfg,"heat_pump_max_power":2*p.max_electrical_power}),"pump power entered half":(R,{**cfg,"heat_pump_max_power":.5*p.max_electrical_power})}
            if p.dhw_enabled: 
                bad["tank sensor on an outdoor pipe"]=({**R,"tank":R["outdoor"]},cfg); key="buffer_tank_volume" if p.combi_tank_active else "dhw_tank_volume"; cur=p.buffer_tank_volume if p.combi_tank_active else p.dhw_tank_volume
                bad["tank size entered 2x"]=(R,{**cfg,key:2*cur}); bad["tank size entered half"]=(R,{**cfg,key:.5*cur})
            for k,(r,c2) in bad.items():
                g=[x for x in checks(r,c2) if x[0]!="_" and x not in al]; hit.setdefault(k,[0,0]); hit[k][1]+=1; hit[k][0]+=bool(g)
    print("false alarms",fa,"of",tot); [print("found",k,v[0],"of",v[1]) for k,v in hit.items()]
