"""Reviewer-built harness (not the finder's): 70 nightly presses on an unconverged
install with an empty ceiling store. Configs: flat price on a heavy house (probe
refused every night), spread price on a light house (no probe step fits), and the
null: spread price on the heavy house (the probe runs). Prints the kind armed per
night and counts fit nights."""
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.sysid import HousePlant
T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
HEAVY = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
LIGHT = HousePlant(ua=0.10, capacity=1.5, gains=0.3)
for name, house, horizon, top in (("flat-heavy", HEAVY, np.full(96, 0.5), 4.0),
                                  ("spread-light", LIGHT, np.linspace(0.5, 2.0, 96), 8.0),
                                  ("null-spread-heavy", HEAVY, np.linspace(0.5, 2.0, 96), 4.0)):
    store = DrawRange()
    s = sysid.SystemIdentification(sysid.SysIdConfig())
    row = []
    for night in range(70):
        t = T0 + timedelta(days=night)
        armed = s.arm(t, learner_samples=150, probe=store)
        k0 = s.kind if armed else "-"
        for k in range(14):
            s.step(t + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, horizon, 150, top,
                   cop=3.0, plan_power_kw=2.0, house=house)
        row.append(f"{k0[:5]}/{s.phase[:5]}")
    fits = sum(1 for r in row if r.startswith("fit/"))
    print(f"{name}: fit_arms={fits} {' '.join(row)}")
