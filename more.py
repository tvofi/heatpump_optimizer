"""A thermometer that goes silent in the evening; and two phones with unlike quiet hours over a restart."""
from datetime import timedelta
from home import T0, issues, notifier, world
H = timedelta(hours=1)
async def main(home):
    h = await home("h").start()
    while h.now < T0 + 48 * H:
        h.coord.room = 21.0 if h.now < T0 + 10.25 * H or h.now > T0 + 30 * H else None
        await h.cycle(15)
    print("indoor thermometer silent from 22:30 to 18:00:", [(f"{a:%d %H:%M}", i) for a, i, _ in h.phone], "| still up:", list(issues.up_now(h.hass, h.name)))
    for restart in (False, True):
        up = lambda h: issues.set_issue(h.hass, "pump_write_ignored", h.now >= T0 + 11 * H and not (restart and T0 + 17 * H <= h.now < T0 + 19.5 * H), entry_id=h.name)
        h = await home("h", each=up).start(); second, seen, done = [], 0, False
        while h.now < T0 + 40 * H:
            if restart and not done and h.now >= T0 + 17 * H: done = True; h.stop(5); await h.start(); seen = 0
            before = h.now; await h.cycle(15)
            for e, d in h.hass.bus.fired[seen:]:
                if e == notifier.EVENT_MESSAGE and not (h.now.hour >= 23 or h.now.hour < 8): second.append((f"{h.now:%d %H:%M}", d["id"]))
            seen = len(h.hass.bus.fired)
            end = h.now.replace(hour=8, minute=0)
            if before < end <= h.now: second += [(f"{h.now:%d %H:%M}", "asked " + m["id"]) for m in notifier.waiting(h.entry, end - 9 * H, end, ("pump",), "automation.two")]
        print(f"two phones, restart={restart}: first {[(f'{a:%d %H:%M}', i) for a, i, _ in h.phone]} second {second}")
world(main)
