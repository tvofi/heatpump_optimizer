"""Each fault, when the phone hears of it: this head's blueprint beside v12.0.0's, over the real notifier (home.py).
v12.0.0's blueprint is read off the five old events, as it is written: the comfort event passes quiet hours, the others are dropped in them."""
import sys
from datetime import timedelta
from home import T0, issues, notifier, world
OLD = {notifier.EVENT_COMFORT_AT_RISK: "comfort", notifier.EVENT_INPUT_STALE: "input", notifier.EVENT_PLAN_STALE: "plan",
       notifier.EVENT_MANUAL_PLAN_RELEASED: "manual", notifier.EVENT_MONTHLY_RECEIPT: "receipt"}
H = timedelta(hours=1)

def notice(key, **ph):
    return lambda h, on: issues.set_issue(h.hass, key, on, entry_id=h.name, placeholders=ph or {})

async def run(home, name, start_h, days=3, room=None, raise_=None, data=None, failed=False, restart=None, lasts=None, quiet=(22.0, 7.0), twice=False):
    """Fault from ``start_h`` after noon, for ``lasts`` h."""
    at = T0 + start_h * H
    def up(h): return h.now >= at and (lasts is None or h.now < at + lasts * H)
    def each(h):
        if raise_: raise_(h, up(h))
    h = await home("h", each=each, quiet=quiet).start()
    old, seen, done = [], 0, set()
    while h.now < T0 + timedelta(days=days):
        for r in restart or ():
            if h.now >= at + r * H and r not in done:
                done.add(r); h.stop(5); await h.start(); seen = 0
        nxt = h.now + timedelta(minutes=15)
        on = nxt >= at and (lasts is None or nxt < at + lasts * H)
        extra = dict(data) if data and on else {}
        if room:
            h.coord.room = room(max(0.0, (nxt - at) / H)) if on else 21.0
            extra |= {"min_temperature": 20.0, "horizon": {"t": [nxt.isoformat()], "room": [h.coord.room], "space_reason": ["price"]}}
        await h.cycle(15, failed=failed and on, **extra)
        for event, d in h.hass.bus.fired[seen:]:
            if event in OLD and (OLD[event] == "comfort" or not h.is_quiet()):
                old.append((h.now, OLD[event]))
        seen = len(h.hass.bus.fired)
    def rel(rows): return " ".join(f"{(r[0]-at)/H:+.1f}h@{r[0]:%H:%M}:{r[1]}" for r in rows[:7]) or "none"
    print(f"{name:52s} from {at:%H:%M} | now {len(h.phone)}: {rel(h.phone)} | v12 {len(old)}: {rel(old)}", flush=True)

def dead(tau, out=-10.0):
    import math
    return lambda t: round(out + (21.0 - out) * math.exp(-t / tau), 1)

async def main(home):
    for start in (2, 10.5, 15):
        for kind, tau in (("light", 20), ("default", 67), ("heavy", 180)):
            await run(home, f"dead pump, {kind} house, -10 outside", start, room=dead(tau), days=6)
    await run(home, "dead pump default, no prices (updates fail)", 10.5, room=dead(67), failed=True, days=6)
    await run(home, "dead pump default, restarts at +3 h and +9 h", 10.5, room=dead(67), restart=(3, 9), days=6)
    await run(home, "dead pump default, no quiet hours", 10.5, room=dead(67), quiet=(0.0, 0.0), days=4)
    await run(home, "window open 3 h, 16 degrees", 10.5, room=lambda t: 16.0, lasts=3)
    for key in ("pump_fault_hold", "pump_mode_cooling", "pump_write_ignored", "dhw_disinfection_switch_lost", "plan_below_hot_water_floor", "price_feed_stale", "solve_failures", "cold_unread", "floor_return_silent", "setup_check_x", "solve_shortened"):
        await run(home, key, 10.5, raise_=notice(key, name="Home", cause="c"))
    await run(home, "pump_fault_hold, restart at +1 h and +2 h", 10.5, raise_=notice("pump_fault_hold"), restart=(1, 2))
    await run(home, "price_feed_stale by day", 2, raise_=notice("price_feed_stale"))
    await run(home, "price_feed_stale 2 h at night", 10.5, raise_=notice("price_feed_stale"), lasts=2)
    stale = {"input_problems": [{"input": "outdoor_temp_entity", "entity_id": "sensor.o", "problem": "stale", "age_minutes": 200, "max_age_minutes": 180}]}
    await run(home, "sensor silent by day", 2, data=stale)
    await run(home, "sensor silent at night", 10.5, data=stale)
    await run(home, "plan stale by day", 2, data={"plan_stale": True, "plan_age_minutes": 100})
world(main)
