"""What one solve plans with: the record, and the rules that turn settings into its fields.

Pure over its arguments: the coordinator reads the hub and the clock and hands the readings in.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import numpy as np

from . import draw_range, runs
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

    def own(self) -> SolveRecord:
        """The house's own solve: this record without the level of the run in hand (:func:`run_level`)."""
        return replace(self, band=replace(self.band, run_level_kw=None))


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
    draw: draw_range.DrawRange, hub: ThermalParameters, config: Any, now_ts: float
) -> draw_range.SolveBand:
    """``draw_range.solve_band`` at ``now_ts`` (epoch seconds) from the hub and the store;
    the learned floor applies where the plan's levels are clamped to the band."""
    return draw_range.solve_band(
        draw, hub, probe_install(config), now_ts,
        applies_floor=levels_clamped(config),
    )


def band_fields(band: draw_range.SolveBand) -> dict[str, float]:
    """The solve copy's power range under ``band``; none where both ends are
    configured, so such a band leaves the copy the hub's figures byte for byte."""
    if band.source == "configured" and band.min_source == "configured":
        return {}
    return {"max_electrical_power": band.max_kw, "min_electrical_power": band.min_kw}


def run_level(held_kw: float | None, config: Any, params: ThermalParameters, caps: np.ndarray | None) -> float | None:
    """The level a solve of the run in hand books or stops at, kW: what the pump holds (``power_loop``), or ``None``, the house's own solve.

    The solver has one lowest level for its whole horizon and switches off every step whose ceiling is under it, for heating
    and hot water. The level is this run's alone, so the limit wins: one such step under ``caps`` and the solve is the
    house's own. There the part of a step that is over counts at what the plan asked, so a slow solve may still ask for more
    where it lands (``solve_lead.landed``). ``None`` too where the plan writes the power: that draw is the plan's own echo.

    ``params`` and ``caps`` are the house's own: limits first, then this, then :func:`on_level`.
    """
    if held_kw is None or held_kw <= params.min_electrical_power or probe_install(config).plan_writes_power():
        return None
    level = min(held_kw, params.max_electrical_power)
    return level if runs.off_under_floor(None, caps, level) is None else None


def at_run(band: draw_range.SolveBand, held_kw: float | None, config: Any, params: ThermalParameters, caps: np.ndarray | None) -> draw_range.SolveBand:
    """``band`` with the level a solve under ``caps`` books (:func:`run_level`)."""
    return replace(band, run_level_kw=run_level(held_kw, config, params, caps))


def on_level(config: OptimizationConfig, params: ThermalParameters, level_kw: float | None) -> tuple[OptimizationConfig, ThermalParameters]:
    """The configuration and parameters of a solve that books ``level_kw`` or more, or a stop; the same objects without one.

    The pump's own band stays beside it (``band_low_kw``): its efficiency and the curve displacement are read off that."""
    if level_kw is None:
        return config, params
    return replace(config, clamp_planned_levels=True), replace(
        params, min_electrical_power=level_kw, band_low_kw=params.min_electrical_power)


def fuse_caps(config: EntryConfig, house_kw: np.ndarray) -> np.ndarray | None:
    """The fuse guard's per-step ceiling on the pump, kW: what the main fuse leaves after ``house_kw``.

    Zero, never below, where the house alone fills the fuse. ``None`` with the
    guard off or no fuse configured.
    """
    fuse_kw = config.fuse_kw() if config.fuse_guard_enabled else None
    return None if fuse_kw is None else np.clip(fuse_kw - house_kw, 0.0, None)
