"""A later zone read by two thermostats, one of them dead for good (an empty battery). The living room stands at its target.

Every half hour from 08:00: the lift asked for the zone, the zone's temperature as the plan starts on it, the kWh of space heat planned.
Arg: the tree. The house is the finder's (D17-s1-03): indoor 21.0, day comfort 21, both rooms' targets 21.0.
"""
import os
import sys

R = os.getcwd()
sys.path.insert(0, os.path.join(R, "dev/audit/rounds/round13/D17/s1"))
import rig  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from harness import FakeState  # noqa: E402
from f_pages import step, opts  # noqa: E402

T0 = datetime(2026, 1, 15, 8, 0, tzinfo=timezone.utc)
ROOMS = ["climate.r2", "climate.r3"]


def thermostat(temp, when):
    if temp is None:
        return FakeState("unavailable", last_updated=when)
    return FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=when)


def run(label, temps, cycles=16):
    rig.FLOW_STATES = {e: thermostat(21.0, T0) for e in ROOMS}
    flow, entry, _h = rig.new_flow(rig.BASE_DATA, {"room_temperature_entities": ROOMS, "room_lift_enabled": True})
    for z in ({"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0},
              {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": ROOMS}):
        step(flow, "zone_groups", {"zone_pick": "add"})
        r = step(flow, "zone_group", z)
    entry.options = opts(entry, step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"}))
    from homeassistant.helpers import storage
    storage._reset_store_disk()
    hass, coord = rig.build_coord(entry, {e: thermostat(t, T0) for e, t in zip(ROOMS, temps)}, now=T0)
    rows = []
    for i in range(cycles):
        t = T0 + timedelta(minutes=30 * i)
        rig.dt_util.freeze(t)
        for k, v in rig.BASE_STATES.items():
            hass.states.set(k, rig.as_state(k, v, t))
        for e, temp in zip(ROOMS, temps):
            hass.states.set(e, thermostat(temp, t))
        d = rig.run_cycles(coord, 1)
        zt = coord._current_state.zone_temperatures
        rows.append((d["rooms"]["lift"]["size"], round(zt[1], 2), round(sum(d["horizon"]["space_power"]) / 4, 1)))
    print(f"{label}: lift max {max(r[0] or 0 for r in rows)} K; zone B as planned from {[r[1] for r in rows]}; kWh {[r[2] for r in rows]}")


if __name__ == "__main__":
    run("both thermostats read 21.0", (21.0, 21.0))
    run("one reads 21.0, the other is dead", (21.0, None))
