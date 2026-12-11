#!/usr/bin/env python3
"""#4243: what the duty ledger closes a hot-water step on, when the mode is an echo.

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/intake/4243/repro_echoed_mode.py

``duty_ledger.observe`` takes ``dhw_mode`` from the operating-mode select's
state (``pump_arbiter._observe``). On the reporter's install that select is an
optimistic template: its state is the last option written, whatever the pump
does. This drives ``observe`` and ``close`` themselves over one planned
hot-water step in which the pump runs (the meter reads above ``ran``) and the
select reads ``DHW (Hot Water)`` throughout, and varies only the tank
evidence:

  rose      the tank read at both ends, +2.0 K: hot water was made;
  flat      read at both ends, +0.1 K: the run made no hot water;
  one_end   read at the step's start only (sensor unavailable at the close).

No input here says what the pump's own hot-water thermostat (the reporter's
``climate.*_dhw``) read: the ledger has no slot for it, which is the finding.
VERDICT ``mode_alone_decides=yes`` when the one-end arm closes ``delivered``:
with no tank reading at one end, the select's state alone decides, and an
echoed select then reports the write. The flat arm is the control: two tank
readings overrule the mode (``no-rise``).

Perturbation: ``--mode-heating`` makes the select read ``Heating``; the
one-end arm must then close ``space-instead`` (VERDICT ``no``, exit 1).
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from heatpump_optimizer import duty_ledger, pump_mode

STEP = datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)


def run(arm: str, mode_label: str) -> dict:
    tank_open, tank_close = 40.0, {"rose": 42.0, "flat": 40.1, "one_end": None}[arm]
    held = SimpleNamespace(step=None, log=[], writes=[], last_duty=None)
    plan = object()
    dhw_mode = pump_mode.resolve(mode_label) == pump_mode.MODE_DHW  # pump_arbiter._observe's reading
    closed = None
    for minute in range(0, 16):  # one pass a minute, the 16th opens the next step and closes this one
        now = STEP + timedelta(minutes=minute)
        tank = tank_open if minute == 0 else (tank_close if minute == 15 else None)
        inp = SimpleNamespace(state=SimpleNamespace(dhw_temperature=tank), plan=plan)
        closed = duty_ledger.observe(held, inp, "dhw" if minute < 15 else None, now, ran=True,
                                     dhw_mode=dhw_mode, start_below=None, faulted=False) or closed
    return closed


def main(argv: list[str]) -> int:
    label = "Heating" if "--mode-heating" in argv else "DHW (Hot Water)"
    out = {}
    for arm in ("rose", "flat", "one_end"):
        row = run(arm, label)
        out[arm] = row["verdict"]
        print(f"RESULT arm={arm} select={label.replace(' ', '_')} planned={row['planned']} "
              f"actual={row['actual']} verdict={row['verdict']} tank_open={row['tank_open']} tank_close={row['tank_close']}")
    yes = out["one_end"] == "delivered" and out["flat"] == "no-rise"
    print(f"VERDICT mode_alone_decides={'yes' if yes else 'no'} control_flat={out['flat']}")
    return 0 if yes else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
