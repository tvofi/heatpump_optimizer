import sys, time; from common import *; load(sys.argv[1])
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
want = ("1z", "2z", "3z", "1z-valve", "3z-valve"); r = []
for H, mk, s in houses():
    if H not in want: continue
    m = ThermalModel(mk() if H != "1z" else ThermalParameters()); f = m.simulate_step; f(s, 1.5, 0.0); best = []
    n = 6000 if "valve" not in H else 1500
    for _ in range(7):
        t = time.process_time()
        for _ in range(n): f(s, 1.5, 0.0)
        best.append((time.process_time() - t) / n * 1e6)
    r.append(f"{H}={min(best):.2f}")
print(sys.argv[1].rsplit("/", 1)[1], *r)
