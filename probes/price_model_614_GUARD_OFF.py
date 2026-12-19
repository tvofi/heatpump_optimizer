"""Probe: price_model.py:614 GUARD_OFF (_entries_by_day, `if not np.isfinite(value):` -> `if False:`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests python3 <scratchpad>/out/probes/price_model_614_GUARD_OFF.py
Instrumented: custom_components/heatpump_optimizer/price_model.py:_entries_by_day, read through
  PriceShapeLearner.fold (the learner the coordinator folds each fetched day into), and its summary() (the
  published price-prior attributes).
Fixture: one complete weekday (2026-01-14) of 96 quarter-hour entries, a cheap night (0.5) and an evening
  peak (2.0 over 17-20), with ONE quarter (12:15) delivered as total=NaN (float, as an entity attribute can
  carry it). Metric keys: learned (fold's return), weekday_days (summary), hourly_day_present (the day in
  hourly_from_entries), shape_h18 (the learned weekday shape at 18:00).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402

F = "custom_components/heatpump_optimizer/price_model.py"
L = 614
OLD = "        if not np.isfinite(value):"
ARMS = {"orig": None, "mutant": "        if False:", "null": OLD + "  # probe-null"}

t0 = datetime.fromisoformat("2026-01-14T00:00:00+01:00")
entries = []
for q in range(96):
    t = t0 + timedelta(minutes=15 * q)
    v = 2.0 if 17 <= t.hour < 20 else (0.5 if t.hour < 6 else 1.0)
    if t.hour == 12 and t.minute == 15:
        v = float("nan")
    entries.append({"startsAt": t.isoformat(), "total": v})

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    lr = mod.PriceShapeLearner()
    learned = lr.fold(entries)
    s = lr.model.summary()
    print(f"RESULT {arm}.learned={learned}")
    print(f"RESULT {arm}.weekday_days={s['weekday_days']}")
    print(f"RESULT {arm}.hourly_day_present={'2026-01-14' in mod.hourly_from_entries(entries)}")
    print(f"RESULT {arm}.shape_h18={s['weekday_shape'][18]}")
