"""A message held back by quiet hours (22:00-07:00), Home Assistant restarted in the night: does the phone ever get it?

The floor-return sensor is silent from 20:45 on and never comes back. Its notice comes 60 min after a run saw the silence.
"""
import sys
from datetime import timedelta
from home import T0, world

DEAD = [{"input": "floor_return_temp_entity", "problem": "unavailable", "entity_id": "sensor.floor_return", "age_minutes": None, "max_age_minutes": None}]


async def night(home, restart, more=(), dead_from=(21, 15)):
    h = await home("q%s" % (restart,)).start()
    stop_at = [T0.replace(hour=0, minute=0) + timedelta(hours=t) for t in ([restart] if restart is not None else []) + list(more)]
    began = T0.replace(hour=dead_from[0], minute=dead_from[1])
    while h.now < T0 + timedelta(days=3):
        if stop_at and h.now + timedelta(minutes=15) > stop_at[0]:
            h.now = stop_at.pop(0)
            h.stop()
            await h.start()
            continue
        await h.cycle(input_problems=DEAD if h.now >= began else [])
    return h


async def run(home):
    print("restart at        notice told at (event)        on the phone in the three days")
    for restart in (None, 24 + 1.0, 24 + 4.0, 24 + 5.5, 24 + 5.75, 24 + 6.0, 24 + 6.25, 24 + 6.5, 24 + 6.75, 24 + 6.9):
        h = await night(home, restart)
        told = [x for x in h.log if "told" in x]
        t = "none " if restart is None else f"{int(restart) % 24:02d}:{int(restart % 1 * 60):02d}"
        print(f"{t}             {told}   {h.on_phone('floor_return') or 'NEVER'}")
    if "-v" in sys.argv:
        print("\n".join(h.log))
if __name__=="__main__":
    world(run)
