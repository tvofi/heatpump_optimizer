"""What a wait of an hour before a look message does to each kind of message, over the real notifier (home.py).

1 a manual plan of 45 min whose first step safety releases; and one of 3 h
2 a notice that goes up in a cycle that fails, and no cycle succeeds after it (a price source that is gone)
3 a price read that fails for one cycle a day for a month; one that fails for three hours
4 a comfort plan that stays under the floor; a set-point entity away every other cycle
5 a restart 50 min into a notice that stands
"""
import asyncio
from datetime import timedelta

from home import T0, issues, notifier, world


def manual(steps, ends):
    return {"active": True, "expires_at": ends.isoformat(), "released_space": [{"step": i, "reason": "safety"} for i in steps], "released_dhw": []}


async def one(home, minutes):
    h = await home(f"manual{minutes}", quiet=(22.0, 7.0)).start()
    await h.cycle(15)
    ends = h.now + timedelta(minutes=minutes)
    began = h.now
    for _ in range(16):
        on = h.now + timedelta(minutes=15) < ends
        await h.cycle(15, **({"manual_plan": manual([0], ends)} if on else {}))
    fired = [e for e, _d in h.hass.bus.fired if e==notifier.EVENT_MANUAL_PLAN_RELEASED]
    return f"applied {began:%H:%M}, over {ends:%H:%M}; the old event fired {len(fired)} time(s); on the phone {[(f'{at:%H:%M}', m) for at, oid, m in h.phone]}"


async def two(home):
    h = await home("failing", quiet=(22.0, 7.0)).start()
    await h.cycle(15)
    issues.set_issue(h.hass, "price_unit_price", True, entry_id=h.name, translation_key="price_unit_unrecognised", placeholders={"entity": "sensor.p", "unit": "x"})
    from homeassistant.core import Event
    for cb in h.hass.bus.listeners_for("repairs_issue_registry_updated"):
        cb(Event("repairs_issue_registry_updated", {"domain": "heatpump_optimizer", "issue_id": "x", "action": "create"}))
    await h.timers()
    for _ in range(40):  # ten hours in which every update fails: no listener is called, Home Assistant's own rule
        await h.cycle(15, failed=True)
    return f"in Repairs from {T0 + timedelta(minutes=15):%H:%M}; on the phone in ten hours of failing updates {[f'{at:%H:%M}' for at, _o, _m in h.phone]}"


async def three(home):
    def feed(h):
        m = (h.now - T0) / timedelta(minutes=1)
        down = m % 1440 in (300.0,) if h.name=="daily" else 600 <= m < 780
        issues.set_issue(h.hass, "price_feed_stale", down, entry_id=h.name, translation_key="price_feed_stale_network", placeholders={})
    out = []
    for name, cycles in (("daily", 96 * 30), ("long", 96)):
        h = await home(name, each=feed).start()
        for _ in range(cycles):
            await h.cycle(15)
        out.append(f"{name}: {len(h.phone)} message(s) {[f'{at:%d %H:%M}' for at, _o, _m in h.phone][:4]}")
    return "; ".join(out)


async def four(home):
    plan = {"min_temperature": 20.0, "horizon": {"t": ["2027-01-11T18:00:00+00:00"], "room": [19.96], "space_reason": ["price"]}}
    h = await home("dip").start()
    for _ in range(12):
        await h.cycle(15, **plan)
    a = [(f"{at:%H:%M}", m) for at, _o, m in h.phone]
    h = await home("flicker").start()
    for i in range(96):
        issues.set_issue(h.hass, "space_setpoint_unreadable", i % 2==0, entry_id=h.name, placeholders={"entity": "number.x"})
        await h.cycle(15)
    return f"19.96 beside 20.0: {a}; an entity away every other cycle for a day: {len(h.phone)}"


async def five(home):
    def each(h):
        issues.set_issue(h.hass, "space_setpoint_unreadable", h.now >= T0 + timedelta(minutes=30), entry_id=h.name, placeholders={"entity": "number.x"})
    h = await home("again", each=each).start()
    for _ in range(5):
        await h.cycle(15)
    h.stop(5)
    await h.start()
    for _ in range(12):
        await h.cycle(15)
    return f"up from 12:30, restart 13:20: on the phone {[f'{at:%H:%M}' for at, _o, _m in h.phone]}"


async def main(home):
    print("1", await one(home, 45))
    print("1", await one(home, 180))
    for n, f in ((2, two), (3, three), (4, four), (5, five)):
        print(n, await f(home))

world(main)
