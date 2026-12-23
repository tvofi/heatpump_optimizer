"""Reviewer's null: comfort bounds, pins and in-band comfort terms, digest per tree (equal at both ends = unmoved); over-ceiling digest must move."""
import sys, hashlib
sys.path[:0]=["custom_components","tests"]
import numpy as np, harness  # noqa
from datetime import datetime, timedelta, timezone, date
from heatpump_optimizer import optimizer as o
rng=np.random.default_rng(12); H={k:hashlib.sha1() for k in("bounds","pins","in_band","over")}
def add(k,*a):
    for x in a: H[k].update(b"N" if x is None else np.asarray(x,float).tobytes())
err=0
for c in range(400):
    two=bool(c%2)
    cfg=o.OptimizationConfig(min_temp=float(rng.uniform(14,20)),max_temp=float(rng.uniform(21,25)),comfort_weight=float(rng.choice([1,5,10])),
        holiday_comfort_day=18.0,holiday_comfort_night=16.0,holiday_dates=frozenset({date(2026,12,25)}))
    op=o.HeatPumpOptimizer(o.ThermalModel(o.ThermalParameters(two_zone_enabled=two)),cfg)
    n=int(rng.integers(1,97)); t0=datetime(2026,12,24,int(rng.integers(24)),tzinfo=timezone.utc)
    ts=[t0+timedelta(minutes=15*i) for i in range(n)]; hrs=np.array([t.hour+t.minute/60 for t in ts])
    for times in (None,ts,ts[:n//2],[]):
        mg=None if c%3 else rng.uniform(0,1,n//2+1); fl=None if c%5 else rng.uniform(12,18,n)
        r=op._build_comfort_bounds(hrs,n,mg,fl,step_times=times); add("bounds",*r[:3],*r[3])
    for p in (None,np.array([]),[1.0,0.0],rng.random(n+5)): add("pins",op._normalise_pins(p,n))
    m=16; f=lambda lo,hi:rng.uniform(lo,hi,(5,m+1)); tg=np.full(m,21.0);lo=np.full(m,19.0);hi=np.full(m,23.0);bd=np.full(m,2.0)
    add("in_band",*op._comfort_terms_batch(f(15,23),f(15,23),f(15,23),tg,lo,hi,bd))
    add("over",*op._comfort_terms_batch(f(20,25),f(20,25),f(20,25),tg,lo,hi,bd))
for k,h in H.items(): print("RESULT",k,h.hexdigest()[:16])
