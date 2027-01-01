"""The record's own facts: #5100's two figures, #5110's count, a step back of the clock, and a restart.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/record.py   (runs on the base and on the spike)
"""
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as N
sys.path[:0] = ["tests", "custom_components"]
from heatpump_optimizer import boost  # noqa: E402

T, M = datetime(2026, 1, 14, 12, tzinfo=timezone.utc), timedelta(minutes=1)
s = boost.BoostState(); s.set("space", True, T, duration=15 * M); s.set("space", True, T + 20 * M, duration=15 * M)
print(f"RESULT first_boost_kept_s={s.space_boosted.total_seconds():.0f} (900 is right)")
b = boost.BoostState(); b.set("space", True, T, block=True, duration=15 * M); b.set("space", True, T + 45 * M, block=True, duration=15 * M)
print(f"RESULT block_booked_s={b.space_boosted.total_seconds():.0f} (900 is right)")
c = boost.BoostState(); c.set("space", True, T, duration=120 * M); c.expire(T - 180 * M)
print("RESULT clock_back_3h: live two hours later", c.active("space", T - 61 * M), "over after", not c.active("space", T - 60 * M))
held = 0
for ok in ({}, {"tank_measured": False}):
    snap = N(disinfecting=False, cycle_refused=False, state=N(dhw_temperature=45.0), plan=None, config=None, hass=None, action={}, plan_stale=False,
             params=N(dhw_min_temp=45.0, dhw_store=N(store_temp_for_tap=lambda t: t)), **ok)
    boost._window_open = lambda *_a: True
    print("RESULT dhw_block_held_off", "measured" if not ok else "unmeasured", boost._dhw_floor(N(data={}), snap, T))
