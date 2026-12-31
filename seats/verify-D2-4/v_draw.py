"""D2-s4-04/79. 04 metric: solve_band top / true top after 12 censored ceiling intervals vs spread of the load, and cold ceiling-written
intervals until it is lifted. 79 metric: run intervals after the learned floor lifts until ask_evidence says follows, production vs
_run_asked on the floor in force, the floor lifted by production's own fold; plus the COP samples refused. Seeded, exact."""
from vcommon import *
import numpy as np
from types import SimpleNamespace as NS
from unittest import mock
from heatpump_optimizer import draw_range as dr, thermal_model as tm
def P(lo,hi): p=tm.ThermalParameters.from_config({}); p.min_electrical_power,p.max_electrical_power=lo,hi; return p
CAP=tm.probe_install({"heat_pump_power_entity":"sensor.p","flow_setpoint_entity":"number.sp"})
hi=NS(written_c=45.,ceiling_c=45.,gate_c=20.); lo=NS(written_c=30.,ceiling_c=45.,gate_c=20.)
def ceil(level,spread,cfg_min=1.0,top=5.0,seed=0):
    p,d,r,t=P(cfg_min,top),dr.DrawRange(),np.random.default_rng(seed),1.8e9
    def f(kw,ask,c,e):
        nonlocal t; dr.fold(d,kw,(ask,0.),p,frozen=False,distorted=False,defrost=False,command=c,ceiling_frozen=dr.at_running_floor(d,kw,cfg_min),span=dr.Span(t,t+1800,False,e,False)); t+=1800
    while len(d.ceiling)<12 and t<1.8e9+1800*200: f(max(level,level*(1+spread*r.uniform(0,1))),top,hi,True)
    b=dr.solve_band(d,p,CAP,t).max_kw/top; k=0
    while dr.solve_band(d,p,CAP,t).max_kw<.85*top and k<200: f(3.5,b*top,hi,False); k+=1
    return b,k
for m in (1.0,1.1,1.2,1.5,2.0):
    for s in (0,.2,.5,1.0):
        z=[ceil(m,s,seed=i) for i in range(20)]
        result(f"04.level{m}.spread{s}",round(float(np.mean([a for a,_ in z])),3),f"top ratio; narrowed {sum(a<.85 for a,_ in z)}/20; cold intervals to lift {max(b for _,b in z)}")
real=dr.DrawRange._run_asked
def patched(self,*,ask=(0.,np.inf),last=dr.WINDOW):
    f=dr.floor_in_force_kw(self); return [(d,a) for d,a in real(self,ask=ask,last=last) if a>=f*(1-dr.AGREE_TOLERANCE)]
def lift(share,fix,true=1.6,after_below=0.,seed=0):
    p,d,r,t=P(.8,5.),dr.DrawRange(),np.random.default_rng(seed),1.8e9; n=0
    def one(ask):
        nonlocal t; dr.fold(d,max(true,ask),(ask,0.),p,frozen=False,distorted=False,defrost=False,command=lo,span=dr.Span(t,t+1800,False,False,False)); t+=1800
    while d.floor_kw is None and n<400: one(.8 if r.uniform()<share else r.uniform(1.0,3.7)); n+=1
    if d.floor_kw is None: return None,n
    with mock.patch.object(dr.DrawRange,"_run_asked",patched if fix else real):
        for j in range(400):
            if dr.ask_evidence(d)==dr.ASK_FOLLOWS: return j,n
            one(.8 if r.uniform()<after_below else r.uniform(1.6,3.7))
    return 400,n
for share in (1.,.5,.25,.15):
    a=[lift(share,False,seed=i) for i in range(5)]; b=[lift(share,True,seed=i) for i in range(5)]
    result(f"79.floor_ask_share{share}",[x for x,_ in a],f"runs blocked after the lift; fixed {[x for x,_ in b]}; pre-lift runs {[n for _,n in a]}")
print("  plan still asking under the floor (not clamped), 30%:",[lift(.5,False,after_below=.3,seed=i)[0] for i in range(3)],[lift(.5,True,after_below=.3,seed=i)[0] for i in range(3)])
result("79.null_true_floor",[lift(1.,False,true=.8,seed=i)[0] for i in range(2)],"None = no lift, a right minimum")
close()
