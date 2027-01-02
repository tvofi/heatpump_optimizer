"""Ends: away beside a boost, an outage of prices, the learners' tail when a writer lapses by itself, stored documents."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, away as am
try:
    from heatpump_optimizer import wishes
except ImportError:
    wishes = None
M, H = timedelta(minutes=1), timedelta(hours=1)
NAME = "proto" if wishes else "base"
BORN = {}


def secs(d):
    return float(d.total_seconds() if hasattr(d, "total_seconds") else d)


def view(r):
    d = r.c.data or {}
    a = d.get("current_action") or {}
    return dict(sw=r.ents["switch.away"].is_on, act=d.get("away_active"), set=a.get("setpoint"), kw=a.get("power"), mode=a.get("mode"), min=d.get("min_temperature"))


async def step(r, minutes):
    for _ in range(minutes):
        for t in list(getattr(r.hass, "timers", [])):
            BORN.setdefault(id(t), (r.now, t))
        r.now += M; r.touch()
        hit = False
        for t in list(getattr(r.hass, "timers", [])):
            born = BORN.setdefault(id(t), (r.now, t))[0]
            if getattr(t[1], "__name__", "") in ("_due",) and r.now >= born + timedelta(seconds=secs(t[0])):
                r.hass.timers.remove(t); t[1](r.now); hit = True
        if hit:
            await r.drain()
        r.k = getattr(r, "k", 0) + 1
        if not r.k % 30:
            await r.c.async_refresh(); await r.drain()


async def s1():
    """Away until 71 minutes on, a boost that ends the same minute / five minutes before / after."""
    for gap in (None, 0, -5, 5):
        fresh(); BORN.clear()
        r = Rig(); await r.start(); await r.cycle(30); r.k = 0
        end = r.now + 71 * M
        await r.call("set_away", {"active": True, "return_time": end.isoformat()}); await r.settle()
        await step(r, 11)
        if gap is not None:
            await r.call("set_boost", {"channel": "dhw", "duration": 60 + gap}); await r.drain()
        over = 0
        for _ in range(95):
            await step(r, 1)
            over += bool(r.now >= end and view(r)["act"])
        print(f"RESULT {NAME} s1 boost ends {gap} min from away's end: plan still away {over} min after the end; now {view(r)} err={len(r.errors)}", flush=True)


async def s2():
    """Prices stop: away with an end, and its end passes."""
    from homeassistant.helpers.update_coordinator import UpdateFailed
    fresh(); BORN.clear()
    r = Rig(); await r.start(); await r.cycle(30); r.k = 0
    end = r.now + 50 * M
    await r.call("set_away", {"active": True, "return_time": end.isoformat()}); await r.settle()
    await step(r, 20)
    a = view(r)
    async def none():
        r.c._prices = []
        raise UpdateFailed("no price covers now")
    r.c._fetch_tibber_prices = none
    await step(r, 200)
    print(f"RESULT {NAME} s2 before outage {a}; 170 min after the end, prices still gone: {view(r)} ok={r.c.last_update_success} err={len(r.errors)}", flush=True)


async def s3():
    """A boost ends; who takes it out decides whether the learners get their tail."""
    fresh(); BORN.clear()
    r = Rig(); await r.start(); await r.cycle(30); r.k = 0
    await r.call("set_boost", {"channel": "space", "duration": 15}); await r.drain()
    held = boost.held_for(r.c)
    r.now += 16 * M; r.touch()
    if wishes:
        gone = wishes.book_of(r.c).lapse(r.now)   # what the hot-water sibling's ask() does
        print("RESULT proto s3 lapse() by another writer returned", [(w.kind, w.target) for w in gone], "tail", held.space_settle_until, "boosted", held.space_boosted, "frozen", boost.space_learning_frozen(r.c, r.now))
    held.expire(r.now)
    print(f"RESULT {NAME} s3 after expire: tail", held.space_settle_until, "boosted", held.space_boosted, "frozen", boost.space_learning_frozen(r.c, r.now), flush=True)


async def main():
    for f in (s1, s2, s3):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            try:
                await f()
            except Exception:
                import traceback; traceback.print_exc()
asyncio.run(main())
