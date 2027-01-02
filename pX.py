"""The weather rows through both clock changes: every step against the hour it lies in, in UTC."""
import os
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")
from rig2 import *
from zoneinfo import ZoneInfo
TZ = ZoneInfo("Europe/Stockholm"); dt_util.DEFAULT_TIME_ZONE = TZ
UTC = timezone.utc
def f(u): return round((u - datetime(2026, 1, 1, tzinfo=UTC)).total_seconds() / 3600 % 1000 / 10 - 50, 3)
STYLE = {"utc": lambda u: u.isoformat(), "local offset": lambda u: u.astimezone(TZ).isoformat(), "other zone": lambda u: u.astimezone(timezone(timedelta(hours=-5))).isoformat(), "datetime": lambda u: u.astimezone(TZ), "Z": lambda u: u.strftime("%Y-%m-%dT%H:%M:%SZ")}
def put(co, rows):
    if HEAD: co._weather.rows = rows
    else: co._weather_forecast = rows
def series(co, now):
    mid = now.replace(hour=0, minute=0, second=0, microsecond=0, fold=0); off = int((now.astimezone(UTC) - mid.astimezone(UTC)).total_seconds() / 60 / 15)
    got = co._weather_series(192, mid, off); first = mid.astimezone(UTC) + timedelta(minutes=15 * off)
    return first, got
async def main():
    print("TREE", "head" if HEAD else "base")
    hass, entry = LoopHass({}), FakeEntry(data=dict(BASE)); sensors(hass, NOW); weather(hass, NOW, 0.0, {"weather.home": {"forecast": []}}); co = make(hass, entry, NOW)
    for day in (datetime(2026, 10, 25, tzinfo=UTC), datetime(2027, 3, 28, tzinfo=UTC)):
        for h in (-28, -6, -2, -1, 0, 0.5, 1, 1.5, 2, 2.25, 20):
            u = day + timedelta(hours=h); now = u.astimezone(TZ); dt_util.freeze(now)
            for name, style in STYLE.items():
                base = u.replace(minute=0)
                for what, rng in (("fresh", range(0, 60)), ("held 10 h", range(-10, 50)), ("quarters", None), ("ended", range(-40, -2))):
                    if rng is None: stamps = [base + timedelta(minutes=15 * k) for k in range(0, 240)]
                    else: stamps = [base + timedelta(hours=k) for k in rng]
                    put(co, [{"datetime": style(s), "temperature": f(s), "wind_speed": 1.0, "precipitation": 0.0, "humidity": 80.0} for s in stamps])
                    first, got = series(co, now); bad = 0; worst = 0.0
                    for k, v in enumerate(got[0]):
                        at = first + timedelta(minutes=15 * k)
                        want_at = at if rng is None else at.replace(minute=0)
                        if what in ("ended",):
                            end = stamps[-1] + timedelta(hours=1)
                            while want_at >= end: want_at -= timedelta(days=1)
                        e = abs(v - f(want_at))
                        if e > 1e-9: bad += 1; worst = max(worst, e)
                    row = co._weather.outdoor_now(now) if HEAD else co._outdoor_now(now) if hasattr(co, "_outdoor_now") else None
                    print(f"{day:%m-%d} {h:+6.2f} {name:13s} {what:10s} wrong steps={bad} worst={worst:.2f} now={row} want={f(u.replace(minute=0)) if what != 'quarters' else f(u)}", flush=True)
asyncio.run(main())
