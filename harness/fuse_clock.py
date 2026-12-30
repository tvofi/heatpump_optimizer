"""Does a verdict stored under a clock that ran ahead stop the fuse question on main? Run from the repo root."""
import sys, asyncio
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
from heatpump_optimizer import fuse_advisor as fa
now = datetime(2026, 12, 30, 12, tzinfo=timezone.utc)
for ahead in (timedelta(0), timedelta(days=1), timedelta(days=5), timedelta(days=40), timedelta(days=3650)):
    told = now + ahead
    adv = {"month": fa.month_key(told), "candidate_kw": 5.0}
    due, t = told + fa.EVERY, now
    while fa.advice_stands(adv, due, t) and t < now + timedelta(days=400): t += timedelta(hours=1)
    print(f"clock {ahead.days} d ahead when asked: asked again after {(t - now).total_seconds()/86400:.1f} d")
