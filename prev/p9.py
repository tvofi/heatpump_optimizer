"""The two ends on one timer: a boost pressed before an Away that ends with it, a clock stepped ahead, the changes of the clock in spring and autumn."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from zoneinfo import ZoneInfo
from heatpump_optimizer import boost
try:
    from heatpump_optimizer import wishes
except ImportError:
    wishes = None
NAME = "proto" if wishes else "base"
M, H = timedelta(minutes=1), timedelta(hours=1)


def secs(d):
    return float(d.total_seconds() if hasattr(d, "total_seconds") else d)


class Clock:
    """Timers fire on elapsed time; the wall clock may step."""
    def __init__(self, r): self.r, self.mono, self.born, self.k = r, 0.0, {}, 0
    async def go(self, minutes, watch=None, every=30):
        r = self.r
        for _ in range(minutes):
            for t in list(getattr(r.hass, "timers", [])): self.born.setdefault(id(t), (self.mono, t))
            r.now = (r.now.astimezone(timezone.utc) + M).astimezone(r.now.tzinfo); self.mono += 60; r.touch(); self.k += 1
            hit = False
            for t in list(getattr(r.hass, "timers", [])):
                b = self.born.setdefault(id(t), (self.mono, t))[0]
                if getattr(t[1], "__name__", "") in ("_due",) and self.mono >= b + secs(t[0]) - 1e-6:
                    r.hass.timers.remove(t); t[1](r.now); hit = True
            if hit: await r.drain()
            if not self.k % every:
                await r.c.async_refresh(); await r.drain()
            if watch: watch()


def away(r):
    d = r.c.data; a = d.get("current_action") or {}
    return d.get("away_active"), a.get("setpoint"), r.ents["switch.away"].is_on


async def reverse():
    """Boost first, Away with exactly the same end second; then the same with the clock a quarter ahead."""
    for step in (0, 20):
        fresh(); r = Rig(); await r.start(); await r.cycle(30); c = Clock(r)
        await c.go(5)
        await r.call("set_boost", {"channel": "dhw", "duration": 60}); await r.drain()
        end = r.now + 60 * M
        await r.call("set_away", {"active": True, "return_time": end.isoformat()}); await r.settle()
        await c.go(30)
        if step:
            r.now += step * M; r.touch()     # the clock jumps ahead; the timer does not
        over = [0]
        def w():
            if r.now >= end and away(r)[0]: over[0] += 1
        await c.go(60, w)
        print(f"RESULT {NAME} boost first, away second, one end, clock +{step}: plan away {over[0]} min past the end; switch {away(r)[2]} err={r.errors[:1]}", flush=True)


async def dst():
    tz = ZoneInfo("Europe/Stockholm"); old = dt_util.DEFAULT_TIME_ZONE; dt_util.DEFAULT_TIME_ZONE = tz
    try:
        for nm, t0 in (("spring, 23 h", datetime(2026, 3, 29, 0, 7, tzinfo=tz)), ("autumn, 25 h", datetime(2026, 10, 25, 0, 7, tzinfo=tz))):
            fresh(); r = Rig(t0=t0); await r.start(); c = Clock(r); await c.go(53)
            await r.call("set_boost", {"channel": "space", "duration": 180}); await r.drain()
            n = [0]; away_min = [0]
            def w():
                n[0] += bool((r.c.data["current_action"] or {}).get("boost_space"))
            await c.go(300, w)
            # across the change with a restart inside
            fresh(); r2 = Rig(t0=t0); await r2.start(); c2 = Clock(r2); await c2.go(53)
            await r2.call("set_boost", {"channel": "space", "duration": 180}); await r2.drain()
            began = r2.now
            await r2.restart(minutes=60); await r2.cycle(5)
            h = boost.held_for(r2.c)
            left = None
            if wishes:
                w2 = h.wish("space"); left = (w2.until.astimezone(timezone.utc) - began.astimezone(timezone.utc)) if w2 else None
            else:
                e = h.until.get("space"); left = (e.astimezone(timezone.utc) - began.astimezone(timezone.utc)) if e else None
            # away until 07:00 local after the change, no other press
            fresh(); r3 = Rig(t0=t0); await r3.start(); c3 = Clock(r3); await c3.go(23)
            seven = r3.now.astimezone(tz).replace(hour=7, minute=0, second=0)
            await r3.call("set_away", {"active": True, "return_time": seven.isoformat()}); await r3.settle()
            late = [0]
            def w3():
                d = r3.c.data
                if r3.now >= seven and d.get("away_active"): late[0] += 1
            await c3.go(480, w3)
            print(f"RESULT {NAME} {nm}: a 180 min boost ran {n[0]} min; over a restart it spans {left}; away until 07:00 stood {late[0]} min past it, now {r3.now.astimezone(tz).isoformat()} err={(r.errors + r2.errors + r3.errors)[:1]}", flush=True)
    finally:
        dt_util.DEFAULT_TIME_ZONE = old


async def tail_of_a_block():
    fresh(); r = Rig(); await r.start(); await r.cycle(30); c = Clock(r)
    await r.call("set_boost", {"channel": "space", "block": True}); await r.drain()
    await c.go(125)
    h = boost.held_for(r.c)
    print(f"RESULT {NAME} a two-hour space block that ended with Home Assistant up: learners rest until {h.space_settle_until}, now {r.now.isoformat()[11:16]}", flush=True)


async def main():
    for f in (reverse, tail_of_a_block, dst):
        try:
            await f()
        except Exception:
            import traceback; traceback.print_exc()
asyncio.run(main())
