"""An options save in a house with no outdoor thermometer, the weather entity alive at -15 degrees throughout:
what the valve is sent before and after, and the outdoor temperature in the samples the learners get."""
from rig2 import *
from homeassistant.helpers import storage
T = -15.0
VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow",
         "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower", "power_entity": "sensor.power"}
def put(hass, now, thermometer):
    weather(hass, now, T, {"weather.home": {"forecast": rows_of(now, T)}}); sensors(hass, now, thermometer, 21.0)
    hass.states.set("sensor.lower", FakeState("21.0", last_updated=now, unit="°C"))
    hass.states.set("sensor.power", FakeState("2.0", last_updated=now, unit="kW"))
    if hass.states.get("number.valve") is None:
        hass.states.set("number.valve", FakeState("40", last_updated=now, unit="°C", attributes={"min": 15, "max": 70, "step": 0.1}))
def sent(hass, now):
    got = [(d.get("entity_id"), d.get("value")) for dom, s, d in getattr(hass, "calls_made", []) if s in ("set_value",)]
    for e, v in got: hass.states.set(e, FakeState(str(v), last_updated=now, unit="°C", attributes={"min": 15, "max": 70, "step": 0.1}))
    hass.calls_made = []; return got
def line(co, hass, now, tag):
    last = (list(co._accuracy.samples) or [None])[-1] if hasattr(co._accuracy, "samples") else None
    print(f"  {tag:40s} state.outdoor={co._ctx._current_state.outdoor_temperature:6} valve sent={sent(hass, now)} "
          f"last settled sample's outdoor={getattr(last, 'outdoor_temp', None)} heat-loss scale={co._ctx._thermal_params.house_heat_loss_scale:.4f}", flush=True)
async def case(thermometer):
    storage._DISK.clear()
    cfg = dict(BASE, **VALVE, **({"outdoor_temp_entity": "sensor.outdoor"} if thermometer is not None else {}))
    hass, entry, now = LoopHass({}), FakeEntry(data=cfg), NOW
    put(hass, now, thermometer); co = make(hass, entry, now)
    print(f"thermometer {thermometer}")
    for n in range(2):
        co.data = await co._async_update_data(); await settle(hass); line(co, hass, now, f"cycle {n+1}")
        now += timedelta(minutes=15); dt_util.freeze(now); put(hass, now, thermometer); set_prices(co, prices(now))
    handed = co.data
    await co.async_shutdown(); await settle(hass)
    two = make(hass, entry, now, skip_first_solve=True, reload_handover=handed)
    two.data = await two._async_update_data(); await settle(hass); line(two, hass, now, "options save: republished")
    for n in range(3):
        two.data = await two._async_update_data(); await settle(hass); line(two, hass, now, f"after the save, solve {n+1}")
        now += timedelta(minutes=15); dt_util.freeze(now); put(hass, now, thermometer); set_prices(two, prices(now))
async def main():
    print("TREE", "head" if HEAD else "base")
    for thermometer in (None, T): await case(thermometer)
asyncio.run(main())
