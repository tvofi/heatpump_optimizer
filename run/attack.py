# reviewer's probe: None against (today, 0 kW) on inputs the change's harness leaves out: masks, offsets, window lengths, 15-min steps, horizons past the last day,
# infinite and zero thresholds, undated peaks, stored 0 kW peaks, NaN windows, and the live guard's threshold.
import sys, warnings; warnings.simplefilter("ignore")
sys.path[:0]=["tests","tests/hastub","."]
import golden as G, importlib, numpy as np
from dataclasses import replace
from datetime import datetime, timedelta
PK=G.HeatPumpOptimizer.__module__.rsplit(".",1)[0]; T=importlib.import_module(PK+".tariff")
r=np.random.default_rng(7); bad=live=n=pl=0
same=lambda a,b: np.array_equal(np.asarray(a,float),np.asarray(b,float),equal_nan=True)
for i in range(20000):
    wm=int(r.choice([15,30,60,120])); steps=int(r.choice([48,96,192,288])); off=int(r.integers(0,max(1,wm//15)))
    when=datetime(2026,3,int(r.integers(1,28)),int(r.integers(0,24)),int(r.choice([0,15,30,45])))
    th=float(r.choice([0.,float("inf"),r.uniform(0,8),r.uniform(0,8)])); k=int(r.integers(1,6))
    nw=len(T.plan_window_days(steps//4,wm,when)); cut=int(r.integers(1,nw+1))
    b=T.PeakBilling(th,20.,wm,.25,k,offset_steps=off,window_factors=None if r.random()<.4 else r.choice([0.,.5,1.],int(r.integers(1,nw+2))),
        window_days=T.plan_window_days(steps//4,wm,when)[:cut] if r.random()<.9 else None,distinct_days=bool(r.random()<.8),today_peak=(when.toordinal(),0.0))
    x=r.uniform(0,9,(3,steps)).round(int(r.integers(0,3))); h=np.ones(steps)*r.choice([0.,1.])
    if i%50==0: x[1,5]=np.nan
    def ch(b): return [T.peak_cost(x[0],h,b)]+[f for hk in (None,T.DESCENT_HINGE_KW) for f in (T.peak_cost_smooth(x[0],h,b,hk),*T.peak_cost_batch(x,h,b,hk))]
    a=ch(b); c=ch(replace(b,today_peak=None)); bad+=not same(a,c); n+=1; pl+=not same(a,ch(replace(b,today_peak=(when.toordinal(),8.0))))
    m=int(r.integers(0,6)); tr=T.PeakTracker(month="2026-03",peaks=sorted(map(float,r.choice([0.,r.uniform(0,9),r.uniform(0,9)],m)),reverse=True),peak_days=[str(r.choice(["",f"2026-03-{int(r.integers(1,28)):02d}",when.date().isoformat()])) for _ in range(m)])
    tf=T.CapacityTariff(enabled=True,price_per_kw=60.,peaks_averaged=k,distinct_days=True); tp=tr.today_peak(tf,when)
    base=tr.threshold_kw(tf); live+= tr.threshold_kw(tf,when)!=(max(base,tp[1]) if tp[1]>0 else base)
print("bills",n,"differ",bad,"planted 8 kW differs",pl,"| live guard differs",live)
