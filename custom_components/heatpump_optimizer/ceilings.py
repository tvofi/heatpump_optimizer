"""The ceilings on the pump: one fold of everything that sets one, and when a limit no level fits under gives way."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from . import quiet_windows, runs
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
    floors: np.ndarray, tank_floors: Callable[[], np.ndarray],
) -> SolveLimits:
    """``limits`` with its ceilings those of ``relief`` from :data:`GIVES_WAY_AHEAD` before the stopped house or its tank leaves the floor; itself without one.

    ``floors`` are the comfort floors and ``tank_floors`` the store's, both the solve's own. What the pump's mode
    or a person's block keeps from its heat is not asked: no ceiling warms what may not be heated.
    """
    relief = limits.relief
    if relief is None:
        return limits
    off, dt, params = np.zeros(len(step_hours)), optimizer.config.dt_hours, optimizer.model.params
    short = np.zeros(len(step_hours), dtype=bool)
    if relief.rooms and not limits.space_blocked:
        rows = optimizer.model.simulate_trajectory_batch(state, off[None], weather, dt_hours=dt, step_hours=step_hours)
        if params.nzone_active:
            heated = np.array([group.emitter_share > 0.0 for group in params.zone_groups])
            short = (rows["zone_air"][0][heated, 1:] < floors[heated]).any(axis=0)
        else:
            short = (np.minimum(rows["upper"], rows["lower"]) if params.two_floors else rows["room"])[0][1:] < floors
    if relief.tank and params.dhw_enabled and not limits.dhw_blocked:
        tank = optimizer.model.simulate_trajectory_with_dhw(state, off, off, weather, step_hours=step_hours, dt_hours=dt).dhw
        short = short | (tank[1:] < tank_floors())
    last = max(0, (int(np.argmax(short)) if short.any() else len(off)) - runs.steps_at_least(GIVES_WAY_AHEAD, dt))
    assert limits.power_caps_extra is not None and limits.power_caps_reasons is not None
    assert relief.caps is not None and relief.reasons is not None
    return replace(limits, power_caps_extra=np.concatenate([limits.power_caps_extra[:last], relief.caps[last:]]),
                   power_caps_reasons=np.concatenate([limits.power_caps_reasons[:last], relief.reasons[last:]]),
                   gives_way_step=last if last < len(off) else None)
