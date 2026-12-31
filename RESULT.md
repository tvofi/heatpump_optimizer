Fix review: merge 9d8268147f09bd81193a81fa91d125c9e2050c68

This part read `git diff 36ae0e8c423f4a55ff16ad208d3355561f0e00c8 9d8268147f09bd81193a81fa91d125c9e2050c68`. The rest of the head is covered by the two earlier verdicts: everything up to e1c44daaab8359cb07bae88178453401a8c0e618 by f72a15060f09763e6e05a1d6a39af5c99fd80abb, and e1c44daaab..36ae0e8c42 by 4bdeefb8f5df08f1c66475d71fc85a225ee2a250, whose one blocking finding is cured here. No blocking finding.

## 1. The finding is cured

The earlier reviewer's ref holds its verdict and no harness, so the replay was rebuilt from its description; both scripts are at the end. `arbiter_inputs()` of a real coordinator on the test stubs, each of the four slots, combi flag on and off, against the expected value of every field (the live reading, else the cycle's own value; a combi store takes the other probe):

| case | 36ae0e8c42 | 9d8268147f |
|---|---|---|
| slot holds a list, a dict or a Python set: first read, second read, read after the flag flips inside the minute | 0 of 72, all `TypeError` | 72 of 72 |
| slot holds a number, None, empty text, a set entity or an id with no entity: the same three reads | 120 of 120 | 120 of 120 |
| a good sensor turns removed, unavailable, unknown, non-numeric or stale inside the minute, then comes back | 120 of 120 | 120 of 120 |
| all | 240 of 312 | 312 of 312 |

No stale value was kept in any case. Whole update cycles (`_async_update_data`, scenario `winter/1z/dhw`), a list in each slot in turn and a dict in the hot water and the outdoor slot: at the old head all six end in `UpdateFailed` with no cycle done; at the new head all six complete 5 of 5.

## 2. Null control: ordinary text ids

- `winter/1z/space`, `winter/1z/dhw`, `winter/2z/dhw`, 5 cycles each, both heads: every arbiter input is equal, and the payload differs only in the wall-clock fields `input_ages_at`, `last_optimization`, `next_optimization`, `solve_time_ms`. These runs write nothing, so they say nothing about writes.
- For the writes, `winter/1z/dhw` with the arbiter in control mode, a set-point entity and a fixed clock, once with steady and once with moving sensors: 3 writes at each head, equal, and inputs and payload equal in every field.

## 3. The mutation ledger

Each fault applied alone in its own copy of the head, then `tests/guard_pins.py`. The four ledger entries are true.

| fault | guard_pins |
|---|---|
| ledger: `LiveRead.read` GUARD_OFF | red, stops with `AttributeError` |
| ledger: `LiveRead.read` RETURN_DEL | red, stops with `AttributeError` |
| ledger: `live_state` GUARD_OFF | red, 1 of 1092 (c39) |
| ledger: `live_state` RETURN_DEL | red, stops with `AttributeError` |
| the repair undone (no `isinstance`) | red, stops with `TypeError` |
| combi flag out of the key | red, 1 of 1092 (c39) |
| sensor states, minute, or cycle state out of the key; always rebuild (four runs) | red, 1 of 1092 each (c39) |

The combi row closes note 2 of the earlier verdict.

## 4. Suites at the head

| script | result |
|---|---|
| `tests/guard_pins.py` | 1092 of 1092 |
| `tests/cycle_lane.py` | 30 of 30; `loop_calls` 11607 to 12203, limits 12932 to 13606 |
| `tests/features_actuation.py` | 739 of 739 |
| `tests/structure.py` | passed |
| `tests/comment_ratchet.py` | OK |

A first start of guard_pins, cycle_lane and features_actuation lacked the stub path (`PYTHONPATH=tests/hastub`) and measured nothing; the rows are the second start.

## 5. The body against the head

Checked and right: the head SHA; the kept-reading paragraph, by section 3; three structure budgets down and no recorded value up; six coordinator fixtures and two card states claimed; the workflow limits; 54 to 55 in `tests/README.md`; VERSION, manifest version and notes heading untouched; the merge into main is clean. Four production files changed after 960fe25716; the body's "no later commit moves a plan" was compared in the three scenarios of section 2 only, where the plan is equal.

Note: stale-body: the forward-carry section says its destinations are groups of `dev/programme/rosters/wave-r12-groups.json`; R12-LATE-REPAIRS is not in that file at the head. The other three are.
Carry: dismissed: paperwork in the body, no code depends on it

