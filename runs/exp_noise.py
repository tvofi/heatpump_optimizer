import sys, numpy as np
from datetime import datetime
from golden import make
from profiles import solve_inputs
for eps in map(float, sys.argv[2:]):
    s = make(price_profile="flat"); add = float(sys.argv[1])
    r = s["optimizer"].optimize(inputs=solve_inputs(initial_state=s["state"], prices=(s["prices"]+add)*(1+eps), outdoor_temps=s["outdoor"], wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"], start_time=datetime(2026, 1, 15)))
    t = np.asarray(r.power_schedule)+np.asarray(r.dhw_power_schedule)
    sc = {k: round(v, 4) for k, v in vars(r).items() if isinstance(v, float)} if eps == 0 else {k: round(v, 4) for k, v in vars(r).items() if isinstance(v, float) and ("obj" in k or "cost" in k)}
    print(f"fee {add} eps {eps:g}: day {t[24:88].sum()*.25:.2f} night {(t[:24].sum()+t[88:].sum())*.25:.2f}", sc, flush=True)
