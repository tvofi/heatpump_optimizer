"""The record's temperatures and runs with a stale sensor, a dead one beside a live room list, late sensors after a start, and a silent meter."""
import traceback
from common import *
from heatpump_optimizer import const


class Plan:  # a stand-in: only what ``house_level`` and the next prediction read of a plan
    def __init__(self, at):
        self.room_temp_trajectory = self.upper_temp_trajectory = [22.0 + 0.1 * k for k in range(97)]
        self.timestamps = [at + timedelta(minutes=15 * k) for k in range(97)]

    def sensor_trajectory(self, _two):
        return self.room_temp_trajectory

    def __getattr__(self, _name):
        return None


def st(value, unit="\u00b0C", updated=None, reported=None):
    return FakeState(str(value), unit=unit, last_updated=updated, last_reported=reported)


async def drive(states, hours=6, minutes=30, plan=False, **options):
    storage._DISK.clear()
    c = house(T0, minutes, heat_pump_power_entity="sensor.p", **options)
    c._current_state.room_temperature = 21.0  # the state's default, as after a start
    for k in range(hours * 60 // minutes + 1):
        at = T0 + timedelta(minutes=minutes * k)
        sdt.freeze(at)
        for entity, state in {"sensor.out": st(-4.0), "sensor.dhw": st(48.0), **states(at, k)}.items():
            c.hass.states.set(entity, state)
        if plan:
            c._optimization_result = Plan(T0)
        await c._update_current_state()
        await cycle(c, at)
    return {n: cells(dr.record_of(c), n, T0, hours * 4) for n in ("room", "on", "metered")}


OLD, H = T0 - timedelta(hours=9), timedelta(hours=1)
polled_dead = lambda at, k: {"sensor.in": st(18.4, updated=OLD, reported=T0 - 5 * H)}  # it polled, and fell silent five hours before T0: limit six hours
CASES = {
    "room, silent sensor past its limit from 01:00, no plan": (polled_dead, {}, "room"),
    "room, the same with a plan in force": (polled_dead, {"plan": True}, "room"),
    "room, sensor that reports on change and holds still (null control)": (lambda at, k: {"sensor.in": st(18.4, updated=T0 - H)}, {}, "room"),
    "room, dead sensor beside a live room list of 20 and 21": (lambda at, k: {"sensor.in": st("unavailable"), "sensor.a": st(20.0), "sensor.b": st(21.0)},
                                                              {"room_temperature_entities": ["sensor.a", "sensor.b"]}, "room"),
    "room, sensors back an hour after a start": (lambda at, k: {"sensor.in": st("unavailable" if k <= 2 else 18.4)}, {}, "room"),
    "on, meter at 0 W re-reported each cycle (null control)": (lambda at, k: {"sensor.in": st(18.4), "sensor.p": st(0, "W", OLD, at)}, {}, "on"),
    "on, meter at 0 W that reports on change only": (lambda at, k: {"sensor.in": st(18.4), "sensor.p": st(0, "W", T0 - H)}, {}, "on"),
}
for name, (states, options, column) in CASES.items():
    try:
        print(f"{name}: {run(lambda: drive(states, **options))[column]}", flush=True)
    except Exception:  # noqa: BLE001
        print(f"{name}: RAISED {traceback.format_exc().splitlines()[-1]}", flush=True)
key = const.CONF_POWER_ENTITY
print("meter age limits, minutes: polled", const.INPUT_MAX_AGE_MINUTES.get(key), "on change", const.INPUT_ON_CHANGE_MAX_AGE_MINUTES.get(key))
