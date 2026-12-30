"""Step 4: _simulate_slab_path stepped (as in the tree) against one simulate_trajectory_batch row per rollout. A probe, not the repair.
usage: compare.py   (from the root of the head tree). Prints max |difference| of the predicted sensor series, K, and calls and time per rollout."""
import sys, time; A=sys.argv[:]; sys.argv=[A[0]]
import plants, numpy as np
from dataclasses import replace
import heatpump_optimizer.sysid as sy
tm=plants.tm
W=tm.WeatherSeries
def batched(ua, cap, g, pair, room0, out, q, dts, two=None, measured=None):
    m=sy._candidate_model(ua,cap,g,*pair,two); p=m.params
    _h,s=sy.opened_house(p, sy._held_state(m,room0,float(out[0])))
    nsub=[max(1,int(np.ceil(float(d)/sy.SYSID_ROLLOUT_STEP_HOURS-1e-9))) for d in dts]
    sub=np.repeat(np.asarray(dts,float)/nsub,nsub); O=np.repeat(np.asarray(out,float),nsub); Q=np.repeat(np.asarray(q,float),nsub)
    F=np.repeat(np.zeros(len(q),bool) if measured is None else measured, nsub)
    valve=sy.is_throttling(p.mixing_valve_mode); rooms=[s.upper_floor_temperature]; a=0; calls=0
    P=np.array([sy.power_for_heat_kw(p,m.compute_cop(o),x) for o,x in zip(O,Q)]) if valve else np.zeros(len(Q))
    while a<len(sub):   # one row per run of equal step length and, behind a valve, equal metering flag
        b=a+1
        while b<len(sub) and sub[b]==sub[a] and (not valve or F[b]==F[a]): b+=1
        if valve and F[a]: raise ValueError("metered heat has no place in simulate_trajectory_batch")
        w=W(outdoor_temps=O[a:b], external_heat_kw=None if valve else Q[a:b])
        r=m.simulate_trajectory_batch(s,P[None,a:b],w,dt_hours=float(sub[a])); calls+=1
        rooms+=r["upper"][0,1:].tolist()
        s=tm_end(s,r,w); a=b
    batched.calls=calls
    return np.asarray(rooms)[np.concatenate([[0],np.cumsum(nsub)])]
import heatpump_optimizer.zone_physics as zp
def tm_end(s,r,w):
    e=zp.end_state(s,r,w)
    return e if r["upper_slab"] is None else replace(e, upper_slab_temperature=float(r["upper_slab"][0,-1]))
rng=np.random.default_rng(1)
n=20
q=np.array([1.5]*4+[4.0]*12+[0.0]*4)*1.0
CAD={"even_15min":np.full(n,.25),"jitter":.25+rng.uniform(-.004,.004,n),"mixed_5_15":np.array([.25]*8+[1/12]*12)}
CASES=[(k,plants.params(k)) for k in plants.PLANTS]
from heatpump_optimizer.presets import derive
import runpy
M=runpy.run_path("dev/audit/rounds/round4/D7/sysid_estimator_frontier.py",run_name="fr")
CASES+=[("harness_"+k,M["_plant"](k,100.)) for k in("typical_slab","heavy_old")]
print("plant cadence maxdiff_K null_K stepped_ms batch_ms stepped_calls batch_calls")
for name,p in CASES:
    two=p if (p.two_zone_enabled or p.zone_groups or sy.is_throttling(p.mixing_valve_mode)) else None
    pair=(p.slab_thermal_mass,p.slab_heat_transfer) if name[:3]!="rad" else (0.0,0.0)
    ua=sy._zone_heat_loss(p) if two is not None and p.two_zone_enabled else p.heat_loss_coefficient*p.house_heat_loss_scale
    cap=(p.upper_floor_thermal_mass+p.lower_floor_thermal_mass) if two is not None else p.room_thermal_mass
    for cad,d in CAD.items():
        worst=null=0.; ts=tb=1e9
        N=[0]; f=tm.ThermalModel.simulate_step
        def w(*a,**k): N[0]+=1; return f(*a,**k)
        try:
            for su,sc,gg in ((0,0,.3),(.3,-.4,.0),(-.5,.8,.8),(1.5,-1.,.3)):
                a=(ua*np.exp(su),cap*np.exp(sc),gg,pair,21.0,np.linspace(-3,2,n),q,d,two)
                x=sy._simulate_slab_path(*a); y=sy._simulate_slab_path(*a); z=batched(*a)
                worst=max(worst,float(np.abs(x-z).max())); null=max(null,float(np.abs(x-y).max()))
            for _ in range(5):
                t=time.perf_counter(); sy._simulate_slab_path(*a); ts=min(ts,time.perf_counter()-t)
                t=time.perf_counter(); batched(*a); tb=min(tb,time.perf_counter()-t)
            tm.ThermalModel.simulate_step=w; sy._simulate_slab_path(*a); tm.ThermalModel.simulate_step=f
            print(f"{name:20s} {cad:11s} {worst:.3e} {null:.1e} {ts*1e3:7.2f} {tb*1e3:6.2f} {N[0]:4d} {batched.calls:3d}",flush=True)
        except Exception as e:
            tm.ThermalModel.simulate_step=f; print(f"{name:20s} {cad:11s} ERROR {type(e).__name__} {str(e)[:110]}",flush=True)
