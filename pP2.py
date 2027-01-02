"""Prices at both ends: units, gaps, late lists, clock changes. One JSON line per case; `wrong` counts the steps whose
price differs from the one published for that very instant."""
from rig2 import *
import json, math
from zoneinfo import ZoneInfo
from heatpump_optimizer import price_model as PM
from heatpump_optimizer.inputs import normalize_price_per_kwh
TZ = ZoneInfo("Europe/Stockholm")
Q = timedelta(minutes=15)
class Own: pass
class St:
    def __init__(s, attrs, state="1.0"): s.attributes, s.state = attrs, state; s.entity_id = "sensor.price"
def day_rows(day, width, stamp, price):
    """One local day's rows; width in minutes; stamp: aware, utc, naive or a datetime."""
    start = datetime(day[0], day[1], day[2], tzinfo=TZ).astimezone(timezone.utc)
    nxt = (datetime(day[0], day[1], day[2]) + timedelta(days=1)).replace(tzinfo=TZ).astimezone(timezone.utc)
    out, at = [], start
    while at < nxt:
        loc = at.astimezone(TZ)
        text = {"aware": loc.isoformat(), "utc": at.isoformat(), "naive": loc.replace(tzinfo=None).isoformat(), "object": loc}[stamp]
        out.append({"start": text, "value": price(at)}); at += timedelta(minutes=width)
    return out
def price(at): return round(1.0 + 0.1 * ((at.timestamp() // 900) % 97) / 10, 4)
def hourly(at): return price(at.replace(minute=0, second=0, microsecond=0))
def known(rows, now, n=192):
    steps = [(now + i * Q).astimezone(TZ) for i in range(n)]
    return PM.known_prices_for(rows, steps, dt_util.as_local), steps
def parse(attrs, now):
    dt_util.freeze(now)
    try: got = PM.prices_from_entity_state(St(attrs), 1.0, 0.0, "SEK", owner=Own())
    except Exception as e: return f"RAISED {type(e).__name__}: {e}"
    return got
def show(tag, attrs, now, truth):
    rows = parse(attrs, now)
    if not isinstance(rows, list): print(json.dumps([tag, str(rows), getattr(rows, "kind", None)])); return
    k, steps = known(rows, now)
    wrong = [(i, v, truth(steps[i])) for i, v in enumerate(k) if truth(steps[i]) is None or abs(v - truth(steps[i])) > 1e-9]
    print(json.dumps([tag, f"rows={len(rows)}", f"known={len(k)}", f"wrong={len(wrong)}", [(steps[i].astimezone(TZ).isoformat(), round(v, 4), t) for i, v, t in wrong[:3]], len(wrong) and wrong[-1][0]]))
for u in [None, "", "SEK/kWh", "EUR/MWh", "€/MWh", "öre/kWh", "Öre/kWh", "ÖRE/KWH", "øre/kWh", "cent/kWh", "Cent/kWh", "ct/kWh", "c/kWh", "¢/kWh", "¢/KWh", "US¢/kWh", "USD/MWh", "€/kWh", "kr/kWh",
          "snt/kWh", "p/kWh", "£/MWh", "pence/kWh", "GBp/kWh", "cents/kWh", "c€/kWh", "€¢/kWh", "¢", "EUR/Wh", "EUR/GWh", "EUR / MWh", "¢/MWh", 5, ["¢/kWh"]]:
    try: got = normalize_price_per_kwh(100.0, u)
    except Exception as e: got = f"RAISED {type(e).__name__}"
    print(json.dumps(["unit", str(u), got]))
for name, d1, d2 in (("plain", (2027, 1, 15), (2027, 1, 16)), ("spring today", (2027, 3, 28), (2027, 3, 29)), ("spring tomorrow", (2027, 3, 27), (2027, 3, 28)),
                     ("autumn today", (2026, 10, 25), (2026, 10, 26)), ("autumn tomorrow", (2026, 10, 24), (2026, 10, 25))):
    for width, fn in ((60, hourly), (15, price)):
        for stamp in ("aware", "utc", "naive", "object"):
            for hour in (0, 1, 13, 23):
                now = datetime(*d1, hour, 0, tzinfo=TZ).astimezone(timezone.utc)
                show(f"{name} w{width} {stamp} now {hour:02d}", {"raw_today": day_rows(d1, width, stamp, fn), "raw_tomorrow": day_rows(d2, width, stamp, fn), "unit_of_measurement": "SEK/kWh"}, now, fn)
d1, d2 = (2027, 1, 15), (2027, 1, 16); now = datetime(2027, 1, 15, 13, tzinfo=TZ).astimezone(timezone.utc)
for width, fn in ((60, hourly), (15, price)):
    t, m = day_rows(d1, width, "aware", fn), day_rows(d2, width, "aware", fn)
    at_hour = lambda r: datetime.fromisoformat(r["start"]).astimezone(TZ).hour
    cut = lambda rows, lo, hi: [r for r in rows if not lo <= at_hour(r) < hi]
    U = {"unit_of_measurement": "SEK/kWh"}
    for tag, a in (("tomorrow missing", {"raw_today": t}), ("tomorrow None", {"raw_today": t, "raw_tomorrow": None}), ("tomorrow all None", {"raw_today": t, "raw_tomorrow": [{**r, "value": None} for r in m]}),
                   ("today missing", {"raw_tomorrow": m}), ("hour 15 missing", {"raw_today": cut(t, 15, 16), "raw_tomorrow": m}), ("hours 15-20 missing", {"raw_today": cut(t, 15, 21), "raw_tomorrow": m}),
                   ("hour 15 None", {"raw_today": [{**r, "value": None if at_hour(r) in (15,) else r["value"]} for r in t], "raw_tomorrow": m}),
                   ("this hour missing", {"raw_today": cut(t, 13, 14), "raw_tomorrow": m}), ("rest of today missing", {"raw_today": cut(t, 14, 24), "raw_tomorrow": m}),
                   ("ends at 22", {"raw_today": cut(t, 22, 24)}), ("raw and plain lists both", {"raw_today": t, "raw_tomorrow": m, "today": t, "tomorrow": m}),
                   ("raw without the end", {"raw_today": t, "today": t}), ("plain numbers beside raw", {"raw_today": t, "raw_tomorrow": m, "today": [r["value"] for r in t], "tomorrow": [r["value"] for r in m]}),
                   ("unsorted", {"raw_today": t[::-1], "raw_tomorrow": m[::-1]}), ("yesterday's lists", {"raw_today": day_rows((2027, 1, 14), width, "aware", fn), "raw_tomorrow": t}),
                   ("stale by two days", {"raw_today": day_rows((2027, 1, 12), width, "aware", fn), "raw_tomorrow": day_rows((2027, 1, 13), width, "aware", fn)}),
                   ("gap of a day", {"raw_today": day_rows((2027, 1, 14), width, "aware", fn), "raw_tomorrow": m})):
        show(f"w{width} {tag}", {**a, **U}, now, fn)
show("today w15, tomorrow w60", {"raw_today": day_rows(d1, 15, "aware", price), "raw_tomorrow": day_rows(d2, 60, "aware", hourly)}, now, lambda at: price(at) if at.astimezone(TZ).day in (15,) else hourly(at))
show("today w60, tomorrow w15", {"raw_today": day_rows(d1, 60, "aware", hourly), "raw_tomorrow": day_rows(d2, 15, "aware", price)}, now, lambda at: hourly(at) if at.astimezone(TZ).day in (15,) else price(at))
