import sys; sys.path[:0]=["custom_components","tests/hastub"]
from heatpump_optimizer.tariff import PeakTracker, CapacityTariff
from datetime import datetime, timezone
old={"month":"2026-12","peaks":[8.,7.,6.],"peak_days":["2026-12-13","2026-12-14","2026-12-15"],"closed_month":"2026-11","closed_peaks":[6.,5.5,5.],"window_key":"2026-12-15T11:00:00+00:00|60","window_sum":0.,"window_samples":1,"window_factor":1.,"window_wsum":0.,"window_weight":0.}
t=PeakTracker.from_dict(old); T=CapacityTariff(enabled=True,price_per_kw=1.)
print(t.billing_statements(T), getattr(t,"closed_days",None))
if hasattr(t,"close_ended"): t.close_ended(T,datetime(2026,12,16,tzinfo=timezone.utc))
print(t.billing_statements(T)); print(PeakTracker.from_dict(t.as_dict()).billing_statements(T))
for bad in ("x","|","2026-13-01T|60",""):
    u=PeakTracker.from_dict({**old,"window_key":bad}); 
    if hasattr(u,"close_ended"): u.close_ended(T,datetime(2026,12,16,tzinfo=timezone.utc))
    print(repr(bad),u.billing_statements(T)[-1])
