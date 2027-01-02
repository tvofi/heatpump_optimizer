"""The ceilings on the pump: one fold of everything that sets one, and when a limit no level fits under gives way."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from . import quiet_windows, runs
from .dhw_schedule import effective_windows, window_floors
from .const import DEFAULT_HEAT_PUMP_MIN_POWER
from .payload import REASON_IDLE_FUSE, REASON_IDLE_POWER_LIMIT

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, SolveLimits
    from .solve_record import SolveReadings
    from .thermal_model import ThermalParameters, ThermalState, WeatherSeries

#: How long before the stopped house or its tank would leave its floor the pump starts again. One hour left a
#: one-zone house 1.5 K h under it over two winter days, two hours none (design/r13-caps-and-floors, cf_loop.py).
GIVES_WAY_AHEAD = timedelta(hours=2)
#: Two levels closer than this are one, kW.
LEVEL_SLACK_KW = 1e-9


class Relief(NamedTuple):
    """The ceilings where a limit under the pump's lowest level gives way to that level, and whether the rooms and the tank may ask it (no person's own block on them)."""

    caps: np.ndarray | None
    reasons: np.ndarray | None
    rooms: bool
    tank: bool


def lowest_kw(params: ThermalParameters) -> float:
    """The pump's own lowest level, kW; a stated 0 is no level, and the default one counts."""
    return params.min_electrical_power or DEFAULT_HEAT_PUMP_MIN_POWER


class FuseRoom(NamedTuple):
    """What the main fuse leaves the pump in this cycle, kW (``None``: no fuse guard), beside the pump's own lowest level.

    A boost, the Comfort mode and an experiment draw what a person or the code chose, not what a plan was bounded
    to, so each is held to this. Under the lowest level no draw fits: what was asked waits, and runs when there is room.
    """

    left_kw: float | None = None
    lowest_kw: float = 0.0

    @property
    def full(self) -> bool:
        return self.left_kw is not None and self.left_kw < self.lowest_kw - LEVEL_SLACK_KW

    def held(self, kw: float) -> float:
        return kw if self.left_kw is None else min(kw, self.left_kw)


def fuse_room(left_kw: np.ndarray | None, params: ThermalParameters) -> FuseRoom:
    """The room in this cycle, from what the fuse leaves per step (``solve_record.fuse_caps``)."""
    return FuseRoom(None if left_kw is None else float(left_kw[0]), lowest_kw(params))


def fold(
    r: SolveReadings, config: OptimizationConfig, params: ThermalParameters, start: datetime, n_steps: int,
    overrides: Mapping[str, Any], outside_kw: float | None,
) -> quiet_windows.QuietCompose:
    """Every ceiling on the pump and what set each step's: the fuse and the learned capacity, another automation's limit, an ask's, the silent hours."""
    caps, reasons = r.caps, r.cap_reasons
    if outside_kw is not None:  # for as long as a plan asked at ``taken_at`` may stay in force
        outside = np.full(n_steps, params.max_electrical_power)
        life_h = r.plan_life_min / 60.0 + max(0.0, r.taken_at.timestamp() - start.timestamp()) / 3600.0
        outside[:runs.steps_at_least(timedelta(hours=life_h), config.dt_hours)] = outside_kw
        caps, reasons = quiet_windows.tighten_caps(caps, reasons, outside, REASON_IDLE_POWER_LIMIT)
    if "power_cap_kw" in overrides:
        caps, reasons = quiet_windows.tighten_caps(caps, reasons, np.full(n_steps, float(overrides["power_cap_kw"])), REASON_IDLE_FUSE)
    return quiet_windows.compose_with_silent(
        caps, quiet_windows.overridden_config(r.config_raw, overrides), r.quiet_states.get,
        start, n_steps, config.dt_hours, params.max_electrical_power,
        optimizer_active=r.optimizer_active, cap_reasons=reasons, measure=lambda: r.silent_ceiling_kw,
    )


def relieved(
    optimizer: Any, limits: SolveLimits, state: ThermalState, weather: WeatherSeries, step_hours: np.ndarray,
    floors: np.ndarray, step_weekdays: np.ndarray | None, holiday_flags: np.ndarray | None,
) -> SolveLimits:
    """``limits`` with its ceilings those of ``relief`` from :data:`GIVES_WAY_AHEAD` before the stopped house or its tank leaves the floor; itself without one.

    ``floors`` are the solve's own comfort floors. What the pump's mode or a person's block keeps from its heat is
    not asked: no ceiling warms what may not be heated.
    """
    relief, dt, params = limits.relief, optimizer.config.dt_hours, optimizer.model.params
    if relief is None:
        return limits
    short, off = np.zeros(len(step_hours), dtype=bool), np.zeros(len(step_hours))
    if relief.rooms and not limits.space_blocked:
        short = short | _rooms_short(params, optimizer.model.simulate_trajectory_batch(
            state, off[None], weather, dt_hours=dt, step_hours=step_hours), floors)
    if relief.tank and params.dhw_enabled and not limits.dhw_blocked:
        tank = optimizer.model.simulate_trajectory_with_dhw(state, off, off, weather, step_hours=step_hours, dt_hours=dt).dhw
        windows, _learned = effective_windows(params)
        short = short | (tank[1:] < window_floors(params, windows, step_hours, step_weekdays, dt, holiday_flags)[2])
    if not short.any():
        return limits
    last = max(0, int(np.argmax(short)) - runs.steps_at_least(GIVES_WAY_AHEAD, dt))
    held, lifted = np.asarray(limits.power_caps_extra), np.asarray(relief.caps)
    gives = np.flatnonzero((lifted[last:] > held[last:]) & (lifted[last:] >= lowest_kw(params) - LEVEL_SLACK_KW))  # not under a full fuse
    return replace(
        limits, gives_way_step=last + int(gives[0]) if gives.size else None, power_caps_extra=np.concatenate([held[:last], lifted[last:]]),
        power_caps_reasons=np.concatenate([np.asarray(limits.power_caps_reasons)[:last], np.asarray(relief.reasons)[last:]]))


def _rooms_short(params: ThermalParameters, rows: Mapping[str, np.ndarray], floors: np.ndarray) -> np.ndarray:
    """Where the first of ``rows``' trajectories has a heated zone under its floor, per step."""
    if params.nzone_active:
        heated = np.array([group.emitter_share > 0.0 for group in params.zone_groups])
        return np.asarray((rows["zone_air"][0][heated, 1:] < floors[heated]).any(axis=0))
    air = np.minimum(rows["upper"], rows["lower"]) if params.two_floors else rows["room"]
    return np.asarray(air[0][1:] < floors)
