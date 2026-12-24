"""The sweep's own winter/tariff+cycle: least processor time of three solves, and the plan's hash."""
import hashlib
import sys
import time
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import numpy as np
from stress import build_case, sweep_combinations
c = dict(next(c for c in sweep_combinations() if c["label"] == "winter/tariff+cycle"))
c.pop("label")
ts = []
for _ in range(3):
    t = time.process_time()
    r = build_case(**c)["result"]
    ts.append(time.process_time() - t)
print(sys.argv[1], "least %.2f s of %s" % (min(ts), [round(x, 2) for x in ts]),
      hashlib.sha1(np.r_[r.power_schedule, r.dhw_power_schedule].tobytes()).hexdigest()[:12], repr(float(r.objective_value)), flush=True)
