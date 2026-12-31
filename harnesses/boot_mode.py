"""The stored mode is Off; the accuracy store answers slowly at a restart. Metric: what the first full cycle does before the mode lands.
--null: the store answers at once."""
from common import *
import homeassistant.helpers.storage as st
async def main():
    cfg = base_cfg(**{C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"})
    hass, coord, _ = so.make_hass_and_coord(cfg)
    put(hass, "switch.hp", "on"); put(hass, "sensor.indoor", "21.0", {"unit_of_measurement": "°C"}); put(hass, "sensor.outdoor", "-5.0", {"unit_of_measurement": "°C"}); put(hass, "sensor.dhw", "50.0", {"unit_of_measurement": "°C"})
    delay = 0.0 if "--null" in sys.argv else 1.0
    async def slow_load():
        with coord._accuracy_store._in_flight():
            await asyncio.sleep(delay)
        return {"mode": C.MODE_OFF}
    coord._accuracy_store.async_load = slow_load
    load = asyncio.ensure_future(coord._async_load_accuracy())
    await asyncio.sleep(0.05)
    modes = []
    real = coord.async_run_optimization
    async def run(*a, **k):
        modes.append(coord._mode); return "stopped here"
    coord.async_run_optimization = run
    async def inputs_read(): pass
    coord._async_read_inputs = inputs_read
    hass.services.calls.clear()
    try: await coord._async_update_data()
    except Exception as err: print("cycle ended:", type(err).__name__, str(err)[:90])
    writes = [c[:2] for c in hass.services.calls if c[0] != "weather"]
    await load
    print("solve ran under", modes, "writes", writes, "stored mode", coord._mode)
    print(f"RESULT solved_under_wrong_mode={int(bool(modes) and modes[0] != C.MODE_OFF)}")
asyncio.run(main())
