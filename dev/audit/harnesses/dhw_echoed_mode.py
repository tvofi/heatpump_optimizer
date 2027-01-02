#!/usr/bin/env python3
"""#4243: what the duty ledger closes a hot-water step on, when the mode select shows its own write.

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/dhw_echoed_mode.py [--assumed] [--climate off|heating] [--mode-heating] [--duty STATE]

Ported from the finder's ``dev/audit/intake/4243/repro_echoed_mode.py`` (at
b386d08b3dd78714b2999e5f19b1996f0b07c62b), credited to the reporter
nickles-lee. It drives ``duty_ledger.observe`` and ``close`` over one planned
hot-water step in which the pump runs (the meter reads above ``ran``) and the
mode select reads ``DHW (Hot Water)`` throughout, and varies only the tank:

  rose      the tank read at both ends, +2.0 K: hot water was made;
  flat      read at both ends, +0.1 K: the run made no hot water;
  one_end   read at the step's start only (sensor unavailable at the close).

A pass's evidence is read as ``pump_arbiter._observe`` reads it: the
actual-duty sensor's live state through ``pump_mode.served_duty`` (the word
``pump_signals.read_duty`` maps once its age gate passes), the
DHW set-point entity through ``inputs.read_dhw_running``, the select's
``assumed_state`` through ``inputs.reads_back``, combined by
``duty_ledger.dhw_evidence``. On a tree without those (the base, 15612092bf)
the select's mode is the evidence, as ``_observe`` read it there; on one
whose ``dhw_evidence`` takes no duty (ddaa547f28) the duty sensor is unread.

VERDICT ``mode_alone_decides=yes`` when the one-end arm closes ``delivered``
and the flat arm ``no-rise``: the select's state alone decided the step.

  default         a select that reads back, no DHW climate: ``yes`` at base and
                  at the fix (the null control: a select that is the device's
                  reading still decides).
  --assumed       the select carries ``assumed_state``: ``yes`` at base, ``no`` at
                  the fix (one end closes ``unmeasured``).
  --climate off   the DHW set-point is a climate in ``off`` with no action:
                  ``yes`` at base, ``no`` at the fix (``space-instead``).
  --mode-heating  the select reads ``Heating``: ``no`` everywhere (the finder's
                  perturbation).
  --climate heating --mode-heating
                  the climate reports ``heating`` against a select reading
                  ``Heating``: ``no`` at base (``space-instead``), ``yes`` at the
                  fix, where the verdict line reads the climate deciding, not
                  the select.
  --duty heating  the actual-duty sensor reads ``heating`` under a select that
                  reads back DHW: ``yes`` at base and at ddaa547f28 (#4243's
                  defect on an install whose device says otherwise), ``no`` at
                  the duty read (``space-instead``).
  --duty hot_water --assumed
                  the sensor reads ``hot_water`` under an ``assumed_state``
                  select: ``yes`` at base (the select decides), ``no`` at
                  ddaa547f28 (one end ``unknown``), ``yes`` at the duty read.

Exit 0 on ``yes``, 1 on ``no``.
"""
from __future__ import annotations

import inspect
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from heatpump_optimizer import duty_ledger, inputs, pump_mode

STEP = datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)
FIXED = hasattr(duty_ledger, "dhw_evidence")
DUTY_READ = FIXED and "served" in inspect.signature(duty_ledger.dhw_evidence).parameters


def evidence(label: str, assumed: bool, climate: str | None, duty: str | None) -> tuple[bool | None, bool]:
    """The pass's (evidence, echo), read as ``pump_arbiter._observe`` reads them."""
    echo = pump_mode.resolve(label) == pump_mode.MODE_DHW
    if not FIXED:
        return echo, echo
    states = {"select.mode": SimpleNamespace(state=label, attributes={"assumed_state": True} if assumed else {})}
    if climate == "off":
        states["climate.dhw"] = SimpleNamespace(state="off", attributes={})
    elif climate == "heating":
        states["climate.dhw"] = SimpleNamespace(state="heat", attributes={"hvac_action": "heating"})
    hass = SimpleNamespace(states=states)
    dhw_entity = "climate.dhw" if climate else "number.dhw"
    read = (inputs.read_dhw_running(hass, dhw_entity), echo, inputs.reads_back(hass, "select.mode"))
    if DUTY_READ:
        read = (pump_mode.served_duty(duty),) + read
    return duty_ledger.dhw_evidence(*read), echo


def run(arm: str, label: str, assumed: bool, climate: str | None, duty: str | None) -> dict:
    tank_open, tank_close = 40.0, {"rose": 42.0, "flat": 40.1, "one_end": None}[arm]
    held = SimpleNamespace(step=None, log=[], writes=[], last_duty=None)
    plan = object()
    dhw_mode, echo = evidence(label, assumed, climate, duty)
    extra = {"dhw_echo": echo} if FIXED else {}
    closed = None
    for minute in range(0, 16):  # one pass a minute, the 16th opens the next step and closes this one
        now = STEP + timedelta(minutes=minute)
        tank = tank_open if minute == 0 else (tank_close if minute == 15 else None)
        inp = SimpleNamespace(state=SimpleNamespace(dhw_temperature=tank), plan=plan)
        closed = duty_ledger.observe(held, inp, "dhw" if minute < 15 else None, now, ran=True,
                                     dhw_mode=dhw_mode, start_below=None, faulted=False, **extra) or closed
    return closed


def main(argv: list[str]) -> int:
    label = "Heating" if "--mode-heating" in argv else "DHW (Hot Water)"
    assumed = "--assumed" in argv
    climate = argv[argv.index("--climate") + 1] if "--climate" in argv else None
    duty = argv[argv.index("--duty") + 1] if "--duty" in argv else None
    out = {}
    for arm in ("rose", "flat", "one_end"):
        row = run(arm, label, assumed, climate, duty)
        out[arm] = row["verdict"]
        print(f"RESULT arm={arm} select={label.replace(' ', '_')} assumed={assumed} climate={climate} duty={duty} "
              f"fixed={FIXED} duty_read={DUTY_READ} planned={row['planned']} actual={row['actual']} verdict={row['verdict']} "
              f"tank_open={row['tank_open']} tank_close={row['tank_close']}")
    yes = out["one_end"] == "delivered" and out["flat"] == "no-rise"
    print(f"VERDICT mode_alone_decides={'yes' if yes else 'no'} control_flat={out['flat']}")
    return 0 if yes else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
