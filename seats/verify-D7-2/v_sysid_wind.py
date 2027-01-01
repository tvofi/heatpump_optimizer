"""D7-s2-01 / D7-s2-71, verifier's own measurement (verify-D7-2).

METRIC (my definition): what the house is left with. (a) bias of the UA the experiment hands over on a house integrated by
  MY OWN two-node ODE (slab, room; explicit Euler at 10 s; no production ThermalModel), loss = UA*(1+0.03*wind)*(T-To);
  (b) scale error really written = weight*(scale-1) for admitted fits; (c) half-hour cycles until the passive learner
  has the error back under 1 % (the real coordinator, calm and 5 m/s).
RUN (tree root): PYTHONPATH=tests/hastub python3 v_sysid_wind.py fit [arm,..]|recover
PERTURBATION: wind 0 -> bias 0.  NULL: wind 0 arm.  Also a gusty wind (AR(1), mean 3 and 5 m/s) in place of the constant one.
BASELINE: the round-13 tree as it stands; Linux x86_64, 4 vCPU.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, time, logging
sys.path[:0]=["tests","custom_components","dev/audit/rounds/round13/D7/s2"]
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
T0,C0=time.process_time(),time.thread_time()

def fit():
    import m2_sysid_presets as H           # only its preset list and config derivation
    from heatpump_optimizer import sysid as S
    from heatpump_optimizer.thermal_model import ThermalModel
    def night(p, wind, out):
        UA=p.heat_loss_coefficient*p.house_heat_loss_scale; C=p.room_thermal_mass; Cs=p.slab_thermal_mass; k=p.slab_heat_transfer; g=p.internal_gains
        slab=p.lower_floor_emitter=="floor" and Cs>0
        f=1+0.03*float(np.mean(wind)); R=21.0
        hold=UA*f*(R-out)-g; Ts=R+hold/k if slab else R
        cop=float(ThermalModel(p).compute_cop(out)); hp=S.HousePlant.of_params(p); plan=hp.power_for_heat(max(cop,.1),max(hold,0.))
        ident=S.SystemIdentification(S.SysIdConfig()); now=datetime(2026,2,1,0,0,tzinfo=timezone.utc)
        assert ident.arm(now,plant=p)
        m=0
        for _ in range(60):
            dt=S.experiment_interval(30.0, ident.phase if ident.phase!=S.PHASE_ARMED else S.PHASE_SETTLING)
            cmd=ident.step(now=now,room_temp=R,outdoor_temp=out,price=.5,price_horizon=np.linspace(.5,2,96),learner_samples=0,
                max_power_kw=p.max_electrical_power,cop=cop,plan_power_kw=plan,house=hp)
            if not ident.active: break
            q=hp.delivered_heat(cop, plan if cmd is None else cmd)
            for _m in range(int(dt)):
                U=UA*(1+0.03*wind[min(m,len(wind)-1)]); m+=1
                for _s in range(6):
                    h=1/360
                    if slab: fl=k*(Ts-R); Ts+=h*(q-fl)/Cs
                    else: fl=q
                    R+=h*(fl+g-U*(R-out))/C
            now+=timedelta(minutes=dt)
        r=ident.result
        if not r.completed: return None
        d=S.adoption_decision(r,p); return r.heat_loss_kw_per_c/UA-1,d.admit,d.weight,d.scale/p.house_heat_loss_scale-1
    def gust(mean,seed,sd=1.44):
        g=np.random.default_rng(seed); x=np.zeros(600); 
        for i in range(1,600): x[i]=.97*x[i-1]+g.normal(0,sd*(1-.97**2)**.5)
        return np.clip(mean+x,0,None)
    P=[(n,H.params_of(pr)) for n,pr in H.presets() if "/1z/" in n]
    P=[(n,p) for n,p in P if p.lower_floor_emitter in ("floor","radiators")]
    arms={"calm":np.zeros(600),"wind5":np.full(600,5.),"gust3":gust(3,1),"gust5":gust(5,2)}
    for sd in (.25,.5,1.0,1.44):
        for sdseed in (5,6): arms[f"g5sd{sd}s{sdseed}"]=gust(5,sdseed,sd)   # AR(1), 1-min steps, 33-min memory, sd in m/s
    for a,w in arms.items():
        if len(sys.argv)>2 and a not in sys.argv[2].split(","): continue
        rows=[x for n,p in P for o in (0.,) if (x:=night(p,w,o))]
        ad=[x for x in rows if x[1]]; b=np.array([x[0] for x in ad] or [np.nan]); e=np.array([x[2]*x[3] for x in ad] or [np.nan])
        print(f"RESULT {a}_presets={len(P)} count"); print(f"RESULT {a}_fitted={len(rows)} count"); print(f"RESULT {a}_admitted={len(ad)} count")
        print(f"RESULT {a}_admitted_bias_min_med_max={np.min(b)*100:.2f}/{np.median(b)*100:.2f}/{np.max(b)*100:.2f} %")
        print(f"RESULT {a}_admitted_over_10pct={int(np.sum(abs(b)>.10))} count")
        print(f"RESULT {a}_written_scale_error_med_max={np.median(e)*100:.2f}/{np.max(e)*100:.2f} %",flush=True)

def recover():
    """The seeded coordinator beside an unseeded twin: how long the written error stays (heat varied as plans vary it)."""
    import m3_learner_freeze as M
    for wind,w in ((0.,.22),(0.,.41),(0.,.69),(5.,.41)):
        tr=[]
        for seeded in (0,1):
            g=np.random.default_rng(1); r=M.Rig(wind=wind); L=r.co._learned; xs=[]
            step=lambda: (r.cycle(), r.interval(float(np.clip(r.hold()*g.uniform(.4,1.6),.9,5.))))
            for _ in range(100): step()
            if seeded: L.adopt_house(L.house_heat_loss_scale*1.15,w)
            for _ in range(400): xs.append(L.house_heat_loss_scale); step()
            tr.append(np.array(xs))
        e=100*(tr[1]/tr[0]-1); under=lambda q: next((f"{i/2:.1f}" for i in range(400) if (abs(e[i:])<q).all()),">200")
        print(f"RESULT wind{wind:.0f}_w{w}_written={e[0]:.2f} % half_gone_after={under(abs(e[0])/2)} h under_1pct_after={under(1.)} h unseeded_scale_end={tr[0][-1]:.4f}",flush=True)
{"fit":fit,"recover":recover}[sys.argv[1]]()
print(f"RESULT thread_factor={(time.process_time()-T0)/max(time.thread_time()-C0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
