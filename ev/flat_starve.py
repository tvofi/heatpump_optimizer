"""Reviewer-built harness (not the finder's): an unconverged house (150 < 200
samples), an empty ceiling store (top unlearned), a flat price night.
Arms as a press does (SystemIdentification.arm with the probe store) and
steps ten 30-minute cycles from 23:00. Null arm: the same with a spread price."""
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.sysid import HousePlant

T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
HOUSE = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
for name, horizon in (("flat", np.full(96, 0.5)), ("spread", np.linspace(0.5, 2.0, 96))):
    s = sysid.SystemIdentification(sysid.SysIdConfig())
    s.arm(T0, learner_samples=150, probe=DrawRange())
    phases = []
    for k in range(10):
        s.step(T0 + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, horizon, 150, 4.0,
               cop=3.0, plan_power_kw=2.0, house=HOUSE)
        phases.append(s.phase)
    print(f"{name}: kind={s.kind} phases={phases} reason={s.result.reason!r}")
