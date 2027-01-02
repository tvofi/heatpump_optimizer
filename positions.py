"""The three ready positions in every kind of house: positions.py OUT.jsonl <letters>

Anchored in the home's own day temperature, which the page does not change: lowest = day - 1, - 2 (the shipped settings, which are these homes' own), - 3; night half a degree above it, as shipped.
Whole and quick solve of each; `more` against the home's own settings; the saving against the thermostat is the month row's own rule on the plan's settled steps."""
import json
import os
import sys

from asks import *
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import ledger as L

T0, LATER = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 2, 2, tzinfo=timezone.utc)


def saving(j, r):
    o, i = j
    prices, dt = np.asarray(i.forecast.prices, float), o.config.dt_hours
    led = L.MonthlyLedger()
    water = r.dhw_power_schedule or [0.0] * len(r.power_schedule)
    for k, step in enumerate(r.settlement_schedule):
        kw = float(r.power_schedule[k]) + float(water[k])
        led.observe_spot_and_settle_savings(T0 + timedelta(hours=k * dt), float(prices[k]), {**step, "power": kw, "paid_pieces": ((dt, float(prices[k]), None),), "pv_export_price": o.config.pv_export_price, "grid_fee": 0.0}, kw * dt, dt)
    row = L.build_savings_row(led, "2026-01", LATER)
    bare = sum(float(s["baseline_kw"]) * float(p) for s, p in zip(r.settlement_schedule, prices)) * dt
    return {"thermostat_as_planned": round(bare, 2), "kwh": round(sum(float(x) for x in r.power_schedule) * dt, 1), "stored_kwh_th": round(sum(float(s["stored_kw_th"]) for s in r.settlement_schedule) * dt, 1)} | {k: row[k] for k in ("baseline_sek", "savings_sek", "comfort_sek", "stored_heat_sek")}


f = open(sys.argv[1], "a")
for letter in sys.argv[2]:
    h = next(x for x in HOUSES if x.startswith(letter))
    cfg, kn = HOUSES[h]["cfg"], CONT if " 2z" in h else KN
    day = float(cfg.get("comfort_temp_day", 21.0))
    (own_o, own_i), (p0, own) = job(h), one(job(h))
    more = lambda r, base: round(own_o.settled_apart(base, r, own_i), 2)
    q0 = one(job(h), p0, kn)[0]
    f.write(json.dumps(dict(house=h, at="own", lowest=cfg.get("min_temperature", 19.0), night=cfg.get("comfort_temp_night", 19.5), day=day, whole=own, saving=saving(job(h), p0))) + "\n")
    for name, low, night in (("warmest", 1, 0.5), ("cheapest", 3, 2.5)):
        ch = {"min_temperature": day - low, "comfort_temp_night": day - night}
        no = refused(h, ch)
        if no:
            f.write(json.dumps(dict(house=h, at=name, refused=no)) + "\n")
            continue
        j = job(h, ch)
        (r, w), (rq, q) = one(j), one(j, p0, kn)
        f.write(json.dumps(dict(house=h, at=name, lowest=day - low, night=day - night, more=[more(r, p0), more(rq, q0)], whole=w, quick=q, saving=saving(j, r))) + "\n")
        f.flush()
