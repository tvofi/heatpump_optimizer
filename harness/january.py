"""A sheltered house (the wind does not reach it) through real January hours: when the experiment is adopted, and how wrong the
loss the plan uses is meanwhile. Builder: this review. Passive learner = production fold_house_heat_loss on the dark hours.
argv: k/n."""
import sys, os, json
sys.path[:0]=[os.environ["HOME"]+"/h","tests","custom_components"]
import numpy as np, limits as L
from dataclasses import replace
M,S=L.M,L.S
from heatpump_optimizer import fabric_learning as F
TM=M.ThermalModel; B=S.UA_ADOPTION_HALFWIDTH_BAR
TABS=json.load(open(os.environ["HOME"]+"/h/tabs.json")); NAMES=list(TABS); P=dict(M.presets())
def wx(f):
    h=json.load(open(os.environ["HOME"]+f"/h/wx_{f}.json"))["hourly"]
    return [np.nan_to_num(np.array(h[k],float)) for k in ("temperature_2m","wind_speed_10m","precipitation")]
def run(p,true_scale,f,sd,mode,tab,passive=True):
    """mode: none | wait (head) | base (weather ignored by the fit, adopts the truth at the calm weight)"""
    T,W,R=wx(f); S.WEATHER_PRIOR_REL_SD=sd if sd else .5
    truth=replace(p,wind_sensitivity=0.,house_heat_loss_scale=true_scale,rain_heat_loss_multiplier=1.)
    scale=1.; n=0; done=None; adopt=None; err=[]; tries=0; spent=False
    base_u=(p.upper_floor_heat_loss+p.lower_floor_heat_loss) if p.two_zone_enabled else p.heat_loss_coefficient
    base_u,cap=F.house_loss_terms(p)
    for t in range(len(T)):
        h=t%24; told=replace(p,house_heat_loss_scale=scale)
        ue=TM(told).effective_heat_loss_coefficient(base_u,W[t],R[t]); ut=base_u*true_scale
        err.append(ue/ut-1)
        dT=21-T[t]
        # dark hours teach the passive learner, twice an hour (the default 30 min interval): the one-step residual of the loss alone
        if passive and (h>=16 or h<8) and dT>=F.HOUSE_LOSS_MIN_DELTA:
            for _ in range(2):
                ue=TM(replace(p,house_heat_loss_scale=scale)).effective_heat_loss_coefficient(base_u,W[t],R[t])
                res=(ue-ut)*dT*.5/cap
                s=F.fold_house_heat_loss(scale,replace(p,house_heat_loss_scale=scale),res,dT,.5)
                if s: scale=float(s[1]); n+=1
        # one attempt an hour 23-05 once armed on day 0; settle one hour, judged on the hour the step begins
        if mode!="none" and done is None and n<200 and (h==23 or h<2) and t+5<len(T) and -5<=T[t]<=10:
            w,r=W[t+1],R[t+1]
            if mode=="base": w=r=0.
            rr=(tab[2][1] or 0.)*min(r/2,1.)*(sd or .5)/.5 if r>.1 else 0.
            v=float(np.hypot(L.at(tab,min(float(w),7.),sd or .5),rr)); tries+=1
            if v is not None and v<=B:
                # the fitted calm-air loss: the head divides the night's told factor out of a house the wind does not reach
                k=1. if mode=="base" else np.mean([TM(replace(p,house_heat_loss_scale=1.)).effective_heat_loss_coefficient(1.,W[i],R[i]) for i in range(t,t+5)])
                if mode!="base":  # the gate after the fit reads the whole night's weather
                    wm,rm=W[t:t+5].mean(),np.minimum(R[t:t+5]/2,1.).mean()
                    v=float(np.hypot(L.at(tab,min(float(wm),7.),sd),(tab[2][1] or 0.)*rm*sd/.5))
                done=t
                if v>B: spent=True; continue  # refused after the run: the press is gone
                fit=true_scale/k; wt=1-v/B; scale=(1-wt)*scale+wt*fit; n=max(n,int(20*wt)); adopt=(round(fit/true_scale-1,3),round(wt,2))
    e=np.abs(np.array(err)); tconv=next((t for t in range(len(e)) if e[t:t+24].mean()<.10),None)
    return dict(day=None if done is None else round(done/24,1),adopt=adopt,err_d1_3=round(e[:72].mean(),3),err_d1_7=round(e[:168].mean(),3),err_d8_31=round(e[168:].mean(),3),tries=tries,spent=spent,days_to_10pct=None if tconv is None else round(tconv/24,1),n_end=n)
if __name__=="__main__":
    k,n=map(int,sys.argv[1].split("/"))
    for j,(name,f,ts) in enumerate([(a,b,c) for a in NAMES for b in ("gothenburg_2025","malmo_2025","umea_2024") for c in (.7,1.,1.4)]):
        if j%n!=k: continue
        p=M.params_of(P[name])
        for passive in (True,False):
            for mode,sd in (("none",0),("base",0),("wait",.5),("wait",.35),("wait",.25)):
                print(json.dumps(dict(preset=name,wx=f,true=ts,mode=mode,sd=sd,passive=passive,**run(p,ts,f,sd,mode,TABS[name],passive))),flush=True)
