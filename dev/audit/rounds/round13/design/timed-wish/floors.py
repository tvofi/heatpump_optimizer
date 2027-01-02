"""The room temperature at which a space block lets go, per kind of house.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/floors.py   (needs the finder's D17/s3/rig.py)
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402
from heatpump_optimizer import boost  # noqa: E402

TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08,
       "lower_floor_heat_loss": 0.07, "lower_floor_temp_entity": "sensor.lower"}
ROOMS = {"room_temperature_entities": ["sensor.a", "sensor.b", "sensor.c"]}


async def one(name, cfg, moving, away=False, drop=()):
    storage._DISK.clear(); r = Rig(cfg, drop=drop, t_out=8.0); warm = {"sensor.lower": "21.0", "sensor.a": "21.0", "sensor.b": "21.0", "sensor.c": "21.0"}
    for e, v in warm.items(): r.vals[e] = (v, "°C")
    await r.start(); await r.cycle(30)
    if away: await r.call("set_away", {"active": True}); await r.settle()
    let = None
    for tenth in range(210, 139, -5):
        for e in moving: r.vals[e] = (f"{tenth / 10}", "°C")
        r.now += timedelta(minutes=5); r.touch(); await r.c._async_read_inputs()
        if (why := boost.block_release_reason(r.c, "space")) is not None:
            let = (tenth / 10, why); break
    print(f"RESULT {name}: floor {r.c._opt_config.min_temp} lets go at {let} errors={len(r.errors)}", flush=True)


async def main():
    await one("one zone", {}, ["sensor.indoor"])
    await one("two zones, the lower one cools", TWO, ["sensor.lower"])
    await one("two zones, both cool", TWO, ["sensor.indoor", "sensor.lower"])
    await one("three listed rooms, one cools", ROOMS, ["sensor.c"])
    await one("one zone, away", {}, ["sensor.indoor"], away=True)
    await one("no indoor sensor", {}, [], drop=("indoor_temp_entity",))

asyncio.run(main())
