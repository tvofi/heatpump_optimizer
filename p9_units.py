"""Sensors in degrees Fahrenheit, a meter in watts, a reading that is old or gone: what the record's cells say."""
import weakref, gc
from common import *


async def units(unit, values, at_hours=0.0, state=None):
    storage._DISK.clear()
    sensors = {k: (e, v) for (k, e), v in zip((("indoor_temp_entity", "sensor.in"), ("outdoor_temp_entity", "sensor.out"), ("dhw_temp_entity", "sensor.dhw"),
                                              ("lower_floor_temp_entity", "sensor.low"), ("buffer_tank_temp_entity", "sensor.buf")), values)}
    c = house(T0, 30, sensors=sensors, heat_pump_power_entity="sensor.p", two_zone_enabled=True)
    for (entity, value) in sensors.values():
        c.hass.states.set(entity, FakeState(str(value) if state is None else state, unit=unit, last_updated=T0 - timedelta(hours=at_hours)))
    for k in range(4):
        await cycle(c, T0 + timedelta(minutes=30 * k))
    rec = dr.record_of(c)
    print(unit, values, "last heard", at_hours, "h before", state or "", "->", {n: cells(rec, n, T0, 2)[0] for n in ("room", "lower", "outdoor", "tank", "buffer")}, flush=True)


async def body():
    await units("\u00b0C", (21.3, -4.0, 48.0, 20.1, 38.0))
    await units("\u00b0F", (70.34, 24.8, 118.4, 68.18, 100.4))
    await units("\u00b0C", (21.3, -4.0, 48.0, 20.1, 38.0), at_hours=30)
    await units("\u00b0C", (21.3, -4.0, 48.0, 20.1, 38.0), state="unavailable")


async def freed():
    """Is a coordinator whose entry was unloaded let go of, record and all?"""
    import heatpump_optimizer as integ
    from harness import ha_unload_entry
    out = []
    for told in (False, True):
        storage._DISK.clear()
        with (contextlib.nullcontext() if told else mock.patch.object(dr, "hear", lambda *a, **k: None)):
            c = house(T0, 30, heat_pump_power_entity="sensor.p")
            for k in range(4):
                sdt.freeze(T0 + timedelta(minutes=30 * k))
                if told:
                    await cycle(c, T0 + timedelta(minutes=30 * k))
            c.entry.runtime_data = c

            async def platforms(_entry, _list):
                return True
            c.hass.config_entries.async_unload_platforms = platforms
            await ha_unload_entry(integ, c.hass, c.entry)
            hass, entry, seen = c.hass, c.entry, weakref.ref(c)
            entry.runtime_data = None
            del c
            for _ in range(3):
                gc.collect()
            holders = [] if seen() is None else [type(r).__name__ for r in gc.get_referrers(seen())][:8]
            out.append((told, seen() is None, holders))
    print("(with the record, coordinator freed after its unload, held by)", out, flush=True)

run(body)
run(freed)
