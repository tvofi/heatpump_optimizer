"""The same dead floor-return sensor: Home Assistant off when quiet hours end, and restarted again before the start's 15 minutes are over;
and a stale sensor that reads ``unavailable`` after the restart, as Home Assistant restores a sensor that has not reported since."""
import sys
from datetime import timedelta
from home import T0, world
from p_quiet_restart import DEAD

D1 = T0.replace(hour=0, minute=0)
def problem(kind, age):
    return [{"input": "dhw_temp_entity", "problem": kind, "entity_id": "sensor.tank", "age_minutes": age, "max_age_minutes": 180.0}]


async def plan(home, name, stops, data):
    """``stops``: (stop hour, hours off) from the first midnight."""
    h, stops = await home(name).start(), list(stops)
    while h.now < T0 + timedelta(days=3):
        if stops and h.now + timedelta(minutes=5) > D1 + timedelta(hours=stops[0][0]):
            at, off = stops.pop(0)
            h.now = D1 + timedelta(hours=at)
            h.stop(off * 60)
            await h.start()
            continue
        await h.cycle(5, **data(h))
    return h


async def run(home):
    dead = lambda h: {"input_problems": DEAD if h.now >= T0.replace(hour=21, minute=15) else []}  # noqa: E731
    for what, stops in (("off 03:00-07:10", [(27.0, 4.17)]), ("off 05:55-06:05", [(29.92, 0.17)]), ("off 03:00-07:10, again 07:20-07:22", [(27.0, 4.17), (31.34, 0.03)]), ("off 03:00-09:00", [(27.0, 6.0)])):
        h = await plan(home, "m" + what, stops, dead)
        print(f"floor return dead from 21:15, {what:36s}", [x for x in h.log if "told" in x or "wait" in x], "phone:", h.on_phone("floor") or "NEVER")
    for what, stops in (("no restart", []), ("restart 01:00", [(25.0, 0.05)]), ("restart 06:00", [(30.0, 0.05)])):
        stale = lambda h: {"input_problems": [] if h.now < T0.replace(hour=23) else problem("stale", 185.0) if not stops or h.now < D1 + timedelta(hours=stops[0][0]) else problem("unavailable", None)}  # noqa: E731
        h = await plan(home, "s" + what, stops, stale)
        print(f"tank sensor stale from 23:00, {what:36s}", [x for x in h.log if "told" in x], "phone:", h.on_phone("input") or "NEVER")
if __name__=="__main__":
    world(run)
