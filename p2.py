"""A dead sensor and a restart each night at 03: how often is its owner told? Three nulls beside it."""
import h
from datetime import timedelta
from h import Home, run
async def walk(eid, slot, restarts, renewed, limit_h):
    home = await Home(eid=eid, dhw_temp_entity="sensor.tank").start()
    stamp = home.now + timedelta(hours=2)   # the sensor's last report
    for _ in range(2 * 24 * 5):
        if restarts and home.now.strftime("%H%M") in ("0300",):
            await home.start()
            if renewed: stamp = home.now    # a restored or retained state is written anew at a start
        age_h = (home.now + timedelta(minutes=30) - stamp) / timedelta(hours=1)
        dead = age_h > limit_h
        home.coord.room = None if dead and slot.startswith("indoor") else 21.0
        await home.cycle(input_problems=[{"input": slot, "entity_id": "sensor.x", "problem": "stale", "age_minutes": 60 * age_h, "max_age_minutes": 60 * limit_h}] if dead else [])
    return [f"{t:%d %H:%M}" for t, i, *_ in home.out if i.startswith("input_stale")]
rows = {}
for n, (name, args) in enumerate({
    "indoor, restart each night": ("indoor_temp_entity", True, True, 6.0),
    "tank, restart each night": ("dhw_temp_entity", True, True, 6.0),
    "null: no restart": ("indoor_temp_entity", False, False, 6.0),
    "null: restart, time stamp kept": ("indoor_temp_entity", True, False, 6.0),
    "null: restart, limit 150 min": ("indoor_temp_entity", True, True, 2.5),
}.items()):
    rows[name] = run(lambda args=args, n=n: walk(f"r{n}", *args)); print(name, len(rows[name]), rows[name])
print("COUNTS", *(len(r) for r in rows.values()))
