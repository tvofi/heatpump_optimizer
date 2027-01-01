"""V2 of D17-s3-76. Metric: with two loaded entries in one Home Assistant and the real async_simulate, the solves entry 1 runs on a simulate_plan call
refused for entry 2's quiet window, whether entry 1's next simulate_plan within 3 s is answered rate_limited, and the seconds until it is not.
Order swapped as the control (the refusing entry first). Baseline 9b111749."""
from common import *  # noqa: F403
Q = {"quiet_off_windows": "14:00-18:00"}


async def one(tag, c1, c2):
    fresh(); a = Rig(c1, price=lambda t: .8, entry_id="e1"); b = Rig(c2, price=lambda t: .8, entry_id="e2"); await a.start(); b.hass = a.hass; b.now = a.now; b.touch(); await b._setup(True); n = []
    for r in (a, b):
        o = r.c.async_simulate
        async def w(*x, _o=o, _r=r, **k):
            y = await _o(*x, **k); n.append((_r.entry.entry_id, sorted(y)[:4], y.get("rate_limited"))); return y
        r.c.async_simulate = w
    err = await a.refused("simulate_plan", {"quiet_silent_windows": "15:00-17:00"}); k = list(n); n.clear()
    a.now += timedelta(seconds=1); a.touch(); await a.refused("simulate_plan", {"comfort_temp_day": 23.0}); first = list(n); n.clear(); a.now += timedelta(seconds=4); a.touch(); e2 = await a.refused("simulate_plan", {"comfort_temp_day": 23.0})
    print(f"  {tag}: {str(err)[:150]}; ran {k}; 1 s later {first}; 5 s later {n} {e2}")
    res(f"{tag}_solves_before_refusal", len(k), "count"); res(f"{tag}_next_call_rate_limited", sum(bool(x[2]) for x in first if x[0] == "e1"), "count"); res(f"{tag}_limited_after_5s", sum(bool(x[2]) for x in n), "count")
go({"second": lambda: one("quiet_entry_second", {}, Q), "first": lambda: one("quiet_entry_first", Q, {})})
