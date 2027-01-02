"""The ceilings on the pump: one fold of everything that sets one, and when a limit no level fits under gives way."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import numpy as np

from . import quiet_windows, runs
from .dhw_schedule import hour_in_windows
from .entry_config import EntryConfig
from .inputs import StateLookupHass, entry_reader
from .payload import REASON_IDLE_FUSE, REASON_IDLE_POWER_LIMIT

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, SolveLimits
    from .solve_record import SolveReadings
    from .thermal_model import ThermalParameters, ThermalState, WeatherSeries


def fold(
    r: SolveReadings, config: OptimizationConfig, params: ThermalParameters, start: datetime, n_steps: int,
    overrides: Mapping[str, Any], outside_kw: float | None,
) -> quiet_windows.QuietCompose:
    """Every ceiling on the pump and what set each step's: the fuse and the learned capacity, another automation's limit, an ask's, the silent hours."""
    caps, reasons, entry = r.caps, r.cap_reasons, EntryConfig.from_mapping(r.config_raw)
    if outside_kw is not None:  # for as long as this plan may stay in force
        outside = np.full(n_steps, params.max_electrical_power)
        life_h = max(3 * entry.optimization_interval, 90.0) / 60.0 + max(0.0, r.taken_at.timestamp() - start.timestamp()) / 3600.0
        outside[:int(np.ceil(round(life_h / config.dt_hours, 6)))] = outside_kw
        caps, reasons = quiet_windows.tighten_caps(caps, reasons, outside, REASON_IDLE_POWER_LIMIT)
    if "power_cap_kw" in overrides:
        caps, reasons = quiet_windows.tighten_caps(caps, reasons, np.full(n_steps, float(overrides["power_cap_kw"])), REASON_IDLE_FUSE)
    return quiet_windows.compose_with_silent(
        caps, quiet_windows.overridden_config(r.config_raw, overrides), r.quiet_states.get,
        start, n_steps, config.dt_hours, params.max_electrical_power,
        optimizer_active=r.optimizer_active, cap_reasons=reasons,
        reader=entry_reader(StateLookupHass(r.quiet_states.get), entry, now=lambda: r.taken_at),
    )


def relieved(
    optimizer: Any, limits: SolveLimits, state: ThermalState, weather: WeatherSeries, step_hours: np.ndarray, floors: np.ndarray,
) -> SolveLimits:
    """``limits`` with its ceilings those of ``relief`` from two hours before the stopped house or its tank leaves the floor; itself without one.

    A channel the pump's mode cannot serve is not asked: no ceiling warms what it does not heat.
    """
    if limits.relief is None:
        return limits
    off, dt, params = np.zeros(len(step_hours)), optimizer.config.dt_hours, optimizer.model.params
    rows = optimizer.model.simulate_trajectory_batch(state, off[None], weather, dt_hours=dt, step_hours=step_hours)
    if limits.space_blocked:
        short = np.zeros(len(step_hours), dtype=bool)
    elif params.nzone_active:
        heated = np.array([group.emitter_share > 0.0 for group in params.zone_groups])
        short = (rows["zone_air"][0][heated, 1:] < floors[heated]).any(axis=0)
    else:
        short = (np.minimum(rows["upper"], rows["lower"]) if params.two_floors else rows["room"])[0][1:] < floors
    if params.dhw_enabled and not limits.dhw_blocked:
        tank = optimizer.model.simulate_trajectory_with_dhw(state, off, off, weather, step_hours=step_hours, dt_hours=dt).dhw
        short = short | (tank[1:] < [params.dhw_store.store_temp_for_tap(
            params.dhw_min_temp if hour_in_windows(float(h), params.dhw_windows) else params.dhw_idle_min_temp) for h in step_hours])
    last = max(0, (int(np.argmax(short)) if short.any() else len(off)) - runs.steps_at_least(timedelta(hours=2), dt))
    assert limits.power_caps_extra is not None and limits.power_caps_reasons is not None
    caps, why = (np.concatenate([held[:last], lifted[last:]]) for held, lifted in zip(
        (limits.power_caps_extra, limits.power_caps_reasons), limits.relief))
    return replace(limits, power_caps_extra=caps, power_caps_reasons=why)
