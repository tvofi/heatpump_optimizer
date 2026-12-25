#!/usr/bin/env python3
"""Cycle intervals a held switch write overlaps, against those the learners' freeze takes, over one day.

Drives the tree's own ``hold_supply``, ``cycle_pass`` and ``freeze_reason``; run from the root of the tree to be read:

  PYTHONPATH=tests/hastub:tests python3 <path to this file>

Each hold lasts 8 minutes and starts at minute 17 of the day, then at even distances. A tree is right when the two
numbers of a row agree; the row with no hold is the null control.
"""
import asyncio
from datetime import timedelta

from harness import FakeState
from plants import _SA_T0, _sh_inputs, _sh_none

from heatpump_optimizer import pump_arbiter, pump_signals, supply_hold

HOLD_MIN = 8


def day(step: int, starts: range | tuple) -> tuple[int, int]:
    """(intervals overlapped, intervals frozen) with a cycle every ``step`` minutes."""
    held, base = pump_arbiter.ArbiterState(), _sh_inputs(0, state="on")()
    inp = pump_arbiter.ArbiterInputs(**{**vars(base), "config": {**base.config, "optimization_interval": step}})
    real, minutes, overlapped, frozen = supply_hold.dt_util.now, set(), 0, 0
    try:
        for minute in range(1441):
            at = _SA_T0 + timedelta(minutes=minute)
            supply_hold.dt_util.now = lambda at=at: at
            if minute and minute % step == 0:
                asyncio.run(supply_hold.cycle_pass(None, held, inp, pump_signals.PumpSignals()))
                frozen += supply_hold.freeze_reason(held) is not None
                overlapped += any(minute - step <= m < minute for m in minutes)
            for start in starts:
                if start <= minute <= start + HOLD_MIN:
                    on_since = _SA_T0 + timedelta(minutes=start + HOLD_MIN) - supply_hold.MIN_RUN
                    inp.hass.states.set("switch.hp", FakeState("on", last_updated=on_since))
                    supply_hold.hold_supply(held, lambda: inp, _sh_none, False, at)
                    if held.supply_held:
                        minutes.add(minute)
    finally:
        supply_hold.dt_util.now = real
    return overlapped, frozen


for step in (30, 60):
    for every in (0, 720, 360, 180, 120, 90):
        starts = range(17, 1430, every) if every else ()
        print(f"cycle {step} min, {len(starts):2d} holds: overlapped {day(step, starts)[0]:2d}, "
              f"frozen {day(step, starts)[1]:2d} of {1440 // step}")
