"""Zone groups under the fuse guard and a capacity price: published figures against own arithmetic, and CPU per cell."""
import sys; sys.path.insert(0,".."); from solve import *
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G, serialize_zone_groups
from profiles import house
KS=[int(k) for k in os.environ.get("KS","1,2,4").split(",")]
def groups(k,bypass=False):
    g=[]
    for i in range(k):
        slab=i%2==1; d=(21.0,19.0,22.0,20.0)[i%4]
        g.append(G(f"g{i}",f"g{i}",thermal_mass_kwh_per_k=8.0/k,adjacency=((f"g{i-1}",0.2/k),) if i else (),
          comfort_day_c=d,comfort_night_c=d-1.0,comfort_min_c=d-2.0,comfort_max_c=d+2.0,bypasses_valve=bypass and i==0,
          **({"emitter_kind":"slab","slab_mass_kwh_per_k":8.0/k,"slab_transfer_kw_per_k":0.8/k} if slab else {})))
    return g
def plant(k,dhw,mode,two=False):
    st={**house(dhw=dhw,two_zone=two,**({} if mode=="none" else {"mixing_valve_mode":mode,"buffer_tank_volume":500.0}))}
    if k: st["zone_groups"]=serialize_zone_groups(groups(k,mode!="none"))
    p=ThermalParameters.from_config(st); p.dhw_enabled=dhw
    return p,replace(O.OptimizationConfig.from_mapping(st),horizon_hours=N/4)
def cell(tag,k,dhw,mode,two=False,out=-8.0,limits=None,**cfg):
    p,c=plant(k,dhw,mode,two); c=replace(c,**cfg); seen=[]
    orig=O.HeatPumpOptimizer._solve_objectives
    def keep(self,h):
        r=orig(self,h); seen.append((h,r)); return r
    O.HeatPumpOptimizer._solve_objectives=keep
    try: o,r,cpu=run(p,out,c,limits)
    finally: O.HeatPumpOptimizer._solve_objectives=orig
    sp=np.array(r.power_schedule); dh=np.array(r.dhw_power_schedule) if r.dhw_power_schedule else np.zeros(N)
    h=seen[-1][0]; tot=sp+dh
    money=float(np.sum(tot*price)*0.25)
    line=f"{tag} K={k} two={two} dhw={dhw} {mode} obj {r.objective_value:.5f} cost {r.predicted_cost:.4f} money-cost {money-r.predicted_cost:+.1e} peak {tot.max():.2f} cpu {cpu:.1f} {r.status}"
    if k:
        air=np.array(list(r.zone_temps.values())); lo=h.temp_min_bounds
        # one step at a time with the scalar step
        s=h.initial_state
        rec=O._shipped_and_received(o,sp,dh if dhw else None,None)[2]; gap=0.0
        if not dhw:
            for i in range(N):
                s=o.model.simulate_step(s,float(rec[i]),h.outdoor_temps[i],h.wind_speeds[i],h.precipitation[i],h.solar_radiation[i],dt_hours=0.25,valve_target=None if h.valve_targets is None else float(h.valve_targets[i]),humidity=None)
                gap=max(gap,float(np.max(np.abs(np.array(s.zone_temperatures)-air[:,i+1]))))
            line+=f" walk {gap:.1e}"
        g=o.model.params.zone_groups; w=np.array([x.area_share for x in g]); w=w/w.sum()
        a=air[:,1:]; hi=h.temp_max_bounds; tg=h.comfort_targets; band=np.maximum(tg-lo,1.0)
        u=np.maximum(0,lo-a); v=np.maximum(0,a-hi)
        mine=c.comfort_weight*(10*float(w@(u**2+v**2).sum(1))+2*float((u+v).sum())+0.025*float(w@(((a-tg)/band)**2).sum(1)))
        t=[float(x[0]) for x in o._comfort_terms_batch(air[:1],air[:1],air[:1],tg,lo,hi,band,zone_air=air[None])]
        line+=f" comfort own-prod {mine-sum(t):+.1e} worst floor {float((lo-a).max()):+.2f}"
        b=r.predictive_info.get("power_cap_breach_c")
        if b is not None: line+=f" breach-own {b-max(0,float((lo-a).max())):+.1e}"
    if limits is not None and limits.power_caps_extra is not None: line+=f" over cap {float(np.max(tot-limits.power_caps_extra)):+.1e}"
    line+=f" projpeak {r.projected_peak_kw:.2f} cost {r.peak_cost:.2f}"
    print(line,flush=True); return r
if __name__=="__main__":
    cap=np.where(np.arange(N)<N//2,1.2,2.5)
    for mode in ("none","smart_write"):
        for dhw in (False,True):
            for k,two in [(0,False),(0,True)]+[(k,False) for k in KS]:
                cell("free",k,dhw,mode,two)
                if k or two: cell("fuse",k,dhw,mode,two,limits=O.SolveLimits(power_caps_extra=cap))
    for k,two in [(0,True)]+[(k,False) for k in KS]:
        cell("peak0",k,True,"none",two); cell("peak",k,True,"none",two,peak_price_per_kw=60.0,peak_threshold_kw=1.5)
