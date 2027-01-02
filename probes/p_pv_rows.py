"""Which real-looking solar lists does the ceiling refuse whole? Args: the tree. No solve: pv_forecast.map_to_grid over one day, and the panels' page."""
import asyncio
import os
import sys
from datetime import UTC, datetime, timedelta

sys.path[:0] = [os.path.join(sys.argv[1], "custom_components"), os.path.join(sys.argv[1], "tests"), os.path.join(sys.argv[1], "tests", "hastub")]
from heatpump_optimizer import pv_forecast as f  # noqa: E402
from heatpump_optimizer.replay_doc import parse_pv_forecast_attributes  # noqa: E402

DAY = datetime(2026, 6, 15, tzinfo=UTC)
STEPS = [DAY + timedelta(minutes=15 * i) for i in range(96)]
HOURS = [0, 0, 0, 0, .1, .4, 1, 2, 3, 4, 4.6, 5, 5, 4.6, 4, 3, 2, 1, .4, .1, 0, 0, 0, 0]  # kWh in each hour, a 6 kWp roof


def at(h, m=0, s=0):
    return DAY + timedelta(hours=h, minutes=m, seconds=s)


def show(name, attrs):
    rows, unit, kind, err = parse_pv_forecast_attributes(attrs)
    if err:
        print(f"{name}: not parsed ({err})", flush=True)
        return
    values, covered, why = f.map_to_grid(rows, unit, kind, STEPS, 15)

    class S:
        state = "1"
        attributes = attrs

    class H:
        class states:  # noqa: N801
            get = staticmethod(lambda _e: S)

    page = asyncio.run(f.save_errors(H, ["sensor.pv"]))
    print(f"{name}: {int(covered.sum())} of 96 steps covered, {values.sum() / 4:.1f} kWh, highest {values.max():.1f} kW, {why}; the page: {page or 'taken'}", flush=True)


def energy(rows, unit="kWh", **more):
    return {"forecast": [{"start": t.isoformat(), "value": v, **({"end": e.isoformat()} if e else {})} for t, e, v in rows], "forecast_unit": unit, **more}


show("hourly energy, whole hours", energy([(at(h), None, v) for h, v in enumerate(HOURS)]))
for cut in (3540, 3570, 3595):
    first = at(10) + timedelta(seconds=cut)
    show(f"hourly energy from now, {3600 - cut} s before the hour, the hour's whole energy on the first row",
         energy([(first, None, HOURS[10])] + [(at(h), None, HOURS[h]) for h in range(11, 24)]))
    show("   the same with the energy left in the hour on the first row",
         energy([(first, None, HOURS[10] * (3600 - cut) / 3600)] + [(at(h), None, HOURS[h]) for h in range(11, 24)]))
show("hourly energy, sunrise and sunset stamps to the second",
     energy([(at(3, 31, 12), None, 0.0), (at(4), None, .1)] + [(at(h), None, HOURS[h]) for h in range(5, 20)] + [(at(20, 7, 41), None, 0.05)]))
show("hourly energy, sunset two seconds past the hour", energy([(at(h), None, HOURS[h]) for h in range(4, 20)] + [(at(20, 0, 2), None, 0.0)]))
show("hourly energy, one hour stamped twice, a second apart",
     energy([(at(h), None, HOURS[h]) for h in range(4, 12)] + [(at(11, 0, 1), None, 5.0)] + [(at(h), None, HOURS[h]) for h in range(12, 20)]))
show("quarter-hourly power in W", {"forecast": [{"start": t.isoformat(), "value": 1000 * HOURS[t.hour]} for t in STEPS], "forecast_unit": "W"})
show("Open-Meteo watts", {"watts": {t.isoformat(): 1000 * HOURS[t.hour] for t in STEPS}})
show("Solcast half-hours in kW", {"detailedForecast": [{"period_start": at(h, m), "pv_estimate": HOURS[h]} for h in range(24) for m in (0, 30)]})
show("a day's 30 kWh on one row with its end", energy([(at(0), at(24), 30.0)]))
show("one spike of 1e6 in a list in W",
     {"forecast": [{"start": t.isoformat(), "value": 1e6 if i == 40 else 1000 * HOURS[t.hour]} for i, t in enumerate(STEPS)], "forecast_unit": "W"})
