"""First refused wind / rain per REL_SD, and the sheltered house's error at the strongest admitted wind. Builder: this review."""
import sys, os, json
sys.path[:0]=[os.environ["HOME"]+"/h","tests","custom_components"]
import numpy as np, m2_head as M
from dataclasses import replace
S=M.S
def hw(p,w,r=0.,out=0.):
    i=S.SystemIdentification(S.SysIdConfig())
    if not i.arm(M.datetime(2026,2,1,tzinfo=M.timezone.utc),plant=p): return None
    h=S.HousePlant.of_params(p,(w,r)); i._baseline_temp=21.
    if S._valve_regulates(i._two_zone_plant,21.,out): return None
    cop=float(M.ThermalModel(p).compute_cop(out))
    kw=i._size_step_power(p.max_electrical_power,cop,21.,out,h)
    if kw is None: return None
    return S._declared_night_halfwidth(i.config,i._slab_prior,i._slab_pair,i._plant,(21.,out,.5),3,h.delivered_heat(cop,kw),(w,r))
GRID=(1,2,3,4,5,7)
def table(p,out=0.):
    """hw at (wind, sd): the weather axis is linear in sd, so one evaluation at 0.5 and one at 0 give every sd."""
    S.WEATHER_PRIOR_REL_SD=.5; c=hw(p,0.,0.,out)
    if c is None or c>S.UA_ADOPTION_HALFWIDTH_BAR: return c,None,None
    full=[hw(p,float(w),0.,out) for w in GRID]; rain=hw(p,0.,2.,out)
    S.WEATHER_PRIOR_REL_SD=0.; z=hw(p,3.,0.,out); S.WEATHER_PRIOR_REL_SD=.5
    z=c if z is None else z
    sky=[0.]+[float(np.sqrt(max(v*v-z*z,0.))) if v is not None else np.inf for v in full]
    return c,z,(sky,None if rain is None else float(np.sqrt(max(rain*rain-c*c,0.))))
def at(tab,w,sd):
    c,z,(sky,_r)=tab; x=np.interp(w,(0,)+GRID,sky)*sd/.5; return float(np.hypot(c+(z-c)*min(w,3)/3,x))
if __name__=="__main__":
    k,n=map(int,sys.argv[1].split("/")); B=S.UA_ADOPTION_HALFWIDTH_BAR
    for j,(name,pr) in enumerate(list(M.presets())[::11]):
        if j%n!=k: continue
        p=M.params_of(pr); tab=table(p); row={"preset":name,"calm":tab[0]}
        if tab[2]:
            row["tab"]=tab
            for sd in (.5,.35,.25,.15):
                top=max(w for w in np.arange(0,7.01,.1) if at(tab,w,sd)<=B)
                row[str(sd)]=dict(max_wind=round(float(top),1),sheltered_err=round(1/(1+p.wind_sensitivity*top)-1,3),exposed2x_err=round((1+2*p.wind_sensitivity*top)/(1+p.wind_sensitivity*top)-1,3),weight_3ms=round(1-at(tab,3,sd)/B,2))
        print(json.dumps(row),flush=True)
