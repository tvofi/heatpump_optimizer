"""Does the line after a fold that keeps the watch's last scale do anything? Held rows let out in one cycle fold several times between two readings of the watch."""
import sys
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import math, m6
from real_house import RealHouse
from heatpump_optimizer import plan_echo as pe
n = {"restarts": 0, "jumps": 0}
mean = pe.PlanEcho._mean
def spy(self, scale, in_force, ratio):
    if self.rows and abs(in_force - self.last) > pe.ECHO_JUMP:
        n["jumps"] += 1
    return mean(self, scale, in_force, ratio)
pe.PlanEcho._mean = spy
from datetime import timedelta
import numpy as np
for true in (0.6, 0.8, 1.4):
    for asks in ("flat", "max", "moving"):
        n["jumps"] = 0
        h, rng = RealHouse(3, 3.0), np.random.default_rng(5)
        for i in range(40 * 26):
            ask = 3.0 * (0.6 if asks == "flat" else 1.0 if asks == "max" and rng.random() < 0.6 else float(rng.uniform(0.34, 0.86)))
            h.cycle(m6.T0 + timedelta(days=i // 26, minutes=30 * (i % 26)), ask, min(3.0, ask * h.scale / true))
        print(true, asks, "jumps", n["jumps"], h.state()[:60], flush=True)
