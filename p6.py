"""A space block in a house of zone groups, each with its own floor and its own room thermometer: at which reading of the second zone does the block let go? The space pump's rail beside it, which already pairs the two."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, zone_groups as zg, pump_schedule
M = timedelta(minutes=1)
GROUPS = zg.serialize_zone_groups((
    zg.ZoneGroupSpec("a", "Ground floor", rooms=("sensor.a",), emitter_share=0.6, comfort_day_c=21.0, comfort_night_c=20.0, comfort_min_c=19.0, comfort_max_c=23.0),
    zg.ZoneGroupSpec("b", "Bedrooms", rooms=("sensor.b",), emitter_share=0.4, comfort_day_c=19.0, comfort_night_c=18.0, comfort_min_c=17.0, comfort_max_c=22.0)))


async def one(cool, name):
    fresh()
    r = Rig({"zone_groups": GROUPS, "room_temperature_entities": ["sensor.a", "sensor.b"]}, t_out=5.0)
    r.vals["sensor.a"] = ("21.0", "°C"); r.vals["sensor.b"] = ("20.0", "°C")
    await r.start(); await r.cycle(30)
    await r.call("set_boost", {"channel": "all", "block": True, "duration": 480}); await r.drain()
    at = None
    for tenth in range(200, 79, -10):
        for e in cool: r.vals[e] = (str(tenth / 10), "°C")
        await r.cycle(5)
        held = boost.held_for(r.c)
        if "space" in held.held_off:
            at = (tenth / 10, held.held_off["space"][0]); break
    d = r.c.data
    from heatpump_optimizer import rooms
    listed = rooms.readings_of(r.c)
    rails = r.c._floor_rails(r.now, listed)
    print(f"RESULT {name}: floors in force {r.c.comfort_floors_c(r.now)}; the block lets go at {at} (None: still blocked at 8 C); the space pump's rails now {[(round(float(a), 1), round(float(f), 1)) for a, f in rails]} err={r.errors[:2]}", flush=True)


async def main():
    await one(["sensor.b"], "the bedrooms cool")
    await one(["sensor.a", "sensor.indoor"], "the ground floor cools")
asyncio.run(main())
