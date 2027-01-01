"""What one solve plans with: the record, and the rules that turn settings into its fields.

Pure over its arguments: the coordinator reads the hub and the clock and hands the readings in.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import numpy as np

from . import draw_range
from .entry_config import EntryConfig
from .tariff import CapacityTariff
from .thermal_model import ThermalParameters, levels_clamped, probe_install

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, SolveInputs


@dataclass(frozen=True)
class SolveRecord:
    """One solve's inputs, built once and never written (#1736).

    The three hubs say what the user configured and the sensors last read;
    a record says what ONE solve plans with -- this solve's tariff and
    draw blend, the away setback, economy's floor -- in private copies. The
    live solve, the fuse advisor and the price tiles read the same record,
    so nothing is written into the hubs for the width of the await and
    nothing is unwound after it.
    """

    config: OptimizationConfig
    params: ThermalParameters
    inputs: SolveInputs
    #: The band ``params`` books (``draw_range.solve_band``), stamped on the
    #: plan this record solves so the arbiter maps it by the same band.
    band: draw_range.SolveBand


def tariff_fields(
    tariff: CapacityTariff, threshold_kw: float, today_peak: tuple[int, float] | None = None
) -> dict[str, Any]:
    """The capacity tariff as the configuration fields a solve prices it by."""
    return {
        "peak_price_per_kw": tariff.marginal_price_per_kw,
        "peak_threshold_kw": threshold_kw,
        "peak_window_minutes": tariff.window_minutes,
        "peak_count": tariff.peaks_averaged,
        "peak_distinct_days": tariff.distinct_days,
        "peak_today": today_peak,
        "peak_months": tariff.months,
        "peak_hours": tariff.peak_hours,
        "peak_weekdays_only": tariff.weekdays_only,
        "peak_offpeak_factor": tariff.offpeak_factor,
    }


def solve_band(
    draw: draw_range.DrawRange, hub: ThermalParameters, config: Any, now_ts: float, held_kw: float | None = None
) -> draw_range.SolveBand:
    """``draw_range.solve_band`` at ``now_ts`` (epoch seconds) from the hub and the store;
    the learned floor applies where the plan's levels are clamped to the band. ``held_kw`` rides along, but where
    the plan writes the power itself."""
    cap = probe_install(config)
    band = draw_range.solve_band(draw, hub, cap, now_ts, applies_floor=levels_clamped(config))
    return replace(band, held_kw=None if cap.plan_writes_power() else held_kw)


def band_fields(band: draw_range.SolveBand) -> dict[str, float]:
    """The solve copy's power range under ``band``; none where both ends are
    configured, so such a band leaves the copy the hub's figures byte for byte."""
    if band.source == "configured" and band.min_source == "configured" and band.held_kw is None:
        return {}
    return {"max_electrical_power": band.max_kw, "min_electrical_power": min(max(band.min_kw, band.held_kw or 0.0), band.max_kw)}


def level_fields(band: draw_range.SolveBand) -> dict[str, bool]:
    """A held level is no average: the solve books it or a stop."""
    return {} if band.held_kw is None else {"clamp_planned_levels": True}


def fuse_caps(config: EntryConfig, house_kw: np.ndarray) -> np.ndarray | None:
    """The fuse guard's per-step ceiling on the pump, kW: what the main fuse leaves after ``house_kw``.

    Zero, never below, where the house alone fills the fuse. ``None`` with the
    guard off or no fuse configured.
    """
    fuse_kw = config.fuse_kw() if config.fuse_guard_enabled else None
    return None if fuse_kw is None else np.clip(fuse_kw - house_kw, 0.0, None)
