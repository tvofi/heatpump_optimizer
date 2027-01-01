"""V2 of D12-s3-72. Simulated pump: 1 space heat, one hot-water excursion seen only by last_changed, a counter of a given step and
publishing lag; real HeatEnergyMeter + close_span. Run: python3 $HOME/verify-D12-3/v72_counter_sim.py
Metric: share of 400 random spans holding an excursion whose close admits the house learner, and the mean error of its space kW;
`probe` rows gate each cycle by the production tank-rise predicate as space_evidence does. `fix` = taint without the step."""
import common, random
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace as NS
from unittest import mock
from custom_components.heatpump_optimizer import heat_energy as he, pump_mode as pm
import math
T=datetime(2026,1,10,12,tzinfo=timezone.utc); P=NS(max_electrical_power=4.0,cop_nominal_floored=3.5,dhw_store=NS(capacity_kwh_per_c=0.2326))
orig=he.HeatEnergyMeter._fold_dhw_step
def fixed(s,h,at,o):
    la=s.heat.last_at
    if h is not None and s.heat.last is not None and la is not None and o and s.dwell.shares(la,at) is None: s._unseen|=s.dwell.unseen_within(la,at)
    return orig(s,h,at,o)
def span(rng,cad,q,lag,space,dhwkw,dur,probe):
    n=12 if cad==5 else 2; total=n*cad; j=rng.randrange(n); a=j*cad+rng.uniform(.1,cad-dur-.1); b=a+dur
    off=rng.uniform(0,q)
    def heat(t):
        t-=lag; d=max(0,min(t,b)-a); return max(-99,(t-d)/60*space+d/60*dhwkw)
    def rd(t): return 100+math.floor((heat(t)+off)/q)*q
    def tank(t): return 45+max(0,min(t,b)-a)/60*dhwkw/0.2326
    m=he.HeatEnergyMeter(); m.heat.quantum=q; res=None; prev=None
    for k in range(-2,n*2+1):
        t=k*cad; at=T+timedelta(minutes=t); ch=T+timedelta(minutes=b) if t>=b else T-timedelta(hours=5)
        m.observe_cycle(at,NS(mode=pm.MODES[pm.MODE_HEAT],mode_live=True,mode_changed_at=ch,duty=None,duty_since=None),NS(entity_id="sensor.h",ok=True,value=rd(t)),None,float(cad),(0.25,1.5),P,tank(t) if probe else None,sees_dhw=True)
        ok=not m.unplanned_charge((1.0,0.0),0.2326)
        c=he.close_span(m,{"house":ok,"lower":ok,"cop":ok},(space/3.5,0.0),"s",at,3.5,"unaligned",lambda *x:x,"blended_duty")
        if c.space_kw is not None or c.refusal:
            s0=c.interval[1] if c.interval else None
            if c.interval:
                x0=(s0-T).total_seconds()/60; x1=(c.interval[2]-T).total_seconds()/60
                if x0<=a and b<=x1 or (x0<b+lag<=x1): 
                    if c.house: res=(c.space_kw-space)
    return res
for cad,dur in ((30,20),(30,8),(5,4)):
  for q,lag in ((0.1,0),(1.0,0),(1.0,30),(0.1,30)):
    for probe in (False,True):
      o=[]
      for f in (False,True):
        rng=random.Random(7)
        with mock.patch.object(he.HeatEnergyMeter,"_fold_dhw_step",fixed if f else orig):
            r=[span(rng,cad,q,lag,rng.choice((1.5,2.5,4.0)),8.0,dur,probe) for _ in range(400)]
        r=[x for x in r if x is not None]; o.append((len(r)/400,sum(r)/len(r) if r else 0))
      print(f"RESULT cadence={cad} excursion={dur}min step={q} lag={lag}min probe={probe} admitted={o[0][0]:.3f} mean_space_err={o[0][1]:+.2f} kW fix_admitted={o[1][0]:.3f}")
common.tail()
