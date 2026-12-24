"""D2-s3-05: the joint fold driven directly over 1500 dark intervals of a plant with scale 1.25, whose outdoor reading carries white noise.
Prints the fitted target scale's relative error. slow: a 3 K swing of 5 days' period; daily: the same swing over 24 h, which a fit
centred per hour cannot read, so it must leave the legacy fold in charge (None). From the repository root:
  PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import math
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import fabric_learning as fl
from heatpump_optimizer.thermal_model import ThermalParameters
p = ThermalParameters(); base, C = fl.house_loss_terms(p)
def run(noise, period_h, seed, true=1.25, g=0.5, n=1500):
    rng, m, t, out = np.random.default_rng(seed), fl.JointGainsMoments(), datetime(2026, 1, 1, tzinfo=timezone.utc), None
    fl.HOUSE_LOSS_ALPHA = 1.0  # the fold then returns its target itself
    for i in range(n):
        dt_true = 20.0 + 3.0 * math.sin(2 * math.pi * i * .5 / period_h); dT = dt_true + noise * rng.normal()
        z = g - base * true * dt_true
        r = (z + base * dT - p.internal_gains) * .5 / C
        out = fl.fold_joint_heat_loss_and_gains(m, 1.0, None, p, t, r, dT, .5); t += timedelta(minutes=30)
    return None if out is None else out[0] / true - 1
for name, per in (("slow", 120.0), ("daily", 24.0)):
    for s in (0.0, 1.0, 2.0):
        r = [run(s, per, k) for k in range(5)]
        print("RESULT", name, "noise", s, "scale_err", "none (legacy fold)" if None in r else "%+.4f (%+.4f to %+.4f)" % (np.mean(r), min(r), max(r)), flush=True)
