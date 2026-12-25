"""Test a figure that describes the house against ten measured (made-up) days: no planner, only the model, started afresh from the sensors every 12 h.
Truth also differs from the entered set-up in ways nobody knows: heat loss, mass and sun 10 to 15 % off. Which value predicts best: half/low, right, double/high?"""
import sys; from checks import *; from sens import S,ATTR; import time
def replay(cfg,R,clim,seg=48):
    p,o=mk(cfg); m=ThermalModel(p); W=weather(clim,START); n=len(R["indoor"]); er=[];et=[];buf=38.
    for a in range(0,n,seg):
        b=min(a+seg,n); room=float(np.mean(R["indoor"][max(0,a-1):a+2])); i=lambda k:float(R[k][a])
        s=ThermalState(room_temperature=room,slab_temperature=i("return"),outdoor_temperature=i("outdoor"),upper_floor_temperature=room,lower_floor_temperature=room,dhw_temperature=i("tank"),buffer_tank_temperature=buf,wood_tank_temperature=40. if p.wood_tank_configured else None,dhw_hours_since_legionella=20.)
        w=WeatherSeries(outdoor_temps=R["outdoor"][a:b],wind_speeds=np.tile(W[1],11)[a:b],precipitation=np.tile(W[2],11)[a:b],solar_radiation=np.tile(W[3],11)[a:b]); d=R["dhwmode"][a:b]>0; ps=np.where(d,0,R["elec"][a:b]); pd=np.where(d,R["elec"][a:b],0)
        if p.dhw_enabled: r=m.simulate_trajectory_with_dhw(initial_state=s,space_power_schedule=ps,dhw_power_schedule=pd,weather=w,step_hours=(np.arange(a,b)%96)/4.,dt_hours=.25)
        else: r=m.simulate_trajectory(initial_state=s,power_schedule=ps,weather=w,dt_hours=.25)
        q=[np.asarray(x)[-(b-a):] for x in r[:6 if p.dhw_enabled else 5]]; rm=np.minimum(q[2],q[3]) if p.two_zone_enabled else q[0]
        er+=list(rm-R["indoor"][a:b]); buf=float(q[5 if p.dhw_enabled else 4][-1])
        if p.dhw_enabled: et+=list(q[4]-R["tank"][a:b])
    f=lambda x:float(np.sqrt(np.mean(np.square(x)))) if x else float("nan")
    return f(er),f(et)
K=["house_heat_loss_coefficient","house_thermal_mass","slab_thermal_mass","slab_heat_transfer","upper_floor_heat_loss","lower_floor_heat_loss","upper_floor_thermal_mass","lower_floor_thermal_mass","inter_zone_heat_transfer","window_area","wind_sensitivity_factor","heat_pump_cop_nominal","dhw_tank_volume","dhw_daily_consumption","dhw_cooling_rate","dhw_inlet_temp","buffer_tank_volume","heat_pump_max_power"]
if __name__=="__main__":
    from collections import defaultdict; T=defaultdict(lambda:[0,0,[]]); clim="winter_cold"; t0=time.process_time(); runs=0
    for hn,cfg in H.items():
        p,o=mk(cfg); g=lambda k:cfg.get(k,getattr(p,ATTR.get(k,k),None)); tr=dict(cfg)
        for k,f in (("house_heat_loss_coefficient",1.1),("upper_floor_heat_loss",1.1),("lower_floor_heat_loss",.95),("house_thermal_mass",.87),("upper_floor_thermal_mass",.87),("window_area",1.15),("dhw_daily_consumption",1.12)):
            if g(k) is not None and (("floor" in k)==bool(p.two_zone_enabled) or k[:3] in("win","dhw")): tr[k]=g(k)*f
        R=series(tr,clim,days=10,seed=3); base=replay(cfg,R,clim); runs+=1; line={}
        for k in K:
            if g(k) is None: continue
            lo,hi=(.65,1.5) if "loss" in k else (.5,2); v=[]
            for f in(lo,hi):
                c={**cfg,k:g(k)*f}
                if repr(mk(c)[0])==repr(p): v.append(None); continue
                v.append(replay(c,R,clim)); runs+=1
            if None in v: continue
            j=1 if k[:4]=="dhw_" else 0; e=[x[j] for x in v]; ok=min(e)>base[j]*1.05; T[k][1]+=1; T[k][0]+=ok; T[k][2].append(round(min(e)/base[j],2)); line[k]=(round(e[0],2),round(e[1],2))
        print(hn.split()[0],"right: room",round(base[0],2),"tank",round(base[1],2),line,flush=True)
    print("CPU s per 10-day test",round((time.process_time()-t0)/max(runs,1),2),"runs",runs)
    for k,(a,b,r) in T.items(): print(f"{k:32} right value clearly best {a} of {b}  worst case ratio {min(r)}")
