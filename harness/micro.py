"""Steps 2 and 5: the callers a normal cycle does not reach, timed alone; and one harness draw on a jittered clock. Run from a tree root.
usage: micro.py"""
import sys, time; sys.argv=sys.argv[:1]
import plants, runpy, numpy as np
from datetime import timedelta
tm=plants.tm; from heatpump_optimizer import away, sysid as sy, diagnosis as dg
def best(f,n=5):
    b=9e9
    for _ in range(n): t=time.perf_counter(); f(); b=min(b,time.perf_counter()-t)
    return b*1e3
N=[0]; f0=tm.ThermalModel.simulate_step
def w(*a,**k): N[0]+=1; return f0(*a,**k)
for name in ("slab_1z","radiators_1z","no_tank_1z","two_zone","valve_1z","valve_2z","combi_1z","groups_3"):
    p=plants.params(name); m=tm.ThermalModel(p); s=tm.ThermalState(room_temperature=15.0,slab_temperature=16.0,outdoor_temperature=-5.0)
    jobs={"away.estimate_recovery_hours (never reaches)":lambda: away.estimate_recovery_hours(m,s,60.0,-5.0),
          "diagnosis.attribute-like 6 x _room_after":lambda:[dg._room_after(m,s,{"electrical_power":1.0,"outdoor_temp":-5.0}) for _ in range(6)],
          "simulate_step alone x100":lambda:[m.simulate_step(s,1.0,-5.0) for _ in range(100)],
          "trajectory B=1 n=96":lambda:m.simulate_trajectory(s,np.ones(96),tm.WeatherSeries(outdoor_temps=np.full(96,-5.0))),
          "trajectory_batch B=97 n=96":lambda:m.simulate_trajectory_batch(s,np.ones((97,96))+np.eye(97,96)*1e-6,tm.WeatherSeries(outdoor_temps=np.full(96,-5.0)))}
    for j,f in jobs.items():
        t=best(f); tm.ThermalModel.simulate_step=w; N[0]=0; f(); tm.ThermalModel.simulate_step=f0
        print(f"{name}|{j}|{t:.3f}|{N[0]}",flush=True)
M=runpy.run_path("dev/audit/rounds/round4/D7/sysid_estimator_frontier.py",run_name="fr")
st=sy.SystemIdentification.step; J=np.random.default_rng(5)
sy.SystemIdentification.step=lambda self,now,**k: st(self,now+timedelta(seconds=float(J.uniform(-20,20))),**k)
t=time.process_time(); M["_drive"](M["_plant"]("typical_slab",100.),.01,M["SEED0"]); print(f"harness typical_slab jittered|one draw|{(time.process_time()-t)*1e3:.1f}|-")
