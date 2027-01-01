#!/usr/bin/env python3
"""Findings D14-s1-73, D14-s1-75. Own measures under REAL clock shapes, not hand-dated days.
73 metric: capacity money booked for December (kW x 1) after a clock step back of S seconds taken just after midnight on 1 Jan; and the threshold the planner defends after a mid-month wrong-date blip.
75 metric: extra counted days and alarm/step day, per number of midnight flaps, in an otherwise ordinary run of days.
Reach metric: IANA zones whose local DATE runs backward in 2025-2040 (a cause with no clock fault).
Run (repo root): PYTHONPATH=tests/hastub python3 $HOME/verify-D14-1/v_rollover.py
--fix: the trackers patched in memory to ignore an earlier month/day (perturbation: all losses go to 0)."""
import os
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys; sys.path.insert(0,os.getcwd())
import zoneinfo; from datetime import datetime as DT, timedelta as TD, timezone as TZ
from custom_components.heatpump_optimizer import tariff as T, curve_learning as C, snapshots as S, ledger as L
import inspect
FIX='--fix' in sys.argv
if FIX:
    o=T.PeakTracker.observe
    def obs(self,when,*a,**k):
        if self.month and when.strftime('%Y-%m')<self.month: return
        return o(self,when,*a,**k)
    T.PeakTracker.observe=obs
    oc=C.CurveLearner.observe; C.CurveLearner.observe=lambda s,now,m: False if s.open_day and now.date().isoformat()<s.open_day else oc(s,now,m)
    os_=S.SnapshotRing.observe_bias; S.SnapshotRing.observe_bias=lambda s,now,b,h: False if s._last_day and now.date().isoformat()<s._last_day else os_(s,now,b,h)
tar=T.CapacityTariff(enabled=True,price_per_kw=1.0) if 'enabled' in inspect.signature(T.CapacityTariff).parameters else T.CapacityTariff()
print('tariff',tar)
def dec():
    p=T.PeakTracker()
    for d,kw in((13,8.),(14,7.),(15,6.)):
        for m in(0,30): p.observe(DT(2026,12,d,10,m),kw,tar)
        p.observe(DT(2026,12,d,11,0),.5,tar)
    return p
def booked(p,led):
    for m,k in p.billing_statements(tar): led.book_capacity(m,k,1.0)
    return led.line('2026-12','capacity')['sek']
for step in (0,2,30):   # seconds the clock is set back, read 1 s after midnight; meter samples every second
    p=dec(); led=L.MonthlyLedger(); booked(p,led); b=led.line('2026-12','capacity')['sek']
    t=DT(2026,12,31,23,59,50); i=0
    while i<60:
        now=t+TD(seconds=i-(step if i>11 else 0)); p.observe(now,0.5,tar); i+=1
    print(f'RESULT dec_capacity_kw_before={b:.2f} after_step_back_{step}s={booked(p,led):.2f} closed={p.closed_month}:{[round(x,2) for x in p.closed_peaks]}')
# one sample only on the wrong side
p=dec(); a=p.threshold_kw(tar); p.observe(DT(2026,11,30,23,55),.5,tar); p.observe(DT(2026,12,16,10,0),1.,tar); p.observe(DT(2026,12,16,11,0),.5,tar)
print(f'RESULT threshold_kw_before={a:.2f} after_midmonth_blip={p.threshold_kw(tar):.2f}')
for flaps in(0,1,2,3):
    c=C.CurveLearner(); s=S.SnapshotRing(); step_day=alarm=None; n=0
    for d in range(1,8):
        seq=[DT(2026,12,d,0,0,2)]
        if 1<d<=1+flaps: seq=[DT(2026,12,d,0,0,2),DT(2026,12,d-1,23,59,58),DT(2026,12,d,0,0,5)]
        for t in seq+[DT(2026,12,d,12)]:
            c.observe(t,1.0); s.observe_bias(t,2.0,True)
            if c.bias<0 and not step_day: step_day=d
            if s.alarmed and not alarm: alarm=d
    print(f'RESULT flaps={flaps} curve_first_step_on_day={step_day} bias_day7={c.bias:.2f} alarm_on_day={alarm} bias_days={s._bias_days}')
bad=[]
for z in sorted(zoneinfo.available_timezones()):
    zi=zoneinfo.ZoneInfo(z); t=DT(2025,1,1,tzinfo=TZ.utc); prev=t.astimezone(zi)
    while t.year<2041:
        t+=TD(days=1); q=t.astimezone(zi)
        if q.utcoffset()<prev.utcoffset():
            lo=t-TD(days=1); hi=t
            while hi-lo>TD(seconds=1):
                mid=lo+(hi-lo)/2
                if mid.astimezone(zi).utcoffset()==prev.utcoffset(): lo=mid
                else: hi=mid
            if hi.astimezone(zi).date()<(hi-TD(seconds=2)).astimezone(zi).date(): bad.append((z,hi.astimezone(zi).isoformat()))
        prev=q
print('RESULT zones_with_backward_local_date=%d'%len({b[0] for b in bad}),bad[:4])
print('RESULT thread_factor=1.0'); print('RESULT load1=%.2f'%os.getloadavg()[0])
