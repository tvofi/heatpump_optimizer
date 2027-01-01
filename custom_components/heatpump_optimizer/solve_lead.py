"""What a plan may still book in the steps that are over when it lands (#5065).

A solve plans from the start of the running step and can take minutes: until it lands, the plan in force runs.
A leg booked in a step that is over by then is never run, and the next plan books it in its own first step again.
So each leg is held, in those steps, to what the plan in force runs there: what is booked can only be what
happens. The grid and the plan's start do not move, so an answer that lands early still covers now.

Both legs by one rule: heating through :func:`space_caps`, hot water through :func:`hot_water_off` where it does
not run and :func:`hot_water_top` where it does. Where the solve takes seconds no step is held, and the plan is what it is without this module.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

import numpy as np

from .dhw_charges import with_placement_ban
from .plan_step import PLAN_STEP, plan_step_index, plan_step_start
from .thermal_model import planned_draw_runs

#: A step with less than this left when the plan lands is over for it. Waiting for the next step delays a leg by
#: what is left of this one, and booking it here loses what has gone: half is where the two are equal.
_LEAST_LEFT = PLAN_STEP / 2


def steps_over(now: datetime, lead_s: float) -> int:
    """How many steps, from the one ``now`` is in, are over when a plan asked for at ``now`` lands ``lead_s`` later."""
    if lead_s <= 0.0:
        return 0
    into = timedelta(seconds=now.timestamp() - plan_step_start(now).timestamp() + lead_s)
    return max(0, -((PLAN_STEP - _LEAST_LEFT - into) // PLAN_STEP))


def held_kw(limits: Any, in_force: Any, start: datetime, steps: int) -> np.ndarray | None:
    """What ``in_force`` runs in the first ``steps`` from ``start``, kW: a row of heating and one of hot water.

    Whether a leg runs is the plan's own decision, read by the rule the pump control serves it by
    (``planned_draw_runs`` with the plan's floor): a fuse or a power limit makes a running leg small, not idle.
    Zero where it does not run. A step the user forces a leg on in is not held: the pin runs it. ``None`` with no step held.
    """
    if steps <= 0:
        return None
    held = np.zeros((2, steps))
    for k in range(steps):
        if (i := plan_step_index(in_force, start + k * PLAN_STEP)) is not None:
            for leg, series in enumerate((in_force.power_schedule, in_force.dhw_power_schedule)):
                kw = series[i] if i < len(series or ()) else 0.0
                held[leg, k] = kw if planned_draw_runs(kw, modulation_floor=in_force.duty_floor_kw) else 0.0
    for leg, pins in enumerate((limits.space_pins, limits.dhw_pins)):
        if pins is not None:
            on = np.asarray(pins, dtype=float)[:steps] >= 0.5
            held[leg, :on.size][on] = np.inf
    return held


def held_record(record: Any, in_force: Any, now: datetime, lead_s: float) -> Any:
    """``record`` held to the plan ``in_force`` in the steps that are over when it lands; itself where none is."""
    inputs = record.inputs
    held = held_kw(inputs.limits, in_force, plan_step_start(now), steps_over(now, lead_s))
    return record if held is None else replace(record, inputs=replace(inputs, limits=replace(inputs.limits, held_kw=held)))


def space_caps(caps: np.ndarray | None, held: np.ndarray | None, n_steps: int, p_max: float) -> np.ndarray | None:
    """The ceiling on space heating, kW, ``caps`` lowered to what is ``held``."""
    if held is None:
        return caps
    top = np.full(n_steps, p_max)
    top[:held.shape[1]] = np.minimum(held[0], p_max)[:n_steps]
    return top if caps is None else np.minimum(caps, top)


def hot_water_off(off_steps: Any, held: np.ndarray | None, n_steps: int) -> Any:
    """The steps hot water may not use: ``off_steps``, and the ``held`` ones in which no charge is running."""
    if held is None:
        return off_steps
    return with_placement_ban(None if off_steps is None else with_placement_ban(None, off_steps, n_steps), held[1] <= 0.0, n_steps)


def hot_water_top(held: np.ndarray | None, n_steps: int) -> np.ndarray | None:
    """The most hot water may be planned at per step, kW: what is ``held``, and no limit after it. ``None`` with no step held.

    A step that is over carries on what runs there: a share beside heating is no room for a whole charge.
    """
    return None if held is None else np.r_[held[1], np.full(n_steps, np.inf)][:n_steps]
