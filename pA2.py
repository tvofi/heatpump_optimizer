"""What the pump and the valve are sent in the first solved cycle after a reload or a restart,
in a house with no outdoor thermometer, at -15 degrees. Control: the cycle after it, and a house with one."""
from rig2 import *
from homeassistant.helpers import storage
T = -15.0
PUMP = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"}
VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow",
         "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower"}
def put(hass, now, thermometer, indoor):
    weather(hass, now, T, {"weather.home": {"forecast": rows_of(now, T)}}); sensors(hass, now, thermometer, indoor)
    hass.states.set("sensor.lower", FakeState(str(indoor), last_updated=now, unit="°C"))
    for e in ("number.flow", "number.valve"):
        hass.states.set(e, FakeState("40", last_updated=now, unit="°C", attributes={"min": 15, "max": 70, "step": 0.1}))
def sent(hass):
    got = [(d.get("entity_id"), d.get("value")) for dom, s, d in getattr(hass, "calls_made", []) if s in ("set_value",)]
    hass.calls_made = []; return got
async def case(name, extra, thermometer, indoor):
    storage._DISK.clear()
    cfg = dict(BASE, **extra, **({"outdoor_temp_entity": "sensor.outdoor"} if thermometer is not None else {}))
    hass, entry, now = LoopHass({}), FakeEntry(data=cfg), NOW
    put(hass, now, thermometer, indoor)
    co = make(hass, entry, now)
    for n in range(3):
        co.data = await co._async_update_data(); await settle(hass)
        print(f"  {name:34s} cycle {n+1}: state.outdoor={co._ctx._current_state.outdoor_temperature:6} sent={sent(hass)} power={(co._current_action or {}).get('power')}", flush=True)
        now += timedelta(minutes=15); dt_util.freeze(now); put(hass, now, thermometer, indoor); set_prices(co, prices(now))
async def main():
    print("TREE", "head" if HEAD else "base")
    for indoor in (24.5, 21.0):
        for thermometer in (None, T):
            await case(f"pump, room {indoor}, outdoor {thermometer}", PUMP, thermometer, indoor)
            await case(f"valve, room {indoor}, outdoor {thermometer}", VALVE, thermometer, indoor)
asyncio.run(main())
