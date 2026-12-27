#!/usr/bin/env python3
"""Samples a real learner takes and refuses over a day with held switch writes, judged by each sample's own span.

Drives the tree's coordinator through the entry every version keeps, ``_async_learn_buffer_cooling``, after its own
``supply_hold.hold_supply`` and ``cycle_pass``. Run from the root of the tree to be read:

  PYTHONPATH=tests/hastub:tests python3 <path to this file>

A write is held for 8 minutes from minute 17 of the day, then at even distances. The tank cools quietly and is read
once a cycle. In the rows with missed readings the first reading after each hold is absent, so the next sample spans
two cycles. A sample is touched when a held minute falls between its two readings.

METRIC: "learned although touched" and "refused although clean". A tree is right when both are 0 in every row.
NULL CONTROLS: the rows with no hold, one of them with the same readings missed; every sample there must be learned.
``--perturb`` empties the freeze: every touched sample is then learned, which shows that the first number can move.
"""
import asyncio
import math
import sys
import time
from datetime import timedelta

from harness import FakeEntry, FakeHass, FakeState
from plants import _SA_T0, _sh_inputs, _sh_none

from heatpump_optimizer import learning_freeze, pump_arbiter, pump_signals, supply_hold
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

HOLD_MIN = 8
HOUSE = {"buffer_tank_volume": 500.0, "buffer_tank_temp_entity": "sensor.b", "heat_pump_power_entity": "sensor.p"}


def day(step: int, starts: tuple[int, ...], miss_after: tuple[int, ...]) -> dict[str, int]:
    """One day at a cycle of ``step`` minutes; the first reading after each minute of ``miss_after`` is absent."""
    coord = HeatPumpOptimizerCoordinator(
        FakeHass({"sensor.b": FakeState("45"), "sensor.p": FakeState("0")}), FakeEntry(data=dict(HOUSE)))
    held, base = pump_arbiter.state_for(coord), _sh_inputs(0, state="on")()
    inp = pump_arbiter.ArbiterInputs(**{**vars(base), "config": {**base.config, "optimization_interval": step}})
    missed = {(minute // step + 1) * step for minute in miss_after}
    clock = supply_hold.dt_util
    real, held_minutes, last = (clock.now, clock.utcnow), set(), None
    out = {"samples": 0, "touched": 0, "learned although touched": 0, "refused although clean": 0}
    rate = coord._buffer_cooling_rate
    try:
        for minute in range(1441):
            at = _SA_T0 + timedelta(minutes=minute)
            clock.now = clock.utcnow = lambda at=at: at
            if minute % step == 0:
                asyncio.run(supply_hold.cycle_pass(None, held, inp, pump_signals.PumpSignals()))
                if minute not in missed:
                    before = coord._buffer_cooling_samples
                    level = 20.0 + 35.0 * math.exp(-rate / 25.0 * minute / 60.0)
                    asyncio.run(coord._async_learn_buffer_cooling(level))
                    learned = coord._buffer_cooling_samples > before
                    if last is not None:
                        touched = any(last <= m < minute for m in held_minutes)
                        out["samples"] += 1
                        out["touched"] += touched
                        out["learned although touched"] += touched and learned
                        out["refused although clean"] += not touched and not learned
                    last = minute
            for start in starts:
                if start <= minute <= start + HOLD_MIN:
                    on_since = _SA_T0 + timedelta(minutes=start + HOLD_MIN) - supply_hold.MIN_RUN
                    inp.hass.states.set("switch.hp", FakeState("on", last_updated=on_since))
                    supply_hold.hold_supply(held, lambda: inp, _sh_none, False, at)
                    if held.supply_held:
                        held_minutes.add(minute)
    finally:
        clock.now, clock.utcnow = real
    return out


if __name__ == "__main__":
    if "--perturb" in sys.argv:
        learning_freeze.reason = lambda *args, **kwargs: None
    began = time.perf_counter()
    for step in (30, 60):
        for every in (0, 360, 180, 120, 90):
            grid = tuple(range(17, 1430, every or 180))
            for miss in (False, True):
                got = day(step, grid if every else (), grid if miss else ())
                name = f"cycle {step} min, {len(grid) if every else 0:2d} holds, {'reading missed' if miss else 'all readings  '}"
                print(name, *(f"{key} {value:2d}" for key, value in got.items()), sep=", ")
    print(f"{time.perf_counter() - began:.2f} s")
