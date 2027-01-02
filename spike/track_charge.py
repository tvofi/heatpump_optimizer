"""The real coordinator and its control passes around a charge: one under way as the option becomes Yes, one after a boost or a disinfection cycle, one the pump starts by itself.

Command (root of a tree with prototype.patch, h17 = the finder's rig beside this file):
PYTHONPATH=tests:tests/hastub python3 spike/track_charge.py [house] [track] [--old]
--old: the wording of 31558c940b, a running charge counts as unasked whenever the published step does not ask for it.
Metric per half-hour cycle: the answer, the planned hot-water kWh of 24 h, the set-point left on the entity. A control pass runs 10 and 20 minutes after each cycle.
Null control: house `none` (no duty sensor, no start hysteresis) never hands back; track `own` must hand back in both wordings where a duty sensor is mapped.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "h17"))
import asyncio, rig
from datetime import datetime, timedelta, timezone
from ctx import CTX, DUTY, DUTY_ST
from heatpump_optimizer import boost, duty_switch, hybrid_source, pump_arbiter
from homeassistant.util import dt as dt_util
OPTS = {**DUTY, **CTX["hybrid"]["options"], "hybrid_source_availability_entity": "binary_sensor.avail", "dhw_setpoint": 55.0}
STATES = {**DUTY_ST, **CTX["hybrid"]["states"], "binary_sensor.avail": "on", "number.dsp": "55.0", "select.mode": "Heating + hot water"}
HOUSES = {"duty": ({"heat_pump_duty_entity": "sensor.duty"}, True), "hyst": ({"dhw_hysteresis_entity": "sensor.x_dhw_hysteresis"}, False), "none": ({}, False),
          "no switch": ({"heat_pump_duty_entity": "sensor.duty", "heat_pump_switch_entity": None}, True)}
#: cycles: (tank C, the pump charges); a mark starts a boost or a disinfection after that cycle
TRACKS = {"change": [(48.0, 1), (54.0, 1), (51.0, 0), (50.0, 0), (54.0, 0)],
          "boost": [(52.0, 0), (51.0, 0, "boost"), (51.0, 1), (54.0, 1), (53.0, 0), (52.0, 0)],
          "disinf": [(52.0, 0), (51.0, 0, "disinfection"), (57.0, 1), (60.0, 1), (58.0, 0)],
          "own": [(52.0, 0), (51.0, 0), (51.0, 1), (54.0, 1), (53.0, 0), (50.0, 0), (54.0, 0), (52.0, 0)]}


def put(h, tank, charge, duty, t):
    now = {k: h.states.get(k).state for k in ("number.dsp", "select.mode", "switch.hp", "number.sp") if h.states.get(k) is not None}
    for k, v in {**rig.BASE_STATES, **STATES, "sensor.x_dhw_hysteresis": "5.0", **now, "sensor.dhw": str(tank), **({"sensor.duty": "hot_water" if charge else "heating"} if duty else {})}.items():
        h.states.set(k, rig.as_state(k, v, datetime.now(timezone.utc) if k == "sensor.duty" else t))  # the reader ages it by the wall clock


def settle(h, seen):
    """The entities take what was written to them."""
    for x in h.services.calls[seen:]:
        e, v = x[2].get("entity_id"), x[2].get("option", x[2].get("value"))
        e = e[0] if isinstance(e, list) else e
        if v is not None and e in ("number.dsp", "number.sp", "select.mode"):
            h.states.set(e, rig.as_state(e, str(v), dt_util.now()))
    return len(h.services.calls)


def drive(house, track):
    extra, duty = HOUSES[house]
    opts = {k: v for k, v in {**OPTS, **extra}.items() if v is not None}
    rig.FLOW_STATES = {**STATES, "sensor.duty": "hot_water"}
    res, e = asyncio.run(rig.save_option("building", "hybrid_source_owns_dhw", True, rig.BASE_DATA, opts))
    h, c = rig.build_coord(e, {**STATES, "sensor.dhw": str(TRACKS[track][0][0])}, flat=False)
    seen, view = 0, None
    for i, (tank, charge, *mark) in enumerate(TRACKS[track]):
        t = rig.NOW + timedelta(minutes=30 * i)
        dt_util.freeze(t); put(h, tank, charge, duty, t)
        d = rig.run_cycles(c, 1); seen = settle(h, seen)
        ob = hybrid_source.observed(c)
        print(f"{house:9s} {track:6s} cycle {i} tank {tank:4.1f} {'charge' if charge else '      '} answer={str(ob.hot_water):12s} plan={sum(x or 0 for x in d['horizon']['dhw_power']) / 4:5.2f} kWh "
              f"set-point={h.states.get('number.dsp').state}", flush=True)
        if view is not None:
            c._legionella.arbiter_view, view = view, None
        if mark == ["disinfection"]:  # the integration holds the pump's disinfection for half an hour
            view = c._legionella.arbiter_view
            c._legionella.arbiter_view = lambda real=view: {**real(), "disinfecting": True}
        if mark == ["boost"]:
            boost.held_for(c).set(boost.CHANNEL_DHW, True, dt_util.now(), duration=timedelta(minutes=15))
        for m in (10, 20):
            dt_util.freeze(t + timedelta(minutes=m))
            nxt = TRACKS[track][min(i + 1, len(TRACKS[track]) - 1)]
            put(h, tank, nxt[1] if m == 20 else charge, duty, dt_util.now())
            asyncio.run(pump_arbiter.apply(c)); seen = settle(h, seen)


if __name__ == "__main__":
    if "--old" in sys.argv:
        real = duty_switch.note_charge

        def note(rec, *a, hold_at=None, **k):
            was = rec.gate_stood
            rec.gate_stood = True
            real(rec, *a, hold_at=hold_at, **k)
            rec.gate_stood = was
        duty_switch.note_charge = note
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    for house in [a for a in words if a in HOUSES] or HOUSES:
        for track in [a for a in words if a in TRACKS] or TRACKS:
            drive(house, track)