Note: figure: the body gives 11615 `loop_calls` for `winter/1z/space`; this run at the head gives 11607, as did the earlier review at 36ae0e8c42. Both are under the limit of 12932.
Carry: dismissed: eight calls apart, the conclusion is the same

## What was not checked

CI at this head was not finished when this was written: `tests / fast` 1/4 and 2/4, `coverage`, `closures`, `replay`, `arch-instrument`, `mutation` and `instrument-self-tests` were still running. `gate` was red because it waits for that run; `nightly-status` was red, as the body says, and is not a required check. The merge still needs those runs green. The red history of earlier heads was not read. The other statements of the body belong to the parts the earlier verdicts cover and were not re-measured.

## The two scripts

Run in a tree's root with `PYTHONPATH=tests/hastub`. Built by this reviewer.

### slots.py
```python
"""Reviewer's replay: arbiter_inputs() with odd slots. Run in a tree root: PYTHONPATH=tests/hastub python3 slots.py"""
import sys
from datetime import timedelta
sys.argv = [sys.argv[0]]
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C, coordinator as cm, pump_arbiter as pa
from heatpump_optimizer.thermal_model import ThermalState
from homeassistant.util import dt as dt_util

T = dt_util.utcnow().replace(second=5, microsecond=0)
SLOTS = [("buffer_tank_temperature", C.CONF_BUFFER_TANK_TEMP_ENTITY, "sensor.buf", "41.0", 36.0),
         ("dhw_temperature", C.CONF_DHW_TEMP_ENTITY, "sensor.dhw", "48.5", 45.0),
         ("room_temperature", C.CONF_INDOOR_TEMP_ENTITY, "sensor.in", "21.4", 20.0),
         ("outdoor_temperature", C.CONF_OUTDOOR_TEMP_ENTITY, "sensor.out", "-7.5", 0.0)]
VALUES = {"list": ["sensor.dhw"], "dict": {"entity": "sensor.dhw"}, "number": 7, "none": None, "empty": "",
          "pyset": {"sensor.dhw"}, "entity": "KEEP", "unknown_id": "sensor.gone"}
fs = lambda v, t=T: FakeState(v, attributes={"unit_of_measurement": "°C"}, last_updated=t)
n = 0


def make(slot=None, val="KEEP", combi=False):
    global n
    n += 1
    hass = FakeHass({e: fs(v) for _, _, e, v, _ in SLOTS})
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", C.CONF_DHW_ENABLED: True, C.CONF_DHW_COMBI_TANK_ENABLED: combi,
           C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 500.0, **{k: e for _, k, e, _, _ in SLOTS}}
    if val != "KEEP":
        cfg[slot] = val
    c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(entry_id=f"e{n}", data=cfg))
    c._current_state = ThermalState(slab_temperature=21.0, **{f: s for f, _, _, _, s in SLOTS})
    assert bool(c._thermal_params.combi_tank_active) is combi
    return hass, c


def expect(bad, combi):
    """Each field: its live reading, or the cycle's own value where the slot does not read."""
    live = {f: (None if f == bad else float(v)) for f, _, _, v, _ in SLOTS}
    if combi:
        b, d = live["buffer_tank_temperature"], live["dhw_temperature"]
        live["buffer_tank_temperature"] = live["dhw_temperature"] = b if b is not None else d
    return {f: (live[f] if live[f] is not None else s) for f, _, _, _, s in SLOTS}


def got(c):
    try:
        st = c.arbiter_inputs().state
    except Exception as e:  # the finding itself
        return f"RAISES {type(e).__name__}"
    return {f: getattr(st, f) for f, *_ in SLOTS}


tally = {}
def check(group, name, g, w):
    ok = g == w
    a = tally.setdefault(group, [0, 0]); a[0] += ok; a[1] += 1
    if not ok:
        print(f"  BAD {group} {name}: got {g if isinstance(g, str) else {k: v for k, v in g.items() if v != w[k]}}")


dt_util.freeze(T)
for f, key, eid, good, _ in SLOTS:
    for combi in (False, True):
        for vn, val in VALUES.items():
            _, c = make(key, val, combi)
            w = expect(None if vn == "entity" else f, combi)
            check(f"slot={vn}", f"{f} combi={combi}", got(c), w)
            check(f"slot={vn} again", f"{f} combi={combi}", got(c), w)          # the kept reading
            c._thermal_params.dhw_combi_tank_enabled = not combi                # flag flips inside the minute
            if bool(c._thermal_params.combi_tank_active) is not combi:
                check(f"slot={vn} flag flipped", f"{f} combi={combi}", got(c), expect(None if vn == "entity" else f, not combi))
        # a sensor that read well goes bad inside the same minute: never the kept value
        for bn, bad in (("removed", None), ("unavailable", FakeState("unavailable")), ("unknown", FakeState("unknown")),
                        ("garbage", fs("abc")), ("stale", fs(good, T - timedelta(hours=48)))):
            hass, c = make(combi=combi)
            check("good first", f, got(c), expect(None, combi))
            if bad is None:
                hass.states._states.pop(eid)
            else:
                hass.states._states[eid] = bad
            check(f"goes {bn}", f"{f} combi={combi}", got(c), expect(f, combi))
            hass.states._states[eid] = fs(good)
            check(f"back from {bn}", f"{f} combi={combi}", got(c), expect(None, combi))
for g, (a, b) in tally.items():
    print(f"{g:28s} {a}/{b}")
print("TOTAL", sum(a for a, _ in tally.values()), "of", sum(b for _, b in tally.values()))
```

