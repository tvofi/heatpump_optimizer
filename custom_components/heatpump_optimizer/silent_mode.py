"""The pump's own silent or night mode, as a ceiling on the plan (#1067).

Many inverter pumps carry a scheduled silent mode that caps the compressor for
part of the night. The schedule lives in the pump's own controller, and a Tuya
or Modbus surface usually exposes only whether the cap is on right now (the
capacity-limited flag slot, which keeps the learners off those intervals). That
flag says nothing about the next twenty-four hours, so the plan kept promising
full power in hours the pump will refuse it, and bought the cheap night quarters
it could not use.

This module answers the forecast half. The user writes the pump's schedule once,
in the hot-water window grammar (``22:00-06:00``, day selectors allowed), with
the fraction of nameplate the pump keeps inside it. :func:`caps` turns that into
a per-step electrical ceiling. :func:`compose` folds it into whatever ceiling the
solve already carries, by elementwise minimum, so it rides the one
``power_caps_extra`` channel the fuse guard and the capacity envelope already
use. It never adds a second one.

Three properties are the contract, and ``tests/features.py`` pins each:

* **Inert when unset.** A fraction of 1.0, no window, an unreadable stored spec,
  or a horizon that meets no window returns ``None``. ``None`` and a
  full-nameplate array are not the same thing to the solver: ``None`` keeps its
  uncapped path, so an install that sets nothing plans bit for bit as before.
* **Floored.** The ceiling is never below ``CAPACITY_FLOOR_FRACTION`` of
  nameplate, the capacity envelope's floor, so a derate can trim the plan but
  never starve the house on the cold night it matters most.
* **The solver's clock.** Steps are walked in UTC and read in the start's own
  zone, through ``drift.utc_step_starts``, so a window caps the real
  hours on a DST night and lines up with the step hours the solve itself uses.

Kept free of Home Assistant imports so it can be unit-tested directly, like
``dhw_schedule`` and ``flow_lift``.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import Any

import numpy as np

from .const import (
    CAPACITY_FLOOR_FRACTION,
)
from .dhw_schedule import (
    DHWWindowError,
    Window,
    hour_in_windows,
    parse_weekly_windows,
    parse_windows,
    windows_for_day,
)
from .entry_config import EntryConfig
from .thermal_model import declared_modulation, levels_clamped
from .drift import utc_step_starts


def caps(
    start_time: datetime,
    n_steps: int,
    dt_hours: float,
    windows: list[Window],
    fraction: float,
    p_max: float,
    weekly: list[list[Window]] | None = None,
) -> np.ndarray | None:
    """Per-step electrical ceiling in kW, or None when it caps nothing.

    ``windows`` is the every-day view (``parse_windows``); ``weekly`` the
    per-day view (``parse_weekly_windows``), consulted by each step's own
    weekday when the spec names days. Inside a window the ceiling is
    ``max(fraction, CAPACITY_FLOOR_FRACTION) * p_max``; outside it, nameplate.
    """
    # An early-out before the step walk: a fraction of 1.0, a zero nameplate or
    # an empty horizon would cap nothing anyway; a negative horizon would raise.
    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:
        return None
    if not windows and weekly is None:
        return None
    cap = ceiling_kw(fraction, p_max)
    out = np.full(n_steps, float(p_max), dtype=float)
    for i, step in enumerate(utc_step_starts(start_time, n_steps, timedelta(hours=dt_hours))):
        day = windows_for_day(weekly, step.weekday(), windows)
        if hour_in_windows(step.hour + step.minute / 60.0, day):
            out[i] = cap
    return out if bool(np.any(out < p_max)) else None


def held_fraction(fraction: float) -> float:
    """The share of nameplate a silent window runs at: the stored ``fraction``,
    never under ``CAPACITY_FLOOR_FRACTION``."""
    return max(float(fraction), CAPACITY_FLOOR_FRACTION)


def ceiling_kw(fraction: float, p_max: float) -> float:
    """The electrical ceiling inside a silent window, in kW: the
    :func:`held_fraction` of nameplate ``p_max``."""
    return held_fraction(fraction) * float(p_max)


def level_floor_kw(config: Mapping[str, Any]) -> float:
    """The lowest ceiling the pump still runs under, kW: an on/off pump's minimum power, 0 on one that modulates."""
    # Float noise is no refusal.
    return EntryConfig.from_mapping(config).heat_pump_min_power - 1e-9 if levels_clamped(config) else 0.0


def no_level_left(config: Mapping[str, Any]) -> bool:
    """Whether a kept schedule's ceiling (:func:`ceiling_kw`) is under a
    declared on/off compressor's minimum power: the pump has no level to run
    at, so every window step plans it off. A fraction of 1.0 caps nothing; an
    undeclared compressor is the install probe's to judge at run time."""
    cfg = EntryConfig.from_mapping(config)
    fraction = cfg.silent_mode_power_fraction
    return (bool(cfg.silent_mode_windows) and fraction is not None and fraction < 1.0
            and declared_modulation(config) is False  # float noise is no refusal:
            and ceiling_kw(fraction, cfg.heat_pump_max_power) < cfg.heat_pump_min_power - 1e-9)


def compose(
    caps_extra: np.ndarray | None,
    config: Mapping[str, Any],
    start_time: datetime,
    n_steps: int,
    dt_hours: float,
    p_max: float,
) -> np.ndarray | None:
    """``caps_extra`` tightened by the configured silent-mode ceiling.

    Returns ``caps_extra`` itself, the same object, when the silent mode caps
    nothing. A stored spec or fraction this version cannot read caps nothing
    rather than failing the solve: the options page refuses such a value, so
    one can only arrive from an older or hand-edited entry.
    """
    cfg = EntryConfig.from_mapping(config)
    spec, fraction = cfg.silent_mode_windows, cfg.silent_mode_power_fraction
    if fraction is None:
        return caps_extra
    try:
        windows = parse_windows(spec)
        weekly = parse_weekly_windows(spec)
    except (DHWWindowError, TypeError, ValueError):
        return caps_extra
    silent = caps(start_time, n_steps, dt_hours, windows, fraction, p_max, weekly)
    if silent is None:
        return caps_extra
    if caps_extra is None:
        return silent
    capped: np.ndarray = np.minimum(caps_extra, silent)
    return capped
