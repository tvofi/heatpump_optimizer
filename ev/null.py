import sys, random, os
sys.path[:0] = ["tests/hastub", "tests", "."]
from dataclasses import replace
from datetime import datetime, timezone, timedelta
import numpy as np
from custom_components.heatpump_optimizer import away
from custom_components.heatpump_optimizer.optimizer import OptimizationConfig
random.seed(7); bad = 0; n = 0
for i in range(5000):
    mt = random.choice([15.0, 18.0, 19.0, 20.5, 22.0])
    cfg = OptimizationConfig()
    cfg = replace(cfg, min_temp=mt, holiday_comfort_day=random.choice([None, 14.0, 25.0]), holiday_comfort_night=random.choice([None, 13.0, 24.0]))
    st = away.AwayState() if random.random() < .5 else replace(away.AwayState(), active=random.random() < .5, recovery_active=True, target_temperature=12.0)
    when = datetime(2026, 12, 19, random.randrange(24), random.randrange(60), tzinfo=timezone.utc)
    hol = random.choice([frozenset(), frozenset({(when + timedelta(days=1)).date()})])
    outdoor = random.choice([None, -20.0, 0.0, 5.0, 15.0])
    mold = random.choice([None, 5.0, 17.0, 30.0])
    f = away.delivered_floor_c(cfg, st, when, hol, outdoor, lambda a, m=mold: None if m is None else np.array([m]))
    n += 1
    if f != mt: bad += 1; print("DIFF", mt, f, st, hol, outdoor, mold)
print(f"NULL-CONTROL delivered_floor_c no setback: {n} draws, {bad} differ from configured min_temp")
# safety: with a setback, floor never below min(setback target, configured) nor below mold
lo = 0
for i in range(5000):
    mt = 19.0; tgt = random.choice([5.0, 10.0, 15.0, 21.0])
    st = replace(away.AwayState(), active=True, recovery_active=False, target_temperature=tgt)
    mold = random.choice([None, 4.0, 12.0, 17.0, 25.0])
    when = datetime(2026, 12, 19, random.randrange(24), tzinfo=timezone.utc)
    f = away.delivered_floor_c(replace(OptimizationConfig(), min_temp=mt), st, when, frozenset(), 0.0, lambda a, m=mold: None if m is None else np.array([m]))
    exp = min(mt, max(min(tgt, mt), mold if mold is not None else -1e9))
    if f != exp: lo += 1; print("SAFETY", tgt, mold, f, exp)
print(f"AWAY floor == min(configured, max(target, mold)) in 5000 draws: {lo} differ")
