"""Reviewer-built (not the finder's): flat_starve.py's setup, then a second
press after the first night, as the abort reason says the next press arms the fit."""
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.sysid import HousePlant
T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
HOUSE = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
for name, horizon, samples in (("flat", np.full(96, 0.5), 150), ("spread", np.linspace(0.5, 2.0, 96), 150), ("flat-converged", np.full(96, 0.5), 482)):
    s = sysid.SystemIdentification(sysid.SysIdConfig())
    for press in range(3):
        at = T0 + timedelta(days=press)
        armed = s.arm(at, learner_samples=samples, probe=DrawRange())
        phases = []
        for k in range(10):
            s.step(at + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, horizon, samples, 4.0, cop=3.0, plan_power_kw=2.0, house=HOUSE)
            phases.append(s.phase)
        print(f"{name} press {press}: armed={armed} kind={s.kind} missed={getattr(s,'probe_missed',None)} phases={phases[:3]}..{phases[-1]} reason={s.result.reason!r}")
