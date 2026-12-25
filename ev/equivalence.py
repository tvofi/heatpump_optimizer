"""Equivalence probes: original vs each triaged mutant on random and boundary input, by swapping the source line."""
import sys,os,random,math,importlib.util,types
sys.path[:0]=["tests/hastub","tests","custom_components"]
import harness, numpy as np
from types import SimpleNamespace as NS
from datetime import datetime,timedelta,timezone
P="custom_components/heatpump_optimizer/"
import logging; logging.disable(50)
def mod(name,old=None,new=None):
    src=open(P+name+".py").read()
    if old: assert old in src,old; src=src.replace(old,new,1)
    m=types.ModuleType("heatpump_optimizer.x_"+name); m.__package__="heatpump_optimizer"; m.__file__=P; sys.modules[m.__name__]=m
    exec(compile(src,name,"exec"),m.__dict__); return m
rnd=random.Random(7); U=timezone.utc
def rep(n,bad,tot): print(f"{n}: {bad} differences of {tot}")
d=mod("defrost"); V=[-1,0,-0.0,.3,.3000001,.29999999,.31,1,5]+[rnd.uniform(-.5,1) for _ in range(20000)]
for o,n in (("DEFROST_DUTY_MAX = 0.30","DEFROST_DUTY_MAX = 0.6"),("min(max(float(duty), 0.0), DEFROST_DUTY_MAX)","(max(float(duty), 0.0))"),("max(float(duty), 0.0)","(float(duty))")):
    m=mod("defrost",o,n); rep("defrost "+n,sum(m.derate_from_duty(v)!=d.derate_from_duty(v) for v in V),len(V))
m=mod("defrost","if value <= centers[0]:","if value < centers[0]:"); X=list(d.TEMP_CENTERS)+list(d.HUMIDITY_CENTERS)+[rnd.uniform(-40,110) for _ in range(5000)]
rep("interp",sum(m._interp_position(v,c)!=d._interp_position(v,c) for v in X for c in (d.TEMP_CENTERS,d.HUMIDITY_CENTERS)),2*len(X))
from heatpump_optimizer import dhw_learning as L
from heatpump_optimizer.thermal_model import ThermalParameters as TP
def learner(mm): return mm.DhwProfileLearner(harness.FakeHass(),"x",lambda:TP(),publish=lambda **k:None,frozen=lambda *a,**k:None,heating_active=lambda:False,external_heat_active=lambda:False)
o=learner(L); mm=mod("dhw_learning","        if w <= 0.0:","        if False:"); q=learner(mm); bad=nonid=0; N=3000
for i in range(N):
    k=rnd.choice((1,3,8)); p=o.normalize_profile([rnd.random()**k*rnd.choice((1,4,50)) for _ in range(24)])
    nonid+=o.normalize_profile(p)!=p
    day=[rnd.uniform(.2,3.5) for _ in range(24)]
    for z in (o,q): z.hourly_profile=p; z.profile_weekday=day; z.daytype_samples=[0,0]
    bad+=o.pattern_for(False)!=q.pattern_for(False)
rep("pattern_for w==0",bad,N); rep("normalize idempotent",nonid,N)
bound=0
for i in range(20000):
    p=[rnd.uniform(.2,3.5) for _ in range(24)]; a=float(np.mean(p)); p=[v/a for v in p]; bound+=abs(float(np.mean(p))-1)==1e-12
rep("mean at 1e-12",bound,20000)
from heatpump_optimizer import dhw_schedule as S
def rs():
    T=lambda:f"{rnd.randrange(24):02d}:{rnd.choice(('00','15','59'))}"
    return rnd.choice((", ",",",";")).join(rnd.choice(("","","Mo ","sa,su ","weekdays ","daily ","Fr-Mo "))+rnd.choice((f"{T()}-{T()}","00:00-24:00","00:00-00:00","","12:00-00:00","00:00-12:00")) for _ in range(rnd.randrange(5)))
def tr(f,*a):
    try: return f(*a)
    except Exception as e: return type(e).__name__,str(e)
specs=["",None," ",";"]+[rs() for _ in range(6000)]
alts=[("    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:","    if False:"),("merged[0][0] <= 0.0","merged[0][0] < 0.0"),("merged[0][1] >= 24.0","merged[0][1] > 24.0"),("        if not wins:","        if False:")]
def raws(n):
    src=open(P+"dhw_schedule.py").read(); i=-1
    for _ in range(n): i=src.index("    if not raw:",i+1)
    return src[:i]+src[i:].replace("    if not raw:","    if False:",1)
ms=[(b,mod("dhw_schedule",a,b)) for a,b in alts]
for n in (1,2):
    m=types.ModuleType("heatpump_optimizer.y%d"%n); m.__package__="heatpump_optimizer"; sys.modules[m.__name__]=m; exec(raws(n),m.__dict__); ms.append((f"not raw #{n}",m))
ws=lambda s:tr(lambda x:S.parse_weekly_windows(x),s)
for b,m in ms:
    bad=0
    for s in specs:
        w=ws(s); bad+=tr(m.parse_windows,s)!=tr(S.parse_windows,s) or tr(m.parse_weekly_windows,s)!=w or (isinstance(w,list) and m.format_weekly_windows(w)!=S.format_weekly_windows(w))
    bad+=m.format_weekly_windows([[]]*7)!=S.format_weekly_windows([[]]*7); rep("schedule "+b.strip(),bad,len(specs))
from heatpump_optimizer import price_model as M
t=datetime(2026,1,7,tzinfo=U)
reps=[("max(float(np.mean(updated)), 1e-6)","(float(np.mean(updated)))"),("np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)","(updated.mean(axis=1, keepdims=True))"),("if trust <= 0.0:","if trust < 0.0:"),("if trust <= 0.0:","if False:"),("if var <= 0.0:","if var < 0.0:"),("if var <= 0.0:","if False:")]
for a,b in reps:
    m=mod("price_model",a,b); bad=n=0
    for i in range(150):
        A,B=M.PriceShapeModel(),m.PriceShapeModel()
        if i%3==0:
            pay={"shapes":[[rnd.choice((1e-300,1,5e-9)) for _ in range(24)] for _ in range(2)],"days":rnd.choice(([-3,-1],[0,0],[5,5],["x",1])),"quarter_days":rnd.choice(([-3,-1],[0,0],[2,2])),"quarter_factors":[[rnd.random() for _ in range(96)] for _ in range(2)],"residual_var":[[rnd.uniform(-1,1) for _ in range(24)]]*2}
            A,B=M.PriceShapeModel.from_dict(pay),m.PriceShapeModel.from_dict(pay)
        for j in range(4):
            w=t+timedelta(days=j,hours=rnd.randrange(24),minutes=rnd.choice((0,15,45)))
            n+=1; bad+=A.quarter_factor(w)!=B.quarter_factor(w) or A.sigma(w,1.3)!=B.sigma(w,1.3) or A.sigma(w,-.2)!=B.sigma(w,-.2)
            h=[rnd.choice((0,-1,.01,1,900,rnd.random())) for _ in range(24)]; qv=[rnd.choice((0,-1,.01,1,900,rnd.random())) for _ in range(96)]
            A.observe_day(w,h);B.observe_day(w,h);A.observe_day_quarters(w,qv);B.observe_day_quarters(w,qv); bad+=A.as_dict()!=B.as_dict()
    rep("price "+b,bad,n)
