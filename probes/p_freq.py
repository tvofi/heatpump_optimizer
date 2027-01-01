"""A pump whose speed number never answers (an optimistic MQTT number, before its first write) beside a live speed sensor.

Arg: the tree. What the coordinator names as an input problem, for the number in each of its states, in observe and in control mode.
"""
import os
import sys

R = os.getcwd()
sys.path.insert(0, os.path.join(R, "dev/audit/rounds/round13/D17/s1"))
import rig  # noqa: E402
from datetime import timedelta  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from heatpump_optimizer import const as c, notifier  # noqa: E402


def number(value, when):
    return FakeState(value, attributes={"min": 20.0, "max": 90.0, "step": 1.0, "unit_of_measurement": "Hz"}, last_updated=when)


def run(label, value, options, sensor=True, cycles=4):
    storage._reset_store_disk()
    opt = {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.x_compressor", **options}
    if sensor:
        opt[c.CONF_COMPRESSOR_FREQ_SENSOR] = "sensor.x_compressor"
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=opt, entry_id="freq")
    states = {"sensor.x_compressor": "45"} if sensor else {}
    hass, coord = rig.build_coord(entry, {**states, "number.x_compressor": number(value, rig.NOW)})
    found, notices = [], set()
    for i in range(cycles):
        t = rig.NOW + timedelta(minutes=30 * i)
        rig.dt_util.freeze(t)
        for eid, v in {**rig.BASE_STATES, **states}.items():
            hass.states.set(eid, rig.as_state(eid, v, t))
        data = rig.run_cycles(coord, 1)
        found.append(sorted((p["input"], p["problem"]) for p in coord._input_health.details()))
        notices |= set(notifier._inputs({"input_problems": coord._input_health.details()}))
    hz, lo, hi, source = coord._frequency_reading() if hasattr(coord, "_frequency_reading") else (None,) * 4
    writes = [call for call in hass.services.calls if "number" in str(call)]
    print(f"{label}: problems at the end {found[-1]}, in {sum(bool(f) for f in found)} of {cycles} cycles, notices {sorted(notices)}; number writes {len(writes)}")


if __name__ == "__main__":
    for mode in ("observe", "control"):
        on = {c.CONF_FREQ_CONTROL_MODE: mode}
        run(f"{mode}: number 'unknown', sensor live", "unknown", on)
        run(f"{mode}: number 'unavailable', sensor live", "unavailable", on)
        run(f"{mode}: number 45, sensor live", "45", on)
        run(f"{mode}: number 'unknown', no sensor", "unknown", on, sensor=False)
    run("observe, pump declared on/off: number 'unknown', sensor live", "unknown", {c.CONF_COMPRESSOR_MODULATION: c.COMPRESSOR_MODULATION_ON_OFF})
