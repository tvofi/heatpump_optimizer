"""The solver's arithmetic over zone groups: each group's own comfort figures.

A group may store its own day, night, lowest and highest temperature
(``zone_groups.ZoneGroupSpec``). ``own_figures`` states what those figures
decide in one solve, after the rules of a mode. A figure the group does not
store is not in its answer, so it follows the house, whatever writes the
house's figure later.

Pure: no Home Assistant import and no state. It imports neither the optimizer
nor the thermal model at runtime.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .comfort_floor import BAND_GAP_C
from .const import ECONOMY_ABSOLUTE_FLOOR

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig
    from .zone_groups import ZoneGroupSpec


@dataclass(frozen=True)
class ZoneComfort:
    """What a solve reads of one stored group's comfort, °C; None: the house's own."""

    group_id: str
    rooms: tuple[str, ...] = ()
    day_c: float | None = None
    night_c: float | None = None
    min_c: float | None = None
    max_c: float | None = None


def zone_comforts(groups: Iterable[ZoneGroupSpec]) -> tuple[ZoneComfort, ...]:
    """The comfort part of ``groups``, in their order."""
    return tuple(ZoneComfort(
        g.group_id, g.rooms, g.comfort_day_c, g.comfort_night_c, g.comfort_min_c, g.comfort_max_c,
    ) for g in groups)


def widened_floor(floor: float, widen_by: tuple[float, ...]) -> float:
    """``floor`` lowered by each of ``widen_by``, never below
    ``ECONOMY_ABSOLUTE_FLOOR`` and never raising one already under it (#4430)."""
    return min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by)))


def _bounds(config: OptimizationConfig, zone: ZoneComfort) -> tuple[float, float]:
    """The lowest and highest temperature ``zone``'s figures stay inside: its
    own, and the house's for one it does not store, ``BAND_GAP_C`` from its own."""
    low, high = zone.min_c, zone.max_c
    if low is None:
        low = config.min_temp if high is None else min(config.min_temp, high - BAND_GAP_C)
    if high is None:
        high = config.max_temp if zone.min_c is None else max(config.max_temp, low + BAND_GAP_C)
    return low, high


def own_figures(
    config: OptimizationConfig, zone: ZoneComfort, away_target: float | None, widen_by: tuple[float, ...],
) -> dict[str, float]:
    """The fields of ``config`` that the figures ``zone`` stores decide, and only those.

    ``config`` holds the house's figures before any mode. The group's figure
    is kept inside its bounds. Its weekend figure and ``target_temp`` stand as
    far from the house's as its everyday figure does. A holiday figure never
    raises it. ``away_target`` then caps them all, and last ``widen_by`` lowers
    a stored minimum.

    ``mold_cap_c`` caps the mold guard's floor at the group's target before
    away, so leaving does not disarm the guard. Without a day figure it is the
    stored maximum: the guard's series arrives cut at the house's target.
    """
    low, high = zone.min_c, zone.max_c
    bottom, top = _bounds(config, zone)

    def inside(value: float) -> float:
        return min(max(value, bottom), top)

    out: dict[str, float] = {} if low is None else {"min_temp": low}
    for period, own in (("day", zone.day_c), ("night", zone.night_c)):
        if own is None:
            continue
        everyday, holiday = f"comfort_temp_{period}", f"holiday_comfort_{period}"
        moved = own - getattr(config, everyday)
        out[everyday] = inside(own)
        if (weekend := getattr(config, f"{everyday}_weekend")) is not None:
            out[f"{everyday}_weekend"] = inside(weekend + moved)
        if (saved := getattr(config, holiday)) is not None:
            out[holiday] = min(saved, out[everyday])
        if period == "day":
            out["target_temp"] = inside(config.target_temp + moved)
    mold_cap = out.get("target_temp", high)
    if away_target is not None:
        out = {name: min(value, away_target) for name, value in out.items()}
    if widen_by and low is not None:
        out["unwidened_min_temp"] = out["min_temp"]
        out["min_temp"] = widened_floor(out["min_temp"], widen_by)
    if high is not None:
        out["max_temp"] = high
    if mold_cap is not None:
        out["mold_cap_c"] = mold_cap
    return out
