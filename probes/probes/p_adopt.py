"""After the update from v12.0.0: which notices still stand once everything they spoke of is well again."""
from lvbase import *  # noqa: F403
from lvbase import _v  # noqa: F401
import numpy as np
from homeassistant.helpers import storage

MEASURED = {c.CONF_POWER_ENTITY: "sensor.power", c.CONF_THERMAL_POWER_ENTITY: "sensor.heat_power"}
FREQ = {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_CONTROL}
CFG_A = house(**MEASURED, **FREQ)
LOST = "dhw_disinfection_switch_lost_switch.tank"


def states(hass):
    for eid, v, unit in (("sensor.power", "2.0", "kW"), ("sensor.heat_power", "6.0", "kW")):
        hass.states.set(eid, FakeState(v, attributes={"unit_of_measurement": unit}))
    hass.states.set("number.hz", FakeState("40", attributes={"min": 20, "max": 90, "unit_of_measurement": "Hz"}))


async def seed():
    """Pump a's stores as v12.0.0 left them: efficiency watch, drift alarm, frequency watchdog tripped, a switch lost."""
    hass = new_hass()
    states(hass)
    entry = FakeEntry(data=CFG_A, entry_id="01PUMPONE")
    hass.config_entries.entries.append(entry)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    await hass.settle()
    learned = coord._learned
    learned.cop_health_cusum.stat, learned.cop_health_cusum.tripped = learned.cop_health_cusum.threshold, True
    coord._freq_fallback = True
    await learned.async_save()
    coord._snapshot_ring.alarmed, coord._snapshot_ring._bias_days = True, 6
    await coord._async_save_snapshots()
    coord._legionella.disinfect.lost = ["switch.tank"]
    await coord._legionella.async_save()


def old_rows(hass):
    """The shared rows v12.0.0 leaves in the registry, and two more as controls."""
    for key, place in (("cop_degradation", {"shortfall_percent": "20", "cost_month": "300", "currency": "SEK"}),
                       ("accuracy_drift", {}), ("freq_watchdog", {"entity": "number.hz"}),
                       (LOST, {"entity_id": "switch.tank"}), ("solve_failures", {"count": "3"}), ("grid_fee_sign", {})):
        REG.create(hass, DOMAIN, key, is_fixable=False, severity="warning", is_persistent=True,
                   translation_key="dhw_disinfection_switch_lost" if key in (LOST,) else key, translation_placeholders=place)


async def heal(hass, entry, coord):
    """Pump a gets well, each notice ended by the code that ends it."""
    from heatpump_optimizer import cop_law
    learned = coord._learned
    lift, curve = learned._watch_lift(False)
    bucket = (int(np.floor(float(learned._ports.state().outdoor_temperature) / 3.0)), cop_law.sensor_curve(curve, False))
    learned.cop_baseline[bucket] = [3.0 / lift, 200]
    n = 0
    while learned.cop_health_cusum.tripped and n < 500:
        learned._observe_cop_health(3.0)
        n += 1
    await learned.async_save()
    with mock.patch.object(type(coord._accuracy), "temperature_bias", lambda *_a, **_k: 0.0):
        dt_util.freeze(dt_util.now() + timedelta(days=1))
        await coord._async_watch_learning_drift()
    hass.states.set("switch.tank", FakeState("off"))
    for _ in range(2):
        await whole_cycle(coord)
    entry.options = {**entry.options, c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_OBSERVE}
    coord = await reload(hass, entry)
    await whole_cycle(coord)
    await whole_cycle(coord)
    return coord, {"cop": coord._learned.cop_health_cusum.tripped, "drift": coord._snapshot_ring.alarmed,
                   "freq": coord._freq_fallback, "lost": list(coord._legionella.disinfect.lost)}


async def two_pumps(second, label):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    await seed()
    hass = new_hass()
    states(hass)
    old_rows(hass)
    REG.restart()
    a, b = FakeEntry(data=CFG_A, entry_id="01PUMPONE"), FakeEntry(data=second, entry_id="01PUMPTWO")
    hass.config_entries.entries += [a, b]
    ca, cb = await setup(hass, a), await setup(hass, b)
    for _ in range(2):
        await whole_cycle(ca)
        await whole_cycle(cb)
    print(f"[{label}] pump a still faulty, shown: {sorted(REG.shown())}")
    ca, state = await heal(hass, a, ca)
    for _day in range(1, 4):
        dt_util.freeze(dt_util.now() + timedelta(days=1))
        await whole_cycle(ca)
        await whole_cycle(cb)
    cb = await reload(hass, b)
    await whole_cycle(cb)
    print(f"[{label}] pump a's latches once it is well: {state}")
    print(f"[{label}] RESULT shown with both pumps well, 3 days and a reload later: {sorted(REG.shown())}")


async def readded():
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    states(hass)
    old_rows(hass)
    REG.restart()
    only = FakeEntry(data=CFG_A, entry_id="01READDED")
    hass.config_entries.entries.append(only)
    coord = await setup(hass, only)
    for _day in range(1, 4):
        await whole_cycle(coord)
        dt_util.freeze(dt_util.now() + timedelta(days=1))
    coord = await reload(hass, only)
    await whole_cycle(coord)
    print(f"[re-added] RESULT the old entry's notices still shown for the new, healthy one: {sorted(REG.shown())}")


async def main():
    print("tree has clear_unraised (head):", HEAD)
    which = [a for a in sys.argv[1:] if not a.startswith("-")] or ["alike", "plain", "readded"]
    if "alike" in which:
        await two_pumps(house(**MEASURED, **FREQ), "second pump measured alike")
    if "plain" in which:
        await two_pumps(house(), "second pump with no meter")
    if "readded" in which:
        await readded()

asyncio.run(main())
