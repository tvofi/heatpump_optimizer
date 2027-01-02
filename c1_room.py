"""The record's ``room`` where the configured indoor sensor gives no usable reading: the cycle's own read of the sensors, not a set value."""
from common import *


class Plan:  # only what ``house_level`` reads of a plan: its trajectory of the room
    zone_temps = None

    def __init__(self, at):
        self.timestamp = self.start = at
        self.room_temp_trajectory = [22.0 + 0.1 * k for k in range(97)]
        self.upper_temp_trajectory = self.room_temp_trajectory
        self.timestamps = [at + timedelta(minutes=15 * k) for k in range(97)]

    def sensor_trajectory(self, _two):
        return self.room_temp_trajectory

    def __getattr__(self, _name):
        return None


async def drive(what, minutes=30, hours=6):
    storage._DISK.clear()
    c = house(T0, minutes, heat_pump_power_entity="sensor.p")
    c._current_state.room_temperature = co.ThermalState().room_temperature if hasattr(co, "ThermalState") else 21.0
    for k in range(hours * 60 // minutes + 1):
        at = T0 + timedelta(minutes=minutes * k)
        sdt.freeze(at)
        for e, v in (("sensor.in", 18.4), ("sensor.out", -4.0), ("sensor.dhw", 48.0)):
            c.hass.states.set(e, FakeState(str(v), unit="\u00b0C"))
        if what.startswith("unavailable"):
            for e in ("sensor.in", "sensor.out", "sensor.dhw"):
                c.hass.states.set(e, FakeState("unavailable", unit="\u00b0C"))
        if "plan" in what:
            c._optimization_result = Plan(T0)
        await c._update_current_state()
        await cycle(c, at)
    rec = dr.record_of(c)
    n = hours * 4
    return {name: cells(rec, name, T0, n) for name in ("room", "outdoor", "tank")}, c


for what in ("live (null control)", "unavailable since the start", "unavailable, a plan in force"):
    got, c = run(lambda: drive(what))
    print(f"{what}: room {sorted(set(map(str, got['room'])))} outdoor {sorted(set(map(str, got['outdoor'])))} tank {sorted(set(map(str, got['tank'])))}; _reading_ok(indoor) {c._reading_ok('indoor_temp_entity')}")
