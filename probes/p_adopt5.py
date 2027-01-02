"""Two houses, the update from v12.0.0, then Home Assistant started again before the first whole cycle is through."""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage

METER = {"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.q"}


async def case(label, twice):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    for s, v in (("sensor.p", "1.0"), ("sensor.q", "3.5")):
        hass.states.set(s, FakeState(v, attributes={"unit_of_measurement": "kW"}))
    one, two = FakeEntry(data=house(**METER), entry_id="01PUMPONE"), FakeEntry(data=house(**METER), entry_id="01HOUSETWO")
    hass.config_entries.entries += [one, two]
    for key in ("accuracy_drift", "cop_degradation", "freq_watchdog"):
        REG.create(hass, DOMAIN, key, is_fixable=False, severity="warning", is_persistent=True, translation_key=key, translation_placeholders={})
    issues.adopt(hass)
    coord = await setup(hass, two)
    if twice:  # the next start of Home Assistant: memory gone, the persistent rows and the stores as they were
        for name in ("_HANDED", "_STANDING", "_WATCHES"):
            getattr(issues, name, {}).clear()
        issues.adopt(hass)
        coord = await reload(hass, two)
    log = []
    for day in (0, 1, 7, 30):
        for minute in (0, 30):
            dt_util.freeze(T0 + timedelta(days=day, minutes=minute))
            await whole_cycle(coord)
        log.append(f"day {day}: {sorted(i.replace('_01HOUSETWO', '') for i in REG.shown() if i.endswith('_01HOUSETWO')) or '-'}")
    print(f"[{label}] RESULT the well house two shows: " + "; ".join(log))


async def main():
    await case("started again before the first whole cycle", True)
    await case("null: one start", False)

asyncio.run(main())
