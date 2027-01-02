"""A burner needs minutes to start and the tank is read every half hour: when is a short reading a failure?

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub:spike python3 spike/lag.py
Minute by minute, 30 days, four draws of spike/handback.py, tank read every 30 minutes in half degrees. The pump charges only
while the tank is its own and short, to 50 C, 7 kW heat (the kindest pump to the source).
Arms: first (handed back on the first short reading), second (on the second in a row), deep (the prototype: on the second,
or on the first when it is more than 3 K under the minimum).
Metrics: share of time the source is trusted; hand-backs in 30 days; pump's heat kWh a day; K h a day under the minimum in the use windows.
Null control: a boiler that starts at once at 50 C never falls short: 1.00, 0, 0, 0 in every arm.
"""
import sys, types
import numpy as np
import handback as hb
from dataclasses import replace
from types import SimpleNamespace as NS
from heatpump_optimizer import hybrid_source as real
src = open(real.__file__).read(); mark = "store_short_of_tap(params, tank + SEEN_RISE_K)"
assert src.count(mark) in (1,)
CFG = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_owns_dhw": True, "dhw_temp_entity": "sensor.t"}


def module(depth):
    m = types.ModuleType("heatpump_optimizer.hybrid_source_" + str(depth).replace(".", "_").replace("-", "m")); m.__package__ = "heatpump_optimizer"; sys.modules[m.__name__] = m
    exec(compile(src.replace(mark, "store_short_of_tap(params, tank + DIP_K)"), real.__file__, "exec"), m.__dict__); m.DIP_K = depth; m.offered = lambda config: True
    return m


ARMS = {"first": module(-1e9), "second": module(1e9), "deep": module(3.0)}
BOILERS = {"50-60 12 kW  0 min": (50, 60, 12, 0, None), "45-50 12 kW  5 min": (45, 50, 12, 5, None), "45-50 12 kW 10 min": (45, 50, 12, 10, None), "46-55 12 kW 10 min": (46, 55, 12, 10, None),
           "48-56  3 kW  5 min": (48, 56, 3, 5, None), "50-60 12 kW 10 min": (50, 60, 12, 10, None), "42-55 12 kW  5 min": (42, 55, 12, 5, None), "45-50 dead from day 2": (45, 50, 12, 5, 1)}
P, _, _ = hb.house(True, 8.0)
C, LOSS = P.dhw_store.capacity_kwh_per_c, P.dhw_cooling_rate / 60.0
SW = NS(ok=True, flag=True, stale=False, value=1)


def life(hs, on, off, kw, lag, dead, seed, days=30, every=30):
    use = hb.draws(seed, days + 1, P.dhw_draw_power * 24.0)
    seen, tank, wait, pump, since, backs, trusted, heat, short = hs.Observed(), 50.0, None, False, False, 0, 0, 0.0, 0.0
    was = True
    for m in range(days * 1440):
        if m % every in (0,):
            r = round(tank * 2) / 2
            seen = replace(seen, **hs.cycle_fields(seen, CFG, hs.HybridFlags(enabled=True), P, NS(read_bool=lambda *a, **k: SW, read=lambda key: NS(ok=True, ok_value=r, value=r)), cooling=False, pump_heats=since))
            since = pump
            backs += was and not seen.makes_hot_water; was = seen.makes_hot_water
        trusted += was
        tank -= LOSS + use[m // 15] / 60.0 / C
        if dead is None or m < dead * 1440:
            wait = (0 if wait is None else wait + 1) if (wait is not None or tank <= on) else None
            if wait is not None and wait >= lag:
                tank = min(off, tank + kw / 60.0 / C)
                if tank >= off: wait = None
        pump = (not was) and (tank < 45.0 or (pump and tank < 50.0))
        if pump:
            tank += 7.0 / 60.0 / C; heat += 7.0 / 60.0; since = True
        h = (m / 60.0) % 24
        if 6.0 <= h < 9.0 or 17.0 <= h < 23.0: short += max(0.0, 45.0 - tank) / 60.0
    return trusted / (days * 1440), backs, heat / days, short / days


for name, b in BOILERS.items():
    print(f"{name:22s} " + " | ".join(f"{arm} " + "{:.2f} {:5.1f} {:5.2f} {:5.2f}".format(*np.mean([life(hs, *b, s) for s in range(4)], axis=0)) for arm, hs in ARMS.items()), flush=True)
