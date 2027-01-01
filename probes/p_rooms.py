"""A later zone with two room thermostats, one of which drops out for an hour and comes back.

Nothing in the house changes: indoor 21.0, room two 19.0, room three 22.0, outdoor -5 (or -3).
Printed per half-hour cycle: the zones' temperatures as the plan starts on them, the house-loss
learner's residual, the open-window detector's statistic, and the house's loss scale.

Run: PYTHONPATH=tests/hastub python3 p_rooms.py [hours before the drop] [cycles dropped]
"""
import os
import sys

R = os.getcwd()
sys.path.insert(0, os.path.join(R, "dev/audit/rounds/round13/D17/s1"))
import rig  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402
from harness import FakeState  # noqa: E402
from f_pages import step, opts  # noqa: E402

T0 = datetime(2026, 1, 15, 16, 0, tzinfo=timezone.utc)
ROOMS = ["climate.r2", "climate.r3"]


def thermostat(temp, when, calling=True):
    if temp is None:
        return FakeState("unavailable", last_updated=when)
    return FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "heating" if calling else "idle"}, last_updated=when)


def house(extra=None):
    """Two zones saved through the pages: A on a slab with the indoor thermometer, B with two thermostats only."""
    rig.FLOW_STATES = {"climate.r2": thermostat(19.0, T0), "climate.r3": thermostat(22.0, T0)}
    flow, entry, _h = rig.new_flow({**rig.BASE_DATA, **(extra or {})}, {"room_temperature_entities": ROOMS, "room_lift_enabled": False})
    for z in ({"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0},
              {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": ROOMS}):
        step(flow, "zone_groups", {"zone_pick": "add"})
        r = step(flow, "zone_group", z)
    r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"})
    entry.options = opts(entry, r)
    from homeassistant.helpers import storage
    storage._reset_store_disk()
    return entry


def run(drop, temps=(19.0, 22.0), cycles=26, gone=None, label=""):
    from heatpump_optimizer import thermal_learning as tl
    entry = house({"power_entity": "sensor.pw"})
    states = {"climate.r2": thermostat(temps[0], T0), "climate.r3": thermostat(temps[1], T0), "sensor.pw": "1.5"}
    hass, coord = rig.build_coord(entry, states, now=T0, flat=True)
    seen = []
    real = type(coord._learned.vent_cusum).update

    def spy(self, now, residual, *a, **k):
        seen.append(residual)
        return real(self, now, residual, *a, **k)

    print(f"--- {label}")
    for i in range(cycles):
        t = T0 + timedelta(minutes=30 * i)
        rig.dt_util.freeze(t)
        for k, v in {**rig.BASE_STATES, "sensor.pw": "1.5"}.items():
            hass.states.set(k, rig.as_state(k, v, t))
        out = drop is not None and drop[0] <= i < drop[1]
        for n, eid in enumerate(ROOMS):
            hass.states.set(eid, thermostat(None if out and n == (gone or 0) else temps[n], t))
        seen.clear()
        with mock.patch.object(type(coord._learned.vent_cusum), "update", spy):
            d = rig.run_cycles(coord, 1)
        zt = coord._current_state.zone_temperatures
        c = coord._learned.vent_cusum
        heat = round(sum(d["horizon"]["space_power"]) / 4, 2)
        print(f"{t:%H:%M} {'DROPPED' if out else '       '} zones={tuple(round(x, 2) for x in zt) if zt else None}"
              f" residual={['%.3f' % s for s in seen]} window={c.stat:.3f}{' OPEN' if c.tripped else ''}"
              f" loss_scale={coord._learned.house_heat_loss_scale:.4f} n={coord._learned.house_heat_loss_samples} planned_kwh={heat}"
              f" frozen={dict(coord._learning_freezes.as_dict()).get('house') if hasattr(getattr(coord, '_learning_freezes', None), 'as_dict') else ''}")


if __name__ == "__main__":
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 10  # argv[1] is the tree
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    run(None, label="both thermostats read all the time")
    run((a, a + b), label="the colder thermostat drops out")
    run((a, a + b), gone=1, label="the warmer thermostat drops out")
