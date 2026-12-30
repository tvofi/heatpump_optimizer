"""The flat fee: plan energy, bill, comfort by uniform fee, both trees."""
import sys, numpy as np
from datetime import datetime, timezone
from golden import make
import golden
from profiles import solve_inputs
G = getattr(golden, "START", None) or getattr(golden, "_START", None) or datetime(2026, 1, 15, tzinfo=timezone.utc)
print("start", G)
for add in map(float, sys.argv[1:]):
    s = make(price_profile="flat"); r = s["optimizer"].optimize(inputs=solve_inputs(initial_state=s["state"], prices=s["prices"]+add, outdoor_temps=s["outdoor"],
        wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"], start_time=G))
    sp, dh = np.asarray(r.power_schedule), np.asarray(r.dhw_power_schedule); t = sp+dh
    rm = np.asarray(r.room_temp_trajectory); 
    end = {k: round(float(np.asarray(getattr(r, k))[-1]), 3) for k in dir(r) if k.endswith("_trajectory") and np.ndim(getattr(r, k)) == 1 and len(getattr(r, k))}
    print(f"fee {add}: day {t[24:88].sum()*.25:.2f} night {(t[:24].sum()+t[88:].sum())*.25:.2f} | space {sp.sum()*.25:.2f} dhw {dh.sum()*.25:.2f} | dhw day {dh[24:88].sum()*.25:.2f} | room {rm.min():.2f}..{rm.max():.2f} mean {rm.mean():.3f} | status {getattr(r,'status',getattr(r,'optimization_status',None))} end {end}", flush=True)
