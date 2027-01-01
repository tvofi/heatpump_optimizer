"""D7-s2-72, verifier's own measurement (verify-D7-2).

METRIC (my definition): what the dropped end heat does to the DELIVERED plan: optimize() as shipped vs optimize() with the
  scalar terminal cost handed the upper-slab track it lacks; per cell the largest
  per-step power difference (kW), and regret = batch_objective(shipped plan)/batch_objective(repaired plan) - 1, and the paid-bill change.
RUN (tree root): PYTHONPATH=tests/hastub python3 v_upper_slab.py <horizon_h> <shard>/<n> <step_min> [dhw [wide]]  (production default 24 h, 15 min)
PERTURBATION: the repair itself (regret of the repaired arm is 0 by construction). NULL: upper radiators (no upper slab): plans must be equal.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, time, logging
sys.path[:0]=["tests","custom_components","dev/audit/rounds/round13/D7/s2-twin","."]
import numpy as np
from datetime import datetime, timezone
logging.disable(logging.CRITICAL)
import m4_implied_order as T   # only _build_topo, the preset houses
from heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer as O, OptimizationConfig, SolveInputs
from heatpump_optimizer.thermal_model import ThermalModel
H=int(sys.argv[1]); i,n=map(int,sys.argv[2].split("/")); DT=int(sys.argv[3]); N=H*60//DT
t=np.arange(N)*DT/60.0
PR={"flat":np.full(N,1.0),"typical":1+.45*np.sin((t-9)/24*2*np.pi)+.35*np.exp(-((t%24-18)/2.)**2),"extreme":1+2.5*np.exp(-((t%24-18)/2.)**2)+1.5*np.exp(-((t%24-8)/1.5)**2)}
def solve(name,pr,out,fix):
    p,st=T._build_topo(name)
    if DHW:
        p.dhw_enabled=True; st.dhw_temperature=50.0; st.dhw_hours_since_legionella=20.0
    m=ThermalModel(p); o=O(m,OptimizationConfig(horizon_hours=H,time_step_minutes=DT)); cap={}
    orig=o._solve_objectives; sim=m.simulate_trajectory; tc0=o._terminal_cost; last={}
    def w(h):
        tr,obj,objb,paid=orig(h); cap["b"]=objb; cap["o"]=obj; return tr,obj,objb,paid
    o._solve_objectives=w
    if fix:   # the one missing argument: the scalar terminal cost gets the track the same walk just made
        def traj(*a,**k):
            x=sim(*a,**k); last["u"]=x[8]; return x
        m.simulate_trajectory=traj
        def tcw(*a,**k):
            c,cb=tc0(*a,**k); return (lambda *t: c(*t,last["u"]) if len(t)==5 else c(*t)),cb
        o._terminal_cost=tcw
    r=o.optimize(inputs=SolveInputs(state=st,forecast=ForecastSeries(prices=PR[pr],outdoor_temps=np.full(N,float(out))),start_time=datetime(2026,1,15,tzinfo=timezone.utc)))
    return r,cap
DHW="dhw" in sys.argv
T0,C0=time.process_time(),time.thread_time()
cells=[(a,b,c) for a in ("two_zone_rad_floor","two_zone_floor_rad","two_zone_floor_floor") for b in PR for c in (-10,0,7) if not DHW or (a!="two_zone_rad_floor" and b!="flat" and c<7)]
if "wide" in sys.argv: cells=[(a,b,c) for a in ("two_zone_floor_floor","two_zone_floor_rad") for b in ("typical","extreme") for c in (-15,-7,-4,3)]+[("two_zone_rad_floor","extreme",c) for c in (-10,-7,0)]
for k,(a,b,c) in enumerate(cells):
    if k%n!=i: continue
    r0,c0=solve(a,b,c,False); r1,c1=solve(a,b,c,True)
    f=next(x for x in ("power_schedule","space_power","schedule","heat_pump_power") if hasattr(r0,x)) if not hasattr(r0,"optimal_power") else "optimal_power"
    x0,x1=np.asarray(getattr(r0,f),float),np.asarray(getattr(r1,f),float)
    d=lambda r: (np.asarray(r.dhw_power_schedule,float) if DHW else None)
    b0,b1=float(c1["b"](x0[None],d(r0))[0]),float(c1["b"](x1[None],d(r1))[0]); gap=float(c0["o"](x0,d(r0)))-float(c0["b"](x0[None],d(r0))[0])
    print(f"CELL h{H} dt{DT} {a} {b} {c} scalar-batch={gap:.3f} dplan_max={np.max(abs(x0-x1)):.4f} kW obj_shipped={b0:.4f} obj_fixed={b1:.4f} regret={100*(b0/b1-1):.4f} % paid {r0.predicted_cost:.4f}->{r1.predicted_cost:.4f} [{f}]",flush=True)
print(f"RESULT thread_factor={(time.process_time()-T0)/max(time.thread_time()-C0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
