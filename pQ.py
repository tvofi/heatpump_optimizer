"""The price fetch cycle by cycle, through the coordinator's own fetch: what is known, raised, said and shown."""
import os
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")
from rig2 import *
from zoneinfo import ZoneInfo
from heatpump_optimizer import const
import aiohttp
TZ = ZoneInfo("Europe/Stockholm"); dt_util.DEFAULT_TIME_ZONE = TZ
from homeassistant.helpers import issue_registry as ir
NOTICES = {}
_c, _d = ir.async_create_issue, ir.async_delete_issue
def create(hass, domain, issue_id, **k): NOTICES[issue_id] = (k.get("translation_key"), tuple(sorted((k.get("translation_placeholders") or {}).items()))); return _c(hass, domain, issue_id, **k)
def delete(hass, domain, issue_id): NOTICES.pop(issue_id, None); return _d(hass, domain, issue_id)
ir.async_create_issue, ir.async_delete_issue = create, delete
def day(d, step=60, val=lambda h: 1.0 + h / 100):
    """One local day's rows, hour by hour on the real clock, as a price entity or Tibber lists them."""
    start = datetime(d.year, d.month, d.day, tzinfo=TZ); end = (start + timedelta(days=1)).replace(tzinfo=TZ); out = []; t = start.astimezone(timezone.utc)
    while t < end.astimezone(timezone.utc):
        l = t.astimezone(TZ); out.append((l, round(val(l.hour + l.minute / 60) + d.day, 4))); t += timedelta(minutes=step)
    return out
def ent(rows): return [{"start": a, "end": a + timedelta(hours=1), "value": v} for a, v in rows]
def tib(rows): return [{"total": v, "startsAt": a.isoformat(), "level": "NORMAL"} for a, v in rows]
def body(today, tomorrow): return {"data": {"viewer": {"userId": "u1", "homes": [{"currentSubscription": {"priceInfo": {"current": None, "today": today, "tomorrow": tomorrow}}}]}}}
class Resp:
    def __init__(s, status, b): s.status, s.b = status, b
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def json(s, *a, **k):
        if isinstance(s.b, Exception): raise s.b
        return s.b
class Session:
    def __init__(s, reply): s.reply, s.asked = reply, 0
    def post(s, *a, **k):
        s.asked += 1; r = s.reply
        if isinstance(r, Exception): raise r
        return Resp(*r)
def known(co, now):
    mid = now.astimezone(timezone.utc).replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    steps = [mid + timedelta(minutes=15 * k) for k in range(192)]
    if HEAD: return co._price_feed.known_for(steps)
    return C.known_prices_for(co._prices, steps, dt_util.as_local)
async def one(co, hass, logs):
    logs.rows.clear(); before = len(hass.fired)
    try: r = await C.HeatPumpOptimizerCoordinator._fetch_tibber_prices(co); res = f"ok/{r}"
    except Exception as e: res = f"{type(e).__name__}({getattr(e, 'translation_key', None)})"
    await settle(hass); return res
def line(tag, now, co, res, logs):
    k = known(co, now); st = co.price_stale_hours() if hasattr(co, "price_stale_hours") else None
    lg = ";".join(f"{a[0]}:{c[:110]}" for a, _b, c, _x in logs.rows)
    print(f"{tag:34s} {now.astimezone(TZ):%d %H:%M} {res:44s} known={len(k):3d} first={k[0] if k else None} stale={st} notice={ {n: v for n, v in NOTICES.items() if 'price' in n} } log=[{lg}]", flush=True)
async def entity(tag, answer, times, unit="SEK/kWh"):
    NOTICES.clear(); hass = LoopHass({}); cfg = dict(BASE, price_source="entity", price_entity="sensor.np"); cfg.pop("tibber_token")
    entry = FakeEntry(data=cfg); logs = Logs(); logging.getLogger().addHandler(logs); co = None
    for now in times:
        dt_util.freeze(now); sensors(hass, now, -3.0); weather(hass, now, -3.0, {"weather.home": {"forecast": rows_of(now, -3.0)}})
        a = answer(now)
        if a is None: hass.states.set("sensor.np", FakeState("unavailable", attributes={}, last_updated=now))
        else: hass.states.set("sensor.np", FakeState("1.0", attributes={"unit_of_measurement": unit, **a}, last_updated=now))
        if co is None: co = C.HeatPumpOptimizerCoordinator(hass, entry)
        line(tag, now, co, await one(co, hass, logs), logs)
    logging.getLogger().removeHandler(logs)
