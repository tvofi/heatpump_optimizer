"""A notice whose cause stands, over a reload: an options save, whole production cycles before and after."""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage


def rows(key):
    return {i: r for i, r in REG.rows().items() if i.startswith(key)}


async def at(coord, minutes):
    dt_util.freeze(T0 + timedelta(minutes=minutes))
    return await whole_cycle(coord)


async def stands(label, key, cfg, before, dead, raise_at, after):
    """Raise ``key``, ignore it in a second run, reload, and say what each later cycle shows."""
    for ignored in (False, True):
        storage._reset_store_disk()
        REG.issues.clear()
        dt_util.freeze(T0)
        hass = new_hass()
        for eid, v in before.items():
            hass.states.set(eid, FakeState(v, attributes={"options": ["Heat", "Cool", "DHW"]} if eid.startswith("select.") else {}))
        entry = FakeEntry(data=house(**cfg), entry_id="01HOUSE")
        hass.config_entries.entries.append(entry)
        coord = await setup(hass, entry)
        await at(coord, 0)
        for eid, v in dead.items():
            hass.states.set(eid, FakeState(v))
        seen = []
        for m in raise_at:
            await at(coord, m)
            seen.append((m, bool(rows(key))))
        if ignored:
            for issue in rows(key):
                REG.ignore(DOMAIN, issue)
        up = rows(key)
        dt_util.freeze(T0 + timedelta(minutes=raise_at[-1] + 1))
        entry.options = {**entry.options, "target_temperature": 21.5}
        coord = await reload(hass, entry)
        kept = rows(key)
        later = []
        for m in after:
            await at(coord, raise_at[-1] + m)
            later.append((m, rows(key)))
        print(f"[{label}] ignored={ignored} raised {seen} -> {up}; right after the reload {kept}")
        print(f"[{label}] RESULT ignored={ignored} minutes after the reload, cause unchanged: "
              + "; ".join(f"+{m} {r or 'GONE'}" for m, r in later))


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await stands("floor-return sensor dead", "floor_return_silent", {c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_return"},
                 {"sensor.floor_return": "28.0"}, {"sensor.floor_return": "unavailable"}, (1, 31, 62), (2, 32, 64))
    await stands("pump's mode entity dead", "pump_mode_unreadable", {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"},
                 {"select.mode": "Cool"}, {"select.mode": "unavailable"}, (30, 190), (2, 200, 1440, 4320))

asyncio.run(main())
