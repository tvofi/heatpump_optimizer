"""The house-loss learner over an indoor thermometer that drops out for an hour and comes back, in a house with two zone groups.

The first zone has the indoor thermometer and lists its two thermostats; the second lists one. Nothing in the house changes: every
reading stands still, all night, the pump on the same 1.5 kW. Args: the tree. No solve: ``_update_current_state`` every half hour.
Prints the learned loss scale with the thermometer live throughout and with the drop-out, and what each cycle folded.
"""
import os
import sys

R = os.getcwd()
sys.path.insert(0, os.path.join(R, "dev/audit/rounds/round13/D17/s1"))
import rig  # noqa: E402
import asyncio  # noqa: E402
import logging  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import zone_learning  # noqa: E402
from f_pages import step, opts  # noqa: E402

logging.disable(logging.CRITICAL)
T0 = datetime(2026, 1, 15, 20, 0, tzinfo=timezone.utc)
ROOMS = ("climate.a1", "climate.a2", "climate.b1")


def zone_options():
    """The two zones, built on the options page as a household would."""
    now = T0
    rig.FLOW_STATES = {e: FakeState("heat", attributes={"current_temperature": 21.0, "temperature": 21.0, "hvac_action": "idle"}, last_updated=now) for e in ROOMS}
    flow, entry, _hass = rig.new_flow(rig.BASE_DATA, {"room_temperature_entities": list(ROOMS)})
    for page in ({"zone_label": "A", "zone_emitter": "direct", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": list(ROOMS[:2])},
                 {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": [ROOMS[2]]}):
        step(flow, "zone_groups", {"zone_pick": "add"})
        r = step(flow, "zone_group", page)
    return opts(entry, step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"}))


def states(now, indoor, temps):
    out = {"sensor.outdoor": FakeState("-3.0", unit="°C", last_updated=now, last_reported=now),
           "sensor.indoor": FakeState("unavailable" if indoor is None else str(indoor), unit="°C", last_updated=now, last_reported=now)}
    for eid, temp in zip(ROOMS, temps):
        out[eid] = FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "heating"}, last_updated=now, last_reported=now)
    return out


def run(gone, temps=(20.4, 20.4, 21.0), cycles=20, trace=False, zones=True, power=1.5):
    storage._reset_store_disk()
    options = zone_options() if zones else {"room_temperature_entities": list(ROOMS)}
    storage._reset_store_disk()
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=options, entry_id="ret")
    with mock.patch.object(rig, "BASE_STATES", {}):
        hass, coord = rig.build_coord(entry, states(T0, 21.0, temps), now=T0)
    learned = coord._learned
    rows = []

    async def go():
        for i in range(cycles):
            now = T0 + timedelta(minutes=30 * i)
            dt_util.freeze(now)
            for eid, state in states(now, None if i in gone else 21.0, temps).items():
                hass.states.set(eid, state)
            before = (learned.house_heat_loss_scale, learned.house_heat_loss_samples)
            await coord._update_current_state()
            after = (learned.house_heat_loss_scale, learned.house_heat_loss_samples)
            watch = zone_learning.watch_of(learned, coord._ctx._thermal_params)
            rows.append((i, "gone" if i in gone else "live", None if not zones else watch.read, tuple(round(t, 2) for t in (coord._ctx._current_state.zone_temperatures or ())),
                         round(coord._ctx._current_state.room_temperature, 2), after[1] - before[1], round(after[0] - before[0], 5)))

    with mock.patch.object(type(coord), "_current_action", {"power": power, "dhw_power": 0.0}):  # a read-only view of the last plan; no solve here
        asyncio.run(go())
    if trace:
        for row in rows:
            print("     ", *row)
    return learned.house_heat_loss_scale, learned.house_heat_loss_samples


def main():
    for what, temps in (("the thermostats read 0.6 K under the thermometer", (20.4, 20.4, 21.0)), ("0.9 K over it", (21.9, 21.9, 21.0)), ("the same as it", (21.0, 21.0, 21.0))):
        base, drop = run((), temps), run((8, 9), temps, trace=what.startswith("the thermostats"))
        many = run(tuple(range(4, 40, 3)), temps, cycles=40)
        whole = run((), temps, cycles=40)
        print(f"zone groups, {what}: loss scale live throughout {base[0]:.5f} ({base[1]} samples), one drop-out of an hour {drop[0]:.5f} ({drop[1]}); "
              f"20 h live {whole[0]:.5f} ({whole[1]}), one half hour lost in every 90 min {many[0]:.5f} ({many[1]})", flush=True)
    for what, temps in (("the thermostats' mean 0.6 K under the thermometer", (20.4, 20.4, 20.4)), ("0.9 K over it", (21.9, 21.9, 21.9)), ("the same as it", (21.0, 21.0, 21.0))):
        base, drop = run((), temps, zones=False), run((8, 9), temps, zones=False, trace="trace" in sys.argv[2:])
        many, whole = run(tuple(range(4, 40, 3)), temps, cycles=40, zones=False), run((), temps, cycles=40, zones=False)
        print(f"no zone groups, {what}: loss scale live throughout {base[0]:.5f} ({base[1]} samples), one drop-out of an hour {drop[0]:.5f} ({drop[1]}); "
              f"20 h live {whole[0]:.5f} ({whole[1]}), one half hour lost in every 90 min {many[0]:.5f} ({many[1]})", flush=True)

if __name__ == "__main__":
    main()
