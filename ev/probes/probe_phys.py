"""Reviewer's physics probe (cwd = head tree). 1) settled state stands still under the plant's own step; 2) energy balance of a plan; 3) merged twins; 4) solve time."""
import os,sys,time,itertools
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path[:0]=["tests/hastub","tests","custom_components",os.path.expanduser("~")]
import numpy as np
from dataclasses import replace
from heatpump_optimizer import optimizer as om, emitters as em, valve_store as vs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import solve_inputs
import inspect
F,R,G="floor","radiators","fan_convectors"
def mk(up,low,ev=0.,valve="smart_read",**kw):
    c={"mixing_valve_mode":valve,"two_zone_mode":"on","dhw_enabled":False,"zone_emitters":{"upper":[{"kind":k} if isinstance(k,str) else k for k in up],"lower":[{"kind":k} if isinstance(k,str) else k for k in low]},
       "upper_floor_emitter":"floor" if F in up else "radiators","lower_floor_emitter":"floor" if F in low else "radiators",**kw}
    return replace(ThermalParameters.from_config(c),two_zone_enabled=True,dhw_enabled=False,emitter_evidence=ev)
st=lambda **k: ThermalState(**{**dict(room_temperature=20.4,slab_temperature=23.,upper_floor_temperature=20.6,lower_floor_temperature=20.2,buffer_tank_temperature=33.,outdoor_temperature=-5.),**k})
mix=[((R,),(F,)),((G,R),(F,)),((R,),(F,R)),((F,R),(R,F)),((G,R),(G,R)),((F,G,R),(R,F,G))]
layouts=[{},{"topology_layout_override":"valve_upper_direct_slab"},{"topology_layout":"valve_upper_direct_slab"},{"buffer_tank_volume":0.}]
print("layouts direct:",[mk((R,),(F,),**l).slab_fed_direct for l in layouts])
PART=sys.argv[1]
worst=(0,None); bad=0; n=0; mono=0
for (u,l),lay,ev in itertools.product(mix,layouts,(0.,1.)) if PART=="settled" else ():
    p=mk(u,l,ev,**lay); m=ThermalModel(p)
    for sky in ((-5.,3.,0.,120.),(-18.,8.,1.,0.),(9.,1.,0.,500.)):
        cs=vs._valve_draw_circuits(m,st(),*sky[:3]); prev=-1
        for lev in np.linspace(20,60,15):
            h,kw=vs._settled_groups(m,st(),sky,cs,float(lev)); h.buffer_tank_temperature=float(lev); h.outdoor_temperature=sky[0]
            nodes=("upper_floor_temperature","lower_floor_temperature","slab_temperature")+(("upper_slab_temperature",) if h.upper_slab_temperature is not None and em.floor_slabs(p)[0] is not None else ())
            e=kw/max(p.cop_nominal_floored,1)
            s=m.simulate_step(h,0.0,sky[0],sky[1],sky[2],sky[3],0.001)
            drift=max(abs(getattr(s,a)-getattr(h,a)) for a in nodes)/0.001   # K/h
            ek=m._step_emitter_kwh/0.001 if hasattr(m,"_step_emitter_kwh") else float("nan")
            n+=1; 
            if drift>worst[0]: worst=(drift,(u,l,lay,ev,sky,float(lev),round(kw,3),round(ek,3)))
            bad+=drift>0.05; mono+=kw<prev-1e-9; prev=kw
print(f"RESULT settled_drift n={n} over_0.05K_per_h={bad} worst={worst} heat_not_monotone={mono}")
N=96
t=np.arange(N)/4
for wn,base in (("cold",-12.),("mild",2.)):
    if wn!=PART.split(":")[0]: continue
    wx=dict(outdoor_temps=base+3*np.sin((t-9)/24*2*np.pi),wind_speeds=np.full(N,3.),precipitation=np.zeros(N),solar_radiation=np.where((t>9)&(t<15),150.,0.))
    pr=np.array([1.+.8*np.sin((h-13)/24*4*np.pi) for h in t])
    for valve in (PART.split(":")[1],):
      for name,(u,l),ev in [("R|F",((R,),(F,)),0),("G+R|F",((G,R),(F,)),0),("R+R|F",((R,R),(F,)),0),("R|F+F",((R,),(F,F)),0),("R|F+R",((R,),(F,R)),0),("R|R",((R,),(R,)),0),("G+R|G+R",((G,R),(G,R)),0),("F+R|R+F",((F,R),(R,F)),0),
                          ("R|F",((R,),(F,)),1),("R+R|F",((R,R),(F,)),1),("G+R|F",((G,R),(F,)),1),("R|F+R",((R,),(F,R)),1),("R|F+F",((R,),(F,F)),1)]:
        p=mk(u,l,float(ev),valve); m=ThermalModel(p); cs=em.emitter_circuits(p)
        o=om.HeatPumpOptimizer(m,om.OptimizationConfig())
        t0=time.perf_counter(); r=o.optimize(inputs=solve_inputs(initial_state=st(),prices=pr,**wx)); dt=time.perf_counter()-t0
        up=np.asarray(getattr(r,"upper_temp_trajectory",getattr(r,"upper_floor_temp_trajectory",[np.nan]))); lo=np.asarray(getattr(r,"lower_temp_trajectory",getattr(r,"lower_floor_temp_trajectory",[np.nan])))
        if name=="R|F" and wn=="cold" and valve=="smart_read" and ev==0: print("fields",[f for f in vars(r)] if hasattr(r,"__dict__") else r.__slots__)
        print(f"{wn} {valve:10s} ev{ev} {name:8s} C={len(cs)} ua={[round(c.ua,3) for c in cs]} cost={r.predicted_cost:.4f} base={getattr(r,'baseline_cost',float('nan'))} kWh={sum(r.power_schedule)/4:.3f} up=[{np.min(up):.2f},{np.max(up):.2f}] lo=[{np.min(lo):.2f},{np.max(lo):.2f}] t={dt:.2f}s",flush=True)
