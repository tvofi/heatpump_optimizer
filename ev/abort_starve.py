"""Reviewer-built harness: unconverged house, unlearned top, spread price,
a light house on which no 2-cycle probe step at the top fits the comfort
bound. Three presses on three nights; each press arms through .arm as a
press does. Prints the kind each press arms and its outcome."""
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.sysid import HousePlant
T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
HOUSE = HousePlant(ua=0.10, capacity=1.5, gains=0.3)
store = DrawRange()
s = sysid.SystemIdentification(sysid.SysIdConfig())
for night in range(3):
    t = T0 + timedelta(days=night)
    armed = s.arm(t, learner_samples=150, probe=store)
    for k in range(10):
        s.step(t + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, np.linspace(0.5, 2.0, 96), 150, 8.0,
               cop=3.0, plan_power_kw=2.0, house=HOUSE)
    print(f"night {night}: armed={armed} kind={s.kind} phase={s.phase} reason={s.result.reason!r}")
