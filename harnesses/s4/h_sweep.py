"""Behaviour candidate at sysid.py:121: which sweep levels run when the optimization interval is not 30 min."""
from h_lib import *
import datetime as dt, types
s = mod("sysid")
for iv in (10, 30, 60, 120):
    x = types.SimpleNamespace(kind=s.KIND_SWEEP, _sweep=tuple((i, float(i)) for i in range(1, 7)), _step_hours=6 * s.CYCLE_HOURS, _step_power=1.0, config=s.SysIdConfig(), _finish=lambda n: None)
    s._hour_price_refusal = lambda *a: None
    seen = []; el = 0.0
    while True:
        el += iv / 60.0
        s._sweep_level(x, dt.datetime(2026, 1, 7, 1, tzinfo=dt.timezone.utc), el, 0.1, None)
        seen.append(x._step_power)
        if el >= x._step_hours: break
    print(f"interval {iv} min: levels commanded {seen} of 6, step ends after {el} h")
