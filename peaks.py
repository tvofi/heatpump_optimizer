"""Clock cases on the peak tracker. Run from a tree's root."""
import sys; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timezone
from heatpump_optimizer import tariff as T
t=lambda *a:datetime(*a,tzinfo=timezone.utc); tar=T.CapacityTariff(enabled=True,price_per_kw=1.0,peaks_averaged=1)
def run(seq):
    tr=T.PeakTracker(); out={}
    for when,kw in seq:
        if hasattr(tr,"close_ended"): tr.close_ended(tar,when)
        out.update(tr.billing_statements(tar)); tr.observe(when,kw,tar)
    return out
oct_=[(t(2026,10,10,h),k) for h,k in ((9,5.),(10,1.))]
nov=[(t(2026,11,d,h),2.) for d in (1,2,3) for h in (10,11)]
dec=[(t(2026,12,1,h),1.) for h in (0,1)]
print("right clock            ",run(oct_+nov+dec))
print("one reading, Nov, 9 kW ",run(oct_+[(t(2026,11,20,10),9.)]+[(t(2026,10,10,h),1.) for h in (11,12)]+nov+dec))
print("back clock: in Nov reads Oct, 9 kW",run(oct_+nov[:2]+[(t(2026,10,5,10),9.)]+nov[2:]+dec))