async def tibber_seq(tag, bad, hours):
    NOTICES.clear(); hass = LoopHass({}); entry = FakeEntry(data=dict(BASE)); logs = Logs(); logging.getLogger().addHandler(logs); co = None
    t0 = datetime(2027, 1, 15, 14, 0, tzinfo=TZ)
    def good(now): d = now.astimezone(TZ).date(); return (200, body(tib(day(d, 15)), tib(day(d + timedelta(days=1), 15)) if now.astimezone(TZ).hour >= 13 else []))
    for h in hours:
        now = (t0.astimezone(timezone.utc) + timedelta(hours=h)).astimezone(TZ); dt_util.freeze(now)
        sensors(hass, now, -3.0); weather(hass, now, -3.0, {"weather.home": {"forecast": rows_of(now, -3.0)}})
        if co is None: co = C.HeatPumpOptimizerCoordinator(hass, entry)
        s = Session(good(now) if h in (0, hours[-1]) else bad(now)); C.async_get_clientsession = lambda *_a, **_k: s
        line(f"{tag}/{s.asked}", now, co, await one(co, hass, logs), logs)
    logging.getLogger().removeHandler(logs)
UNAUTH = {"errors": [{"message": "invalid token", "extensions": {"code": "UNAUTHENTICATED"}}], "data": None}
async def main():
    print("TREE", "head" if HEAD else "base")
    d1, d2 = datetime(2027, 1, 15).date(), datetime(2027, 1, 16).date(); d3 = d2 + timedelta(days=1)
    T = lambda d, h, m=0: datetime(d.year, d.month, d.day, h, m, tzinfo=TZ)
    ts = [T(d1, 12), T(d1, 13, 30), T(d1, 22), T(d1, 23, 45), T(d2, 0), T(d2, 0, 15), T(d2, 2), T(d2, 13, 30)]
    def normal(late):
        def a(now):
            d = now.date(); n = d + timedelta(days=1); have = (now.hour + now.minute / 60) >= late
            return {"raw_today": ent(day(d)), "raw_tomorrow": ent(day(n)) if have else [], "today": [v for _a, v in day(d)], "tomorrow": []}
        return a
    await entity("entity, tomorrow at 13", normal(13), ts)
    await entity("entity, tomorrow at 22", normal(22), ts)
    await entity("entity, tomorrow never", normal(25), ts)
    await entity("entity stays on yesterday to 01", lambda now: {"raw_today": ent(day(d1)), "raw_tomorrow": []} if now < T(d2, 1) else normal(13)(now), ts)
    await entity("entity gone 20-01, had tomorrow", lambda now: normal(13)(now) if now < T(d1, 20) or now > T(d2, 1) else None, ts)
    await entity("entity gone 20-01, no tomorrow", lambda now: normal(25)(now) if now < T(d1, 20) or now > T(d2, 1) else None, ts)
    await entity("empty lists 23-01", lambda now: normal(25)(now) if now < T(d1, 23) or now > T(d2, 1) else {"raw_today": [], "raw_tomorrow": []}, ts)
    await entity("cent unit", normal(13), ts[:2], unit="c/kWh"); await entity("cent symbol", normal(13), ts[:2], unit="¢/kWh")
    await entity("no unit", normal(13), ts[:2], unit=None)
    hrs = [0, 0.5, 1, 7, 33.5, 34, 35, 36]
    for tag, bad in {"500": lambda n: (500, None), "429": lambda n: (429, None), "400 plain": lambda n: (400, ValueError("no json")), "400 unauth": lambda n: (400, UNAUTH), "401": lambda n: (401, None), "200 unauth": lambda n: (200, UNAUTH),
                     "timeout": lambda n: asyncio.TimeoutError(), "refused": lambda n: aiohttp.ClientError("connection refused"), "200 not json": lambda n: (200, ValueError("Expecting value")), "200 list": lambda n: (200, []), "200 null": lambda n: (200, None),
                     "200 no contract": lambda n: (200, {"data": {"viewer": {"homes": [{"currentSubscription": None}]}}}), "200 no homes": lambda n: (200, {"data": {"viewer": {"homes": []}}}), "200 empty days": lambda n: (200, body([], [])), "200 null days": lambda n: (200, body(None, None)),
                     "200 other error": lambda n: (200, {"errors": [{"message": "Internal error"}], "data": None}), "200 data and errors": lambda n: (200, {**body(tib(day(n.date(), 15)), []), "errors": [{"message": "partial"}]}),
                     "200 tomorrow null": lambda n: (200, body(tib(day(n.date(), 15)), None)), "200 yesterday only": lambda n: (200, body(tib(day(n.date() - timedelta(days=1), 15)), []))}.items():
        await tibber_seq(tag, bad, hrs)
asyncio.run(main())
