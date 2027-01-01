"""What a plan may still book in the steps that are over, or partly over, when it lands (#5065).

A solve plans from the start of the running step and can take minutes: until it lands, the plan in force runs.
A leg booked in a step that is over by then is never run, and the next plan books it in its own first step again.
So each leg is held, in the part of a step that is over, to what the plan in force runs there; the part that is
left is open at full power. The grid and the plan's start do not move, so an answer that lands early still covers now.

The solve plans the mean of a step: :func:`space_caps` and :func:`hot_water_top` bound it, :func:`hot_water_off`
closes a step that is over with no charge in it, and :func:`landed` turns the mean of the step the plan lands in into
the level for what is left of it. Where the solve takes seconds no step is held, and the plan is what it is without
this module.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Any

import numpy as np

from .dhw_charges import with_placement_ban
from .plan_step import PLAN_STEP, plan_step_index, plan_step_start
from .thermal_model import planned_draw_runs

#: The rows of ``SolveLimits.held_kw``: what the plan in force runs, kW, and the share of the step it runs it for.
_SPACE, _DHW, _OVER = range(3)


def steps_over(now: datetime, lead_s: float) -> np.ndarray:
    """The share of each step, from the one ``now`` is in, that is over when a plan asked for at ``now`` lands ``lead_s`` later."""
    if lead_s <= 0.0:
        return np.zeros(0)
    gone = (now.timestamp() - plan_step_start(now).timestamp() + lead_s) / PLAN_STEP.total_seconds()
    return np.minimum(gone - np.arange(np.ceil(gone)), 1.0)


def held_kw(limits: Any, in_force: Any, start: datetime, over: np.ndarray) -> np.ndarray | None:
    """What ``in_force`` runs in the steps from ``start`` that are ``over``, kW: a row of heating, one of hot water, and ``over``.

    Whether a leg runs is the plan's own decision, read by the rule the pump control serves it by
    (``planned_draw_runs`` with the plan's floor): a fuse or a power limit makes a running leg small, not idle.
    Zero where it does not run. A step the user forces a leg on in is not held: the pin runs it. ``None`` with no step held.
    """
    if not over.size:
        return None
    held = np.vstack([np.zeros((2, over.size)), over])
    for k in range(over.size):
        if (i := plan_step_index(in_force, start + k * PLAN_STEP)) is not None:
            for leg, series in enumerate((in_force.power_schedule, in_force.dhw_power_schedule)):
                kw = series[i] if i < len(series or ()) else 0.0
                held[leg, k] = kw if planned_draw_runs(kw, modulation_floor=in_force.duty_floor_kw) else 0.0
    for leg, pins in enumerate((limits.space_pins, limits.dhw_pins)):
        if pins is not None:
            on = np.asarray(pins, dtype=float)[:over.size] >= 0.5
            held[leg, :on.size][on] = np.inf
    return held


def held_record(record: Any, in_force: Any, now: datetime, lead_s: float) -> Any:
    """``record`` held to the plan ``in_force`` in the steps that are over when it lands; itself where none is."""
    inputs = record.inputs
    held = held_kw(inputs.limits, in_force, plan_step_start(now), steps_over(now, lead_s))
    return record if held is None else replace(record, inputs=replace(inputs, limits=replace(inputs.limits, held_kw=held)))


def _top(held: np.ndarray, leg: int, n_steps: int, full_kw: float, after: float) -> np.ndarray:
    """The most ``leg`` may be planned at per step, kW: what is ``held`` for the share over and ``full_kw`` for the
    rest, and ``after`` past the held steps."""
    mean = np.minimum(held[leg], full_kw) * held[_OVER] + full_kw * (1.0 - held[_OVER])
    return np.r_[mean, np.full(n_steps, after)][:n_steps]


def space_caps(caps: np.ndarray | None, held: np.ndarray | None, n_steps: int, p_max: float) -> np.ndarray | None:
    """The ceiling on space heating, kW, ``caps`` lowered to what is ``held``."""
    if held is None:
        return caps
    top = _top(held, _SPACE, n_steps, p_max, p_max)
    return top if caps is None else np.minimum(caps, top)


def hot_water_off(off_steps: Any, held: np.ndarray | None, n_steps: int) -> Any:
    """The steps hot water may not use: ``off_steps``, and the ``held`` ones that are over with no charge running in them."""
    if held is None:
        return off_steps
    idle = (held[_DHW] <= 0.0) & (held[_OVER] >= 1.0)
    return with_placement_ban(None if off_steps is None else with_placement_ban(None, off_steps, n_steps), idle, n_steps)


def hot_water_top(held: np.ndarray | None, n_steps: int, run_kw: float) -> np.ndarray | None:
    """The most hot water may be planned at per step, kW, by a charge that runs at ``run_kw``; infinite after the held steps.

    A share beside heating in a step that is over is no room for a whole charge. ``None`` with no step held.
    """
    return None if held is None else _top(held, _DHW, n_steps, run_kw, np.inf)


def landed(result: Any, limits: Any, optimizer: Any) -> Any:
    """``result`` with each leg of the step it lands in at the level for what is left of that step, kW.

    The solve booked the step's mean: what ran in the part that is over, and this level in the rest. Hot water
    comes first under the step's ceiling. ``result`` itself where no step is partly over.
    """
    held = limits.held_kw
    if held is None or held[_OVER, -1] >= 1.0 or len(result.power_schedule) < held.shape[1]:
        return result
    k, over, p_max = held.shape[1] - 1, held[_OVER, -1], optimizer.model.params.max_electrical_power
    room = p_max if limits.power_caps_extra is None else min(p_max, float(limits.power_caps_extra[k]))
    legs = [list(result.power_schedule), list(result.dhw_power_schedule)]
    for leg in (_DHW, _SPACE):
        if legs[leg] and np.isfinite(held[leg, k]):
            legs[leg][k] = float(np.clip((legs[leg][k] - held[leg, k] * over) / (1.0 - over), 0.0, max(room, 0.0)))
        room -= legs[leg][k] if legs[leg] else 0.0
    return replace(result, power_schedule=legs[_SPACE], dhw_power_schedule=legs[_DHW])
