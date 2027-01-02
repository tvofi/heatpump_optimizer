"""What a plan may still book in the steps that are over, or partly over, when it lands (#5065).

A solve plans from the start of the running step and can take minutes: until it lands, the plan in force runs.
A leg booked in a step that is over by then is never run, and the next plan books it in its own first step again.
So each leg is held, in the part of a step that is over, to what the plan in force runs there; the part that is
left is open at full power. The grid and the plan's start do not move, so an answer that lands early still covers now.

The solve plans the mean of a step.

- :func:`space_caps` and :func:`hot_water_top` bound that mean.
- :func:`hot_water_off` closes a step that is over with no charge in it.
- :func:`landed` turns the mean of the step the plan lands in into the level for what is left of it.

Where the solve takes seconds no step is held. The plan is then what it is without this module.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Any

import numpy as np

from .dhw_charges import run_levels, with_placement_ban
from .plan_step import PLAN_STEP, plan_step_index, plan_step_start
from .thermal_model import planned_draw_runs

#: The rows of ``SolveLimits.held_kw``: what the plan in force runs, kW, and the share of the step it runs it for.
_SPACE, _DHW, _OVER = range(3)


def steps_over(now: datetime, lead_s: float) -> np.ndarray:
    """The share of each step, from the one ``now`` is in, that is over when a plan asked for at ``now`` lands ``lead_s`` later."""
    if lead_s <= 0.0:
        return np.zeros(0)
    gone = (now.timestamp() - plan_step_start(now).timestamp() + lead_s) / PLAN_STEP.total_seconds()
    over: np.ndarray = np.minimum(gone - np.arange(np.ceil(gone)), 1.0)
    return over


def held_kw(limits: Any, in_force: Any, start: datetime, over: np.ndarray, level_kw: float | None = None) -> np.ndarray | None:
    """What ``in_force`` runs in the steps from ``start`` that are ``over``, kW: a row of heating, one of hot water, and ``over``.

    Whether a leg runs is the plan's own decision, read by the rule the pump control serves it by
    (``planned_draw_runs`` with the plan's floor): a fuse or a power limit makes a running leg small, not idle.
    Heating that runs counts at ``level_kw`` at least, the draw the pump holds whatever it is asked (``power_loop``): what the
    plan asks is not what runs then. Zero where a leg does not run. A step the user forces a leg on in is not held: the pin runs it. ``None`` with no step held.
    """
    if not over.size:
        return None
    held = np.vstack([np.zeros((2, over.size)), over])
    for k in range(over.size):
        if (i := plan_step_index(in_force, start + k * PLAN_STEP)) is not None:
            for leg, series in enumerate((in_force.power_schedule, in_force.dhw_power_schedule)):
                kw = series[i] if i < len(series or ()) else 0.0
                least = (level_kw or 0.0) if leg == _SPACE else 0.0
                held[leg, k] = max(kw, least) if planned_draw_runs(kw, modulation_floor=in_force.duty_floor_kw) else 0.0
    for leg, pins in enumerate((limits.space_pins, limits.dhw_pins)):
        if pins is not None:
            on = np.asarray(pins, dtype=float)[:over.size] >= 0.5
            held[leg, :on.size][on] = np.inf
    return held


def held_record(record: Any, in_force: Any, now: datetime, lead_s: float) -> Any:
    """``record`` held to the plan ``in_force`` in the steps that are over when it lands; itself where none is.

    The level of ``record.band`` is the run's in hand, so it stands only where that run reaches the landing. Where the plan
    in force stops heating or charges hot water before, the solve is the house's own."""
    inputs, over = record.inputs, steps_over(now, lead_s)
    held = held_kw(inputs.limits, in_force, plan_step_start(now), over, record.band.held_kw)
    if held is None:
        return record
    if record.band.held_kw is not None and not np.all((held[_SPACE] > 0.0) & (held[_DHW] <= 0.0)):
        return held_record(replace(record, band=replace(record.band, held_kw=None)), in_force, now, lead_s)
    return replace(record, inputs=replace(inputs, limits=replace(inputs.limits, held_kw=held)))


def _top(held: np.ndarray, leg: int, n_steps: int, full_kw: float, least_kw: float | np.ndarray, after: float) -> np.ndarray:
    """The most ``leg`` may be planned at per step, kW: what is ``held`` for the share over and ``full_kw`` for the
    rest, and ``after`` past the held steps. A step with something left is open to ``least_kw``, the lowest level
    planned: a ceiling under it would close the step, and stop a pump that runs."""
    mean = np.minimum(held[leg], full_kw) * held[_OVER] + full_kw * (1.0 - held[_OVER])
    mean = np.where(held[_OVER] < 1.0, np.maximum(mean, np.minimum(least_kw, full_kw)), mean)
    top: np.ndarray = np.r_[mean, np.full(n_steps, after)][:n_steps]
    return top


def space_caps(caps: np.ndarray | None, held: np.ndarray | None, n_steps: int, params: Any) -> np.ndarray | None:
    """The ceiling on space heating, kW, ``caps`` lowered to what is ``held``, on the pump of ``params``."""
    if held is None:
        return caps
    top = _top(held, _SPACE, n_steps, params.max_electrical_power, params.min_electrical_power, params.max_electrical_power)
    return top if caps is None else np.minimum(caps, top)


def hot_water_off(off_steps: Any, held: np.ndarray | None, n_steps: int) -> Any:
    """The steps hot water may not use: ``off_steps``, and the ``held`` ones that are over with no charge running in them."""
    if held is None:
        return off_steps
    idle = (held[_DHW] <= 0.0) & (held[_OVER] >= 1.0)
    return with_placement_ban(None if off_steps is None else with_placement_ban(None, off_steps, n_steps), idle, n_steps)


def hot_water_top(held: np.ndarray | None, n_steps: int, run_kw: float, least_kw: float) -> np.ndarray | None:
    """The most hot water may be planned at per step, kW, by a charge that runs at ``run_kw`` and never under
    ``least_kw``; infinite after the held steps.

    A share beside heating in a step that is over is no room for a whole charge. Nor is a step open to ``least_kw``
    where heating runs: that keeps the pump on, and a charge credited with more than what is left of the step leaves the
    tank cold in the next one. ``None`` with no step held.
    """
    return None if held is None else _top(held, _DHW, n_steps, run_kw, np.where(held[_SPACE] > 0.0, 0.0, least_kw), np.inf)


def landed(result: Any, limits: Any, optimizer: Any) -> Any:
    """``result`` with each leg booked in the step it lands in raised to the level for what is left of that step, kW.

    The solve booked the step's mean: what ran in the part that is over, and this level in the rest. A leg is never
    lowered under the mean it was booked at, which would stop a pump that runs. It stays at that mean where the rest
    cannot carry it at the leg's own run level: the step was opened to the lowest level. Only heating gives way, to
    hot water under the step's ceiling, and is off where the room left is under the plan's floor. On a level heating keeps
    the mean: a pump asked for more to make up a part of a step stays there for the rest of its run. ``result`` itself
    where no step is partly over.
    """
    held = limits.held_kw
    if held is None or held[_OVER, -1] >= 1.0 or len(result.power_schedule) < held.shape[1]:
        return result
    params = optimizer.model.params
    k, over, room = held.shape[1] - 1, held[_OVER, -1], params.max_electrical_power
    full = {_DHW: run_levels(room, params.min_electrical_power, False, None, None)[0], _SPACE: room}
    if limits.power_caps_extra is not None:
        room = min(room, float(limits.power_caps_extra[k]))
    legs = {_DHW: list(result.dhw_power_schedule), _SPACE: list(result.power_schedule)}
    for leg, series in legs.items():
        if series and planned_draw_runs(series[k]) and np.isfinite(held[leg, k]):
            stays = leg == _SPACE and params.band_low_kw is not None
            level = series[k] if stays else (series[k] - held[leg, k] * over) / (1.0 - over)
            series[k] = max(series[k], min(level, room)) if round(level - full[leg], 6) <= 0.0 else series[k]
            if leg == _SPACE:
                beside = float(min(series[k], room))
                series[k] = beside if planned_draw_runs(beside, modulation_floor=result.duty_floor_kw) else 0.0
        room -= series[k] if series else 0.0
    return replace(result, power_schedule=legs[_SPACE], dhw_power_schedule=legs[_DHW])
