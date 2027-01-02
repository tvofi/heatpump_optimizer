"""Commit 2's test of the charge flag, pure: whose order a charge belongs to, pass by pass. Red on the wording of 31558c940b.

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub python3 spike/test_charge.py [--old]
Each pass: (a hot-water charge runs, what the pass served). Expected: whether the next solve is told of an unasked charge.
--old removes the gate clause from ``note_charge``, as commit 2 was worded: the first four rows turn red. The last two are the null rows.
"""
import sys
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from datetime import datetime, timezone
from types import SimpleNamespace as NS
from heatpump_optimizer import duty_switch, pump_signals
NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
ROWS = {
    "under way as the setting becomes Yes": ([(True, "gate"), (True, "gate")], False),
    "the same, over by the third pass": ([(True, "gate"), (True, "gate"), (False, "gate")], False),
    "outlasts a boost": ([(False, "gate"), (True, "hold"), (True, "gate"), (True, "gate")], False),
    "outlasts a planned step": ([(False, "gate"), (True, "step"), (True, "gate"), (True, "gate")], False),
    "begins under a gate that stood": ([(False, "gate"), (True, "gate")], True),
    "begins and ends between two solves": ([(False, "gate"), (True, "gate"), (False, "gate")], True),
    "asked for: a planned step": ([(False, "gate"), (True, "step")], False),
    "no charge at all": ([(False, "gate"), (False, "gate")], False),
}


def record():
    rec = object.__new__(duty_switch._Record)
    rec.__dict__.update(hass=None, charge=None, charge_peak_c=None, run_open=None, run_step=None, solved_charge=True, gate_stood=False, charged=False, unasked=False)
    return rec


def main():
    old, red = "--old" in sys.argv, 0
    for name, (passes, want) in ROWS.items():
        rec = record()
        for runs, served in passes:
            pump_signals.read_duty = lambda reader, d="dhw" if runs else "idle": (d, None)
            rec.gate_stood = rec.gate_stood or old
            duty_switch.note_charge(rec, NS(read=lambda key: NS(ok=True, value=50.0)), {"dhw_setpoint": None, "mode": None}, False, False, None, 55.0,
                                    NOW if served == "step" else None, hold_at=NOW if served == "hold" else None)
            rec.end_pass(served == "gate")
        got = rec.take_charges(True)[1]
        red += got is not want
        print(f"{'ok ' if got is want else 'RED'} {name}: unasked={got}, wanted {want}")
    for name, solves, want in (("not steered: under way at the change, then over", [True, True, False], [False, False, False]), ("not steered: begins under a Yes", [False, True], [False, True])):
        rec, got = record(), []
        for runs in solves:  # no Control pass: the solve's own last reading
            rec.solved_charge = runs
            got.append(rec.take_charges(True)[1])
        red += got != want
        print(f"{'ok ' if got == want else 'RED'} {name}: unasked={got}, wanted {want}")
    sys.exit(bool(red))


if __name__ == "__main__":
    main()