### cycles.py
```python
"""Reviewer's replay: real update cycles. Run in a tree root: PYTHONPATH=tests/hastub python3 cycles.py <label> <arm> <out.json>
arm: text = ordinary ids in the four slots; list:<n> / dict:<n> = slot n stored as a list / dict"""
import json, sys
label, arm, out = sys.argv[1:4]
sys.argv = [sys.argv[0]]
sys.path[:0] = ["tests", "custom_components"]
import cycle_lane as cl
from heatpump_optimizer import const as C, coordinator as cm
from homeassistant.util import dt as dt_util
KEYS = [(C.CONF_BUFFER_TANK_TEMP_ENTITY, "sensor.rbuf", "41.0"), (C.CONF_DHW_TEMP_ENTITY, "sensor.rdhw", "48.5"),
        (C.CONF_INDOOR_TEMP_ENTITY, "sensor.rin", "21.4"), (C.CONF_OUTDOOR_TEMP_ENTITY, "sensor.rout", "-3.5")]
extra = {k: e for k, e, _ in KEYS}
WRITE = arm.startswith("w-"); arm0 = arm; arm = arm.removeprefix("w-")
if WRITE:  # the arbiter in control mode with a set-point entity, clock fixed and stepped a quarter an update
    extra |= {C.CONF_PUMP_DUTY_MODE: "control", C.CONF_SPACE_SETPOINT_ENTITY: "number.flow", C.CONF_SPACE_SETPOINT_UNIT: "flow",
              C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply"}
if arm not in ("text", "moving"):
    kind, i = arm.split(":")
    extra[KEYS[int(i)][0]] = ["sensor.rdhw"] if kind == "list" else {"entity": "sensor.rdhw"}
Entry = cl.FakeEntry
def entry(*a, **k):
    e = Entry(*a, **k)
    e.data = {**e.data, **extra}
    return e
cl.FakeEntry = entry
rows, inputs, box = [], [], {}
real, real_in = cm.HeatPumpOptimizerCoordinator._async_update_data, cm.HeatPumpOptimizerCoordinator.arbiter_inputs
def spy(self):
    r = real_in(self)
    inputs.append(repr(r.state))
    return r
async def upd(self):
    if WRITE:
        from datetime import datetime, timedelta, timezone
        k = box["k"] = box.get("k", -1) + 1
        dt_util.freeze(datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc) + timedelta(minutes=15 * k))
        if k == 0:
            self.hass.states._states["number.flow"] = cl.FakeState("25.0", attributes={"min": 20.0, "max": 65.0, "step": 0.5, "unit_of_measurement": "°C"})
        self.hass.states._states["sensor.supply"] = cl.FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=dt_util.utcnow())
    for i, (_, e, v) in enumerate(KEYS):
        if arm == "moving":
            v = str(float(v) + (-1) ** i * box["k"])
        self.hass.states._states[e] = cl.FakeState(v, attributes={"unit_of_measurement": "°C"}, last_updated=dt_util.utcnow())
    box["hass"] = self.hass
    d = await real(self)
    rows.append(json.loads(json.dumps(d, default=str, sort_keys=True)))
    return d
cm.HeatPumpOptimizerCoordinator._async_update_data = upd
cm.HeatPumpOptimizerCoordinator.arbiter_inputs = spy
err = None
try:
    cl._measure(label, False)
except Exception as e:
    err = f"{type(e).__name__}: {e}"
calls = json.loads(json.dumps(box["hass"].services.calls, default=str)) if box else []
json.dump({"err": err, "cycles": rows, "writes": calls, "inputs": inputs}, open(out, "w"), sort_keys=True)
print(label, arm0, "err=", err, "cycles=", len(rows), "writes=", len(calls), "arbiter_inputs=", len(inputs))
```
