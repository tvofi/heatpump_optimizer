"""The real coordinator through a source that lets the tank fall and comes back: the answer, the plan and the idle row, cycle by cycle.

Command, once in each tree: PYTHONPATH=tests:tests/hastub python3 spike/track.py
Metric: per half-hour cycle the answer, the planned hot-water kWh of 24 h, the comparison's cost and the idle step's tank set-point.
Null control: the last four rows repeat the track with the option off: the plan never empties.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "h17"))
import asyncio, rig
from datetime import timedelta
from ctx import CTX, DUTY, DUTY_ST
from heatpump_optimizer import hybrid_source, pump_arbiter
from homeassistant.util import dt as dt_util
O = {**DUTY, **CTX["hybrid"]["options"], "hybrid_source_availability_entity": "binary_sensor.avail"}
S = {**DUTY_ST, **CTX["hybrid"]["states"]}
#: tank C, the pump's mode, the season switch
TRACK = [(52.0, "Heating", "on"), (47.0, "Heating", "on"), (44.0, "Heating", "on"), (46.0, "Hot water", "on"), (54.0, "Hot water", "on"), (51.0, "Heating", "on"),
         (50.0, "Heating", "on"), (54.0, "Heating", "on"), (44.5, "Heating", "on"), (44.0, "Heating", "off"), (52.0, "Heating", "on")]


def drive(owns, track):
    first = {**S, "binary_sensor.avail": "on", "sensor.dhw": str(track[0][0])}
    rig.FLOW_STATES = first
    res, e = asyncio.run(rig.save_option("building", "hybrid_source_owns_dhw", owns, rig.BASE_DATA, O))
    h, c = rig.build_coord(e, first, flat=False)
    for i, (tank, mode, avail) in enumerate(track):
        t = rig.NOW + timedelta(minutes=30 * i)
        dt_util.freeze(t)
        for k, v in {**rig.BASE_STATES, **first, "sensor.dhw": str(tank), "select.mode": mode, "binary_sensor.avail": avail}.items():
            h.states.set(k, rig.as_state(k, v, t))
        before = len(h.services.calls)
        d = rig.run_cycles(c, 1)
        row = pump_arbiter.desired(c, c.arbiter_inputs(), "idle", dt_util.now())
        writes = [str(x[2].get("option") or x[2].get("value")) for x in h.services.calls[before:] if x[1] in ("select_option", "set_value")]
        print(f"option={'on ' if owns else 'off'} cycle {i:2d} tank {tank:4.1f} mode {mode:10s} season {avail:3s} answer={str(getattr(hybrid_source.observed(c), 'hot_water', '-')):12s} "
              f"plan={sum(x or 0 for x in d['horizon']['dhw_power']) / 4:5.2f} kWh comparison={float(d.get('baseline_cost') or 0):6.2f} idle set-point={row.dhw_setpoint} writes={writes}", flush=True)


if __name__ == "__main__":
    drive(True, TRACK)
    drive(False, TRACK[:4])
