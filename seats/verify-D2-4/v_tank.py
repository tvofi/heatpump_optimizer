"""D2-s4-02/05/75/76/78. Seeded, exact.
02 metric: extra standby loss the plan books, kWh/day for 300 L at 25 K: (learned-true)*24*C, sensor truncates or rounds to a step.
05/78 metric: non-finite published values after the PRODUCTION store boundary (store._sanitize) vs without it; organic non-finite rates.
75 metric: usage observations lost / all learned, and largest hourly-profile change, 8 weeks with a weekly departure during a settle window.
76 metric: kWh booked with since=closing interval minus since=held fall's own opening, over every placement of a real departure mark (drift.departed)."""
from vcommon import *
import numpy as np, math
from datetime import datetime,timedelta,timezone
from unittest import mock
from homeassistant.util import dt as du
from heatpump_optimizer import const as k, dhw_learning as dl, store as st, fabric_learning as fl
from heatpump_optimizer.comfort_learning import ComfortLearner
from heatpump_optimizer.drift import departed
from heatpump_optimizer.heat_energy import HeatStep
from heatpump_optimizer.learning_freeze import Sample
from heatpump_optimizer.thermal_model import ThermalParameters
import dataclasses, inspect
P=ThermalParameters.from_config({k.CONF_DHW_ENABLED:True,k.CONF_DHW_TEMP_ENTITY:"sensor.t",k.CONF_DHW_TANK_VOLUME:300.0,k.CONF_DHW_WINDOWS:"06:00-09:00,18:00-22:00"})
pub={}
async def nosave(*a,**kw): return None
def standby():
    s=dl.StandbyCooling(lambda:P,lambda **kw:pub.update(kw),nosave); return s
print("interval default", {n:getattr(k,n) for n in dir(k) if n.startswith("DEFAULT") and "INTERVAL" in n})
async def q(true,step,mode,cad):
    s=standby(); room=P.tank_room_temp; T=55.; prev=None; tail=[]
    for i in range(int(40*1440/cad)):
        r=T if not step else (math.floor(T/step+1e-9)*step if mode=="trunc" else round(T/step)*step)
        if prev is not None: await s.async_learn(prev,r,cad/60)
        prev=r; T=room+(T-room)*math.exp(-true/dl.DHW_COOLING_REFERENCE_DELTA*cad/60)
        if T<45: T,prev=55.,None
        if i*cad>20*1440: tail.append(s.rate)
    return float(np.mean(tail))
C=P.dhw_store.capacity_kwh_per_c
for step in (0,.1,.25,.5,1.0):
    v=[]
    for true in (.15,.3):
        for mode in ("round","trunc"):
            for cad in (15,30,60): v.append((asyncio.run(q(true,step,mode,cad))/true,true))
    x=[a for a,_ in v]; e=[(a-1)*t*24*C for a,t in v]
    result(f"02.step{step}",f"{np.mean(x):.2f}/{min(x):.2f}/{max(x):.2f}/{np.mean(sorted(x)[:-1]):.2f}",f"ratio mean/min/max/dropmax; extra kWh/day mean {np.mean(e):.2f} max {max(e):.2f}")
from heatpump_optimizer.const import buffer_cooling_rate_bounds as bb, default_buffer_cooling_rate as db
for step in (0,.1,.5,1.0):
    v=[]
    for cad in (15,30,60):
        b,tr=bb(300.),db(300.); rate,T,prev,tail=tr,50.,None,[]
        for i in range(int(40*1440/cad)):
            r=round(T/step)*step if step else T
            if prev is not None:
                f=fl.fold_buffer_cooling(rate,prev,r,cad/60,b,20.,longest_h=1.5)
                if f: rate=float(np.clip(f[1],*b))
            prev=r; T=20+(T-20)*math.exp(-tr/25*cad/60)
            if T<35:T,prev=50.,None
            if i*cad>20*1440: tail.append(rate)
        v.append(np.mean(tail)/tr)
    result(f"02.buffer.step{step}",[round(float(z),2) for z in v],"ratio at 15/30/60 min")
# 05 / 78
for raw in ("nan",float("nan"),"inf",float("inf"),1e300):
    d={"cooling_rate":raw,"cooling_samples":5}
    a=standby(); a.load({**d,"cooling_configured":a.configured}); b=standby(); b.load(st._sanitize({**d,"cooling_configured":b.configured}))
    result(f"05.stored_{raw!r}",f"direct={a.rate} through_store={b.rate} published={pub.get('dhw_cooling_rate')}")
bad=0
for x in (float("nan"),float("inf"),-300.,1e6):
    s=standby()
    try: asyncio.run(s.async_learn(x,50.,1.)); asyncio.run(s.async_learn(50.,x,1.))
    except Exception as err: print("  raises",type(err).__name__)
    bad+=not math.isfinite(s.rate)
