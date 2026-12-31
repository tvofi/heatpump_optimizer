"""D2-s4-71/72. 71 metric: error of predicted electrical holding power at 0 C, (UA*21-g)/COP_model vs truth, before and after the blended
adoption, on a fit fed heat at a COP wrong by b. 72 metric: ratio of the ADOPTION half-width (and of ua_noise_halfwidth) with to without one
0.01 K blip, over seeds, on whole identify_slab fits. Seeded; +-0.01."""
from vcommon import *
import sys; sys.path.insert(0,"dev/audit/rounds/round13/D2/s4-twin")
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import sysid as S
from heatpump_optimizer.thermal_model import ThermalParameters
def series(sig,step,blip,bias=1.,ua=.22,seed=0,n=(4,8,12)):
    ph=[(S.PHASE_SETTLING,0.)]*n[0]+[(S.PHASE_STEP,5.)]*n[1]+[(S.PHASE_RELAX,0.)]*n[2]; N=len(ph); r=np.random.default_rng(seed)
    x=np.asarray(S._simulate_slab_path(ua,4.,.3,(8.,1.),20.6,np.full(N,0.),np.array([q for _,q in ph]),np.full(N,.25),None,np.zeros(N,bool)),float)
    x=x+(r.normal(0,sig,x.size) if sig else 0)
    if step: x=np.round(x/step)*step
    if blip: x[r.integers(2,x.size-2)]+=.01
    t=datetime(2026,1,15,23,tzinfo=timezone.utc); pw=[q*bias for _,q in ph]+[0.]; pp=[a for a,_ in ph]+["relax"]
    return [S.SysIdSample(when=t+timedelta(minutes=15*i),room_temp=float(x[i]),outdoor_temp=0.,power_kw=pw[i],phase=pp[i]) for i in range(x.size)]
def fit(a):
    sig,step,blip,bias,seed,base=a; p=ThermalParameters(heat_loss_coefficient=base,room_thermal_mass=4.,slab_thermal_mass=8.,slab_heat_transfer=1.,two_zone_enabled=False,lower_floor_emitter="floor",upper_floor_emitter="floor")
    s=S.SystemIdentification(S.SysIdConfig(gains_prior_kw=.3)); s.samples=series(sig,step,blip,bias,seed=seed); s._slab_pair=(8.,1.); s._slab_prior=(base,4.); r=s.identify_slab(); d=S.adoption_decision(r,p)
    hw=S.slab_ua_adoption_halfwidth(r.ua_profile_halfwidth,r.ua_prior_halfwidth,r.ua_told_halfwidth,r.ua_noise_halfwidth) if r.completed else None
    return a,r.heat_loss_kw_per_c,d.admit,d.weight,hw,r.ua_noise_halfwidth
if __name__=="__main__":
    j71=[(0,0,False,b,0,.22) for b in (.8,.9,.95,1.,1.05,1.1,1.2)]
    j72=[(sg,.1,bl,1.,sd,.22) for sg in (0.,.02) for sd in range(8) for bl in (False,True)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(fit,j71+j72))
    for a,ua,ad,w,hw,nz in R[:7]:
        b=a[3]; T=.22*21-.3; e=lambda u:((u*21-.3)/b)/T-1      # model COP is b x true, so electricity = heat/(b*COP)
        new=.22*(ua/.22)**w if ad else .22
        result(f"71.cop_bias{b}",f"UA_err={ua/.22-1:+.3f} admit={ad} weight={w:.2f} hw={hw:.4f}",f"| holding-electricity error: before {e(.22):+.3f} after {e(new):+.3f} full {e(ua):+.3f}")
    rs=R[7:]
    for sg in (0.,.02):
        q=[(x,y) for x,y in zip(rs[::2],rs[1::2]) if x[0][0]==sg]
        rat=[y[5]/x[5] for x,y in q]; result(f"72.sigma{sg}.noise_hw_ratio",f"{np.median(rat):.3f}/{min(rat):.3f}/{max(rat):.3f}",f"median/min/max; admitted clean {sum(x[2] for x,_ in q)} blip {sum(y[2] for _,y in q)} of {len(q)}; weights {[round(y[3]-x[3],3) for x,y in q]}")
        print("   noise hw",[(round(x[5],4),round(y[5],4)) for x,y in q],"bar",round(S.UA_ADOPTION_HALFWIDTH_BAR,4))
    close()
