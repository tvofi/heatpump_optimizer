#!/usr/bin/env python3
"""D5-s4-07 behaviour half, the verifier's own read-back.

metric: over a week of 5-minute instants, those where the spec's own step_actions says silent but the window
        next_gchv_window returns (what a GCHV pump is told to hold) does not cover the instant.
null control: the same evening window ending at 23:00, and one daily window ending at midnight.
usage: PYTHONPATH=tests/hastub python3 gchv_midnight.py <export root>
"""
import sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests/hastub"]
from custom_components.heatpump_optimizer import quiet_windows as Q

def covers(win, h):
    return win is not None and (win[0] <= h < win[1] if win[0] < win[1] else h >= win[0] or h < win[1])

for spec in ("10:00-11:00, 20:00-24:00", "10:00-11:00, 20:00-00:00", "10:00-11:00, 20:00-23:00", "20:00-24:00",
             "10:00-11:00, 22:00-06:00"):
    t0 = datetime(2026, 1, 5, tzinfo=timezone.utc); silent = missed = 0
    for i in range(7 * 288):
        now = t0 + timedelta(minutes=5 * i)
        if Q.inside_silent(spec, None, now):
            silent += 1; missed += not covers(Q.next_gchv_window(now, spec), now.hour + now.minute / 60)
    at = Q.next_gchv_window(datetime(2026, 1, 7, 21, tzinfo=timezone.utc), spec)
    print(f"RESULT spec='{spec}' silent={silent} not_held={missed} wed_21h={at} fits_pump={Q.gchv_fits_pump(spec)}")