result("05.organic_nonfinite_rates",bad,"of 4 hostile readings")
base={**ComfortLearner().as_dict(),'configured_weight':1.0,'learned_weight':2.0,'evidence':5.0,'overrides':3}; print("  comfort keys",list(base))
nb=0
for key in base:
    if isinstance(base[key],(int,float)) and not isinstance(base[key],bool):
        for x in (float("nan"),float("inf")):
            fin=[]
            for y in ({**base,key:x},st._sanitize({**base,key:x})):
                o=ComfortLearner.from_dict(y,configured_weight=1.0); vals=[float(z) for z in (o.learned_weight,o.evidence)]; fin.append(all(map(math.isfinite,vals)))
            result(f"78.comfort.{key}.{x}",f"direct_finite={fin[0]} through_store_finite={fin[1]}"); nb+=not fin[1]
result("78.nonfinite_through_store",nb)
# learner for 75/76
def learner(frozen,heat):
    class FS:
        def __init__(s,*a,**kw): pass
    with mock.patch.object(dl,"QuarantiningStore",FS):
        L=dl.DhwProfileLearner(None,"v",lambda:P,publish=lambda **kw:None,frozen=frozen,heating_active=lambda:heat[0],external_heat_active=lambda:False,tank_entity="sensor.t")
    L.async_save_profile=nosave; L.async_save_draws=nosave; return L
async def weeks(fix):
    away=[False]; heat=[False]; fz=lambda e,*,sample=None,evidence=None,since=None:"away" if away[0] and sample==Sample.TANK_DRAW else None
    L=learner(fz,heat); n=[0]; lost=[0]; o=L.async_learn_usage
    async def tap(prev,drop,*a,**kw): n[0]+=drop>=.15; await o(prev,drop,*a,**kw)
    L.async_learn_usage=tap; adv=L.charge_settle.advance
    def adv2(h,s,obs):
        rk,due=adv(h,s,obs)
        if away[0] and due: lost[0]+=sum(d[1]>=.15 for d in due); adv2.due=due
        return rk,due
    L.charge_settle.advance=adv2; adv2.due=[]
    r=np.random.default_rng(3); T=52.; t=datetime(2026,1,5,tzinfo=timezone.utc)
    for i in range(56*48):
        h=(i%48)/2; d=i//48; du.freeze(t)
        away[0]= d%7==5 and 8.5<=h<18
        heat[0]= T<46 or (7.<=h<8 and T<51)
        await L.async_learn_dynamics(round(T,1))
        if fix and away[0] and adv2.due:
            for d5 in adv2.due: await L.async_learn_usage(*d5[:4],False,weekend=d5[4])
        adv2.due=[]
        T+=3. if heat[0] else -.1
        if not away[0] and h in (7.,7.5,8.,19.,20.,21.): T-=r.uniform(.5,2.5)
        t+=timedelta(minutes=30)
    du.freeze(None); return n[0],lost[0],np.array(L.hourly_profile)
a,b=asyncio.run(weeks(False)),asyncio.run(weeks(True))
result("75.lost_observations",a[1],f"of {a[0]+a[1]} in 56 days with 8 departures"); result("75.max_hour_profile_change",round(float(np.max(np.abs(a[2]-b[2]))/np.max(b[2])),4),"share of the peak hour")
print("  HeatStep",inspect.signature(HeatStep),"SPAN",dl.SPAN_CLOSE_ALLOWANCE_H)
def mkheat(dt,kwh): return HeatStep(kwh,kwh,dt,.01)
async def run76(mark_i,own,late=False):
    marks=[("away",None)]; now=[None]; fz=lambda e,*,sample=None,evidence=None,since=None: departed(marks,since) if sample==Sample.TANK_DRAW else None
    L=learner(fz,[False]); real=L._learn_fall
    async def lf(fall,*a,**kw):
        if own and kw.get("since") is not None: kw["since"]=fall.now-timedelta(hours=fall.dt_h)
        await real(fall,*a,**kw)
    L._learn_fall=lf; t=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
    seq=[(55.,0),(54.9,0),(51.,0),(49.,.0),(52.,1.5),(54.,1.5),(53.9,0),(53.8,0)]
    for i,(T,h) in enumerate(seq):
        du.freeze(t)
        if mark_i is not None and i==mark_i and not late: marks[0]=("away",t-timedelta(minutes=5))
        if mark_i is not None and late and i==mark_i+3: marks[0]=("away",t-timedelta(minutes=95))
        await L.async_learn_dynamics(T,mkheat(.5,h)); t+=timedelta(minutes=30)
    du.freeze(None); s=L.draw_stats; return sum(x for v in s.reservoirs.values() for x in v)+s._open_kwh
rows=[(m,asyncio.run(run76(m,False)),asyncio.run(run76(m,True))) for m in [None,*range(1,8)]]
print("  mark at interval -> (production, own-opening)",[(m,round(x,3),round(y,3)) for m,x,y in rows])
result("76.max_kwh_difference_real_marks",round(max(abs(x-y) for _,x,y in rows),4),"kWh over 8 placements")
rows=[(m,asyncio.run(run76(m,False,True)),asyncio.run(run76(m,True,True))) for m in range(1,5)]
result("76.control_backdated_mark",round(max(abs(x-y) for _,x,y in rows),4),"kWh (a mark stamped 95 min late, which production never writes)")
close()
