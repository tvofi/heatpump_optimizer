"""What one solve plans with: the record, and the rules that turn settings into its fields.

Pure over its arguments: the coordinator reads the hub and the clock and hands the readings in.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import TYPE_CHECKING, Any

import numpy as np

from . import ceilings, draw_range, quiet_windows, rooms
from .const import DEFAULT_HEAT_PUMP_MIN_POWER, MOLD_SURFACE_RH_LIMIT
from .entry_config import EntryConfig
from .payload import REASON_IDLE_CAPACITY
from .tariff import CapacityTariff
from .thermal_model import ThermalParameters, levels_clamped, mold_safe_room_floor, probe_install

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, SolveInputs


@dataclass(frozen=True)
class SolveReadings:
    """What bounds a solve, read once on the loop, before any ask is applied to it.

    The live solve and every what-if build their limits and their free heat
    from one of these (:func:`limits_for`), so a reading that bounds the plan
    bounds the ask it is differenced against. A background ask takes the
    readings of the record it follows; the card's are read when it asks.
    """

    config_raw: dict[str, Any]
    dt_hours: float
    horizon_hours: float
    optimizer_active: bool
    quiet_states: dict[str, Any]
    #: What the pump draws in silent mode, kW, judged once by the live reader, which remembers which sources poll; None: unmeasured.
    silent_ceiling_kw: float | None
    #: The manual plan's pins per step; None for a channel left automatic.
    space_pins: np.ndarray | None
    dhw_pins: np.ndarray | None
    #: The fuse guard's ceiling and the learned capacity's, kW, and which of the two binds.
    caps: np.ndarray | None
    cap_reasons: np.ndarray | None
    #: The same two with nothing else drawing in the house: the fuse lasts a month, what the house draws now does not.
    lasting_caps: tuple[np.ndarray | None, np.ndarray | None]
    external_heat_kw: np.ndarray | None
    room_heat_kw: np.ndarray | None
    fuel_sek_per_kwh: dict[str, float | None]
    source: dict[str, Any] | None
    #: The availability reading ``source`` rests on, which the live solve publishes.
    source_reading: Any
    solved_charge: bool
    solved_running: bool
    draw: Any
    lift: Any
    margins: Any
    #: Uncapped; :meth:`mold_cap_c` is where the solve holds them.
    mold_floors: np.ndarray | None
    space_blocked: bool
    dhw_blocked: bool
    away_floor_drop_c: float | None
    #: The rooms and the tank under a person's own block: no limit gives way for what nobody may heat.
    user_blocked: tuple[bool, bool]
    #: Another automation's limit on the pump, kW; None without one, or with one its source stopped writing.
    outside_kw: float | None
    #: How long a plan may stay in force, minutes (``coordinator.plan_stale_limit_minutes``): what that limit binds for.
    plan_life_min: float
    #: What economy and an open window each lower the comfort floor by, °C.
    widen_by: tuple[float, ...]
    #: The configured comfort target, which no away setback lowers, °C.
    configured_c: float
    #: The target an ask moves from, °C: its solve's for a background ask, the configured one for the card.
    moved_from_c: float
    #: When they were taken: the instant the card's slot is spent at.
    taken_at: datetime

    def mold_cap_c(self, overrides: Mapping[str, Any]) -> float:
        """Where the ask caps its mold floor, °C: at the configured target like the live plan, moved
        as far as the ask moves its target."""
        asked = overrides.get("target_temp")
        return self.configured_c if asked is None else float(asked) + (self.configured_c - self.moved_from_c)

    def lasting(self) -> SolveReadings:
        """These without what ends within the horizon, for a solve whose cost is read as a month's: no manual
        pins, no heat of a fire, no load the rest of the house draws now, no limit of another automation."""
        return replace(self, space_pins=None, dhw_pins=None, external_heat_kw=None, room_heat_kw=None, outside_kw=None,
                       caps=self.lasting_caps[0], cap_reasons=self.lasting_caps[1])

    def passing(self, p_max: float) -> bool:
        """Whether :meth:`lasting` leaves out anything that bounds a pump of ``p_max`` kW."""
        now, always = (np.minimum(p_max if caps is None else caps, p_max) for caps in (self.caps, self.lasting_caps[0]))
        return bool(np.any(now != always)) or (self.outside_kw is not None and self.outside_kw < p_max) or any(
            v is not None for v in (self.space_pins, self.dhw_pins, self.external_heat_kw, self.room_heat_kw))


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
    #: What ``inputs`` was built from: an ask against this record is built from the same.
    readings: SolveReadings
    horizon: Any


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


def fuse_caps(config: EntryConfig, house_kw: np.ndarray) -> np.ndarray | None:
    """The fuse guard's per-step ceiling on the pump, kW: what the main fuse leaves after ``house_kw``.

    Zero, never below, where the house alone fills the fuse. ``None`` with the
    guard off or no fuse configured.
    """
    fuse_kw = config.fuse_kw() if config.fuse_guard_enabled else None
    return None if fuse_kw is None else np.clip(fuse_kw - house_kw, 0.0, None)


def ceiling(
    config: EntryConfig, house_kw: np.ndarray, capacity_kw: np.ndarray | None,
) -> tuple[np.ndarray | None, np.ndarray | None]:
    """What the fuse leaves beside ``house_kw`` (#3) under the learned capacity (#17), kW, and which of the two binds."""
    return quiet_windows.tighten_caps(fuse_caps(config, house_kw), None, capacity_kw, REASON_IDLE_CAPACITY)


def capped_floors(floors: np.ndarray | None, cap_c: float) -> np.ndarray | None:
    """The mold floor held at the comfort target ``cap_c``, in the live plan and a what-if alike; no floor stays none."""
    return None if floors is None else np.asarray(np.minimum(floors, cap_c))


def mold_floors_for(outdoor: np.ndarray, e_hpa: float | None, frsi: float) -> np.ndarray | None:
    """Uncapped per-step room floor keeping every surface under mold RH (#54, #4479)."""
    if e_hpa is None:
        return None
    return np.array(
        [mold_safe_room_floor(e_hpa, float(t), frsi, MOLD_SURFACE_RH_LIMIT) for t in outdoor],
        dtype=float,
    )


def limits_for(
    r: SolveReadings, config: OptimizationConfig, params: ThermalParameters, start: datetime, n_steps: int,
    overrides: Mapping[str, Any],
) -> dict[str, Any]:
    """One solve's limits as the fields of its ``SolveLimits``, the live plan's with no ``overrides`` and a what-if's with its own.

    An ask tightens or moves a limit that ``r`` already holds and never drops
    one, so an ask that changes nothing is bounded as the plan is.
    """
    lowest = ceilings.lowest_kw(params)
    stopped = r.outside_kw is not None and r.outside_kw < lowest - ceilings.LEVEL_SLACK_KW
    quiet = ceilings.fold(r, config, params, start, n_steps, overrides, 0.0 if stopped else r.outside_kw)
    relief = None
    if stopped:
        lifted = ceilings.fold(r, config, params, start, n_steps, overrides, lowest)
        rooms_off, tank_off = r.user_blocked
        relief = ceilings.Relief(lifted.caps, lifted.cap_reasons, not (r.space_blocked or rooms_off), not (r.dhw_blocked or tank_off))
    return dict(
        space_pins=r.space_pins, dhw_pins=r.dhw_pins,
        power_caps_extra=quiet.caps, power_caps_reasons=quiet.cap_reasons, relief=relief, outside_kw=r.outside_kw,
        # T5 (#16 #54): the comfort floor's gated adjustments; None is byte-inert.
        **rooms.floor_limits(r.lift, r.margins, config, start, n_steps),
        min_temp_floors=capped_floors(r.mold_floors, r.mold_cap_c(overrides)),
        # v5.3.0: never promise heat the pump's current mode cannot deliver, symmetrically.
        space_blocked=r.space_blocked, dhw_blocked=r.dhw_blocked,
        off_steps=quiet.off_steps, quiet_actions=quiet.actions,
        away_floor_drop_c=r.away_floor_drop_c,
    )
