#!/usr/bin/env python3
"""Metric: for each surviving mutant, whether one reachable input makes production answer differently.

Each arm calls the production function on one input, unmutated and (in a forked child, through
forkdrive.apply_mutant) mutated, and prints both answers. `differs=1` means the mutant is not
equivalent, so a suite that stays green on it has a gap; prescreen.json and the pool logs hold that half.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/gaps.py
Expected: RESULT gaps_distinguished equals the number of arms (exact).
Key: the returned value.  Perturbation: `--null` applies no mutant; every arm must then read differs=0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
"""
import json
import os
import pathlib
import sys
import time
import types
from datetime import datetime, timedelta, timezone

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forkdrive  # noqa: E402
import sites  # noqa: E402

sys.path.insert(0, str(forkdrive.ROOT / "tests"))
sys.path.append(str(forkdrive.ROOT))
import harness  # noqa: E402,F401  (installs the stub paths the suite uses)
from custom_components.heatpump_optimizer import accuracy, inputs, ledger, quiet_windows, store  # noqa: E402
from custom_components.heatpump_optimizer.const import CONF_PV_PRODUCTION_ENTITY  # noqa: E402

SWAPS = int(next(x for x in open("/proc/vmstat") if x.startswith("pswpin ")).split()[1])
START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)


def months(*keys):
    return types.SimpleNamespace(months={k: {} for k in keys})


def receipts(book, held, current):
    kept, closed = ledger.roll_receipts(book, held, current, lambda m: {"month": m})
    return [len(kept), closed, sorted(kept)[-1:] if kept else []]


def samples():
    made = []
    for hour in (0, 12, 24):
        made.append(types.SimpleNamespace(when=START + timedelta(hours=hour), actual_temp=20.0 + hour / 10,
                                          actual_cost=None, interval_h=1.0))
    return made


def tracker_second_plan():
    """A first midnight plan that promises nothing, then a good one in the same hour."""
    t = accuracy.AccuracyTracker()
    good = dict(dt_h=1.0, room=[20.0] * 25, space=[1.0] * 24, dhw=[], prices=[1.0] * 24)
    t.note_promise(START, good["dt_h"], good["room"], [None] * 24, good["dhw"], good["prices"])
    t.note_promise(START + timedelta(minutes=30), *good.values())
    return sorted("held" if v else "none" for v in t.promises.values())


def step_of(value):
    state = types.SimpleNamespace(state="21", attributes={"step": value})
    return inputs.setpoint_step(types.SimpleNamespace(states={"number.valve": state}), "number.valve")


def power_of(age_hours):
    """The live PV production a meter last heard `age_hours` ago gives; its limit is 30 min."""
    heard = datetime.now(timezone.utc) - timedelta(hours=age_hours)
    state = harness.FakeState("2.5", unit="kW", last_updated=heard, last_reported=heard)
    hass = quiet_windows.StateLookupHass({"sensor.pv": state}.get)
    return inputs.InputReader(hass, {CONF_PV_PRODUCTION_ENTITY: "sensor.pv"}).read_state_power_kw(
        CONF_PV_PRODUCTION_ENTITY, entity_id="sensor.pv", sign="clamp")


def climate_setpoint(mode):
    state = harness.FakeState(mode, attributes={"temperature": 21.0})
    return inputs.setpoint_and_unit(types.SimpleNamespace(
        states={"climate.pump": state}, config=types.SimpleNamespace(units=None)), "climate.pump")


PROMISE = {"start": START.isoformat(), "step_minutes": 60.0, "room": [20.0, 20.1], "cost": [0.0, 1.0]}
ARMS = {
    "open month is not frozen": ("roll_receipts", "k <= current",
                                 lambda: receipts(months("2026-01", "2026-02"), {}, "2026-02")),
    "receipts keep two years": ("roll_receipts", "(0)", lambda: receipts(
        months(), {"%d-%02d" % (y, m): {} for y in (2023, 2024, 2025) for m in range(1, 13)}, "2026-01")),
    "a one-step plan promises": ("plan_promise", "steps <= 1", lambda: accuracy.plan_promise(
        START, 24.0, [20.0, 20.5], [1.0], [], [1.0])),
    "hot water exactly as long as the plan": ("plan_promise", "len(dhw) <= steps", lambda: accuracy.plan_promise(
        START, 1.0, [20.0] * 3, [1.0] * 2, [1.0] * 2, [1.0] * 2)),
    "a plan of no step promises nothing": ("plan_promise", "GUARD_OFF f4529abb", lambda: accuracy.plan_promise(
        START, 1.0, [20.0], [], [], [])),
    "the sample ending at the start is yesterday's": ("measured_since", "start <= s.when <= end",
                                                      lambda: accuracy.measured_since(samples(), START, PROMISE)["t"]),
    "the sample ending at the 24 h mark counts": ("measured_since", "start < s.when < end",
                                                  lambda: accuracy.measured_since(samples(), START, PROMISE)["t"]),
    "a stored two-point promise survives a restart": ("_stored_promise", "len(room) <= 2",
                                                      lambda: accuracy._stored_promise(PROMISE)),
    "an empty first plan does not take the day": ("note_promise", "GUARD_OFF eb1bcbd4", tracker_second_plan),
    "a set-point step of 0 falls to the default": ("setpoint_step", "step >= 0.0", lambda: step_of(0)),
    "a stored tuple is scrubbed": ("_sanitize", "GUARD_OFF da029f63", lambda: [repr(v) for v in store._sanitize(
        (float("nan"), 1.0))]),
    "a PV reading ten hours old is no reading": ("read_state_power_kw", "GUARD_OFF a9753b91", lambda: [
        power_of(10.0), power_of(0.0)]),
    "a climate entity of unknown state has no set-point": ("setpoint_and_unit", "GUARD_OFF 18e62c8d", lambda: [
        climate_setpoint("unknown"), climate_setpoint("heat")]),
}


def main():
    null = "--null" in sys.argv
    rows, seen = sites.load(), 0
    for name, (scope, text, ask) in ARMS.items():
        hit = [r for r in rows if not (r["triage"] and r["triage"]["verdict"] == "equivalent")
               and ("%s " % scope) in r["key"].replace(".", " ").replace(":", " ") and (text in r["new"] or text in r["key"])]
        assert len(hit) == 1, (name, [h["new"] for h in hit])
        before = json.dumps(ask(), default=str)
        read, write = os.pipe()
        if not os.fork():
            if not null:
                assert forkdrive.apply_mutant(hit[0]) >= 1, "no function swapped"
            try:
                after = json.dumps(ask(), default=str)
            except Exception as exc:  # the mutant's answer may be a raise
                after = "raises " + repr(exc)[:80]
            os.write(write, after.encode())
            os._exit(0)
        os.close(write)
        after = os.read(read, 65536).decode()
        os.wait()
        seen += before != after
        print("RESULT differs[%s]=%d count  L%d %s\n    was %s\n    now %s" % (
            name, before != after, hit[0]["line"], hit[0]["new"].strip()[:90], before[:170], after[:170]))
    print("RESULT gaps_distinguished=%d count of %d" % (seen, len(ARMS)))
    swaps = int(next(x for x in open("/proc/vmstat") if x.startswith("pswpin ")).split()[1]) - SWAPS
    print("RESULT thread_factor=%.3f\nRESULT load1=%.2f\nRESULT swapins=%d" % (
        time.process_time() / max(time.thread_time(), 1e-9), os.getloadavg()[0], swaps))


if __name__ == "__main__":
    main()
