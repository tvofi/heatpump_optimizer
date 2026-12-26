"""The thermal energy price of each plan step (#4167, requested by rasenschachmatt).

A step's heat price is the electricity price the plan priced the step at,
divided by the COP the plan priced its heat at: currency per kWh of heat. The
COPs are the solver's own, published on the result
(``OptimizationResult.space_cop`` and ``dhw_cop``) by the two functions below.
They call the COP law the solve does, ``compute_cop`` and ``compute_cop_dhw``,
behind which the nameplate law, a performance map and a learned scale all sit.
The chart divides nothing, and nothing computes a second COP for it.

Space heat is priced at ``space_heat_cops``: the COP times the part-load
factor at the compressor's level, space and hot water together where both run
(#4656), and the one COP the hybrid source sensor prices pump heat at. A step
with no space draw keeps factor 1. Hot water is priced alike, at
``dhw_heat_cops``.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

from . import mixing_valve
from .const import finite_float
from .cop_law import derated_cop

#: Decimal places a published heat price keeps, the price's own precision.
HEAT_PRICE_DECIMALS = 3


def _finite(values: Sequence[Any], default: float) -> np.ndarray:
    """``finite_float`` of each value; a series that is all plain floats, as a solve's own is, is checked in one pass."""
    if all([type(v) is float for v in values]):
        run = np.array(values, dtype=float)
        return np.where(np.isfinite(run), run, default)
    return np.array([finite_float(v, default) for v in values], dtype=float)


def space_cops(
    model: Any,
    outdoor_temps: np.ndarray,
    humidity: list[float | None],
    buffer_temps: np.ndarray | None,
) -> list[float]:
    """Per step, the space-heating COP at the step's start, as the simulator prices it, at
    ``humidity[i]``, the step's humidity as the solve resolves it (``None``: the ambient).

    Behind a throttling valve the tank is the flow, so the law reads the
    planned tank temperature at the step's start (``buffer_temps[i]``), as
    ``_simulate_step_single`` and ``_simulate_step_two_zone`` do; where
    ``_substeps_and_loss`` splits a step, this is its first sub-step's COP.
    ``marginal_cop`` reads the tank at its charging outlet, as both steps do.
    A throttled plan without a tank trajectory to read returns ``[]``.
    """
    n = len(outdoor_temps)
    flows: list[float | None] = [None] * n
    if mixing_valve.is_throttling(model.params.mixing_valve_mode):
        if buffer_temps is None or len(buffer_temps) < n:
            return []
        flows = [float(t) for t in buffer_temps[:n]]
    return [
        float(model.marginal_cop(float(outdoor_temps[i]), "buffer", flows[i], humidity[i]))
        for i in range(n)
    ]


def dhw_cops(
    planner: Any,
    outdoor_temps: np.ndarray,
    humidity: np.ndarray | None,
    dhw_temps: np.ndarray | None,
    combi_dhw_fraction: float | None,
) -> list[float]:
    """Per step, the hot-water COP the planner prices the published tank trajectory at.

    ``DhwPlanner._dhw_cop_profile`` at the trajectory's start-of-step
    temperatures, the profile its refine settles on. ``[]`` on a combi store,
    whose hot water is drawn from the space store and priced there, or
    without a trajectory.
    """
    n = len(outdoor_temps)
    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:
        return []
    return [float(c) for c in planner._dhw_cop_profile(outdoor_temps, dhw_temps[:n], humidity)]


def derated_cops(cops: list[float], partload: Sequence[float] | np.ndarray) -> list[float]:
    """``cops`` times each step's part-load factor, floored at the resistive
    bound 1.0 wherever ``cops[i] >= 1.0``; a step past ``partload`` (and every
    step, when it is empty) keeps its COP."""
    paired = np.array(cops[:len(partload)], dtype=float), np.array(partload[:len(cops)], dtype=float)
    derated: list[float] = np.asarray(derated_cop(*paired)).tolist()
    return derated + cops[len(partload):]


def _heat_cops(
    cops: Sequence[float] | None, draws: Sequence[object] | None, thermal_params: Any, partload_at: Any,
    other_draws: Sequence[object] | None = None,
) -> list[float]:
    out = list(cops or ())
    if partload_at is None:
        return out
    levels = _finite(draws or (), 0.0)
    other = _finite(list(other_draws or ())[:len(levels)], 0.0)
    levels[:len(other)] += np.where(levels[:len(other)] > 0.0, other, 0.0)
    return derated_cops(out, np.broadcast_to(partload_at(thermal_params, levels), len(levels)))


def space_heat_cops(result: Any, thermal_params: Any, partload_at: Any) -> list[float]:
    """Per step, the space-heating COP the plan buys heat at: the solve's
    ``space_cop`` times ``partload_at`` at the step's compressor level
    (``power_schedule`` plus ``dhw_power_schedule`` on two-leg steps, where
    both legs run at the combined level). ``partload_at`` is
    ``thermal_model.partload_factor``, passed in because ``thermal_model``
    imports ``wood_fuel``, which imports this module. The bare COP with no
    ``partload_at``; ``[]`` where the solve published no COP.
    """
    return _heat_cops(
        result.space_cop, result.power_schedule, thermal_params, partload_at,
        getattr(result, "dhw_power_schedule", None),
    )


def dhw_heat_cops(result: Any, thermal_params: Any, partload_at: Any) -> list[float]:
    """Per step, the hot-water COP the plan buys heat at: ``dhw_cop`` times
    ``partload_at`` at the step's compressor level (``dhw_power_schedule``
    plus ``power_schedule`` on two-leg steps), floored at 1.0 wherever
    ``dhw_cop >= 1.0``. Otherwise as ``space_heat_cops``.
    """
    return _heat_cops(
        result.dhw_cop, getattr(result, "dhw_power_schedule", None), thermal_params, partload_at,
        getattr(result, "power_schedule", None),
    )


def raw_heat_prices(
    prices: Sequence[Any], cops: Sequence[Any], n: int, cooling: bool,
) -> list[float | None]:
    """Per step of ``n``, unrounded ``prices[i] / cops[i]``, else ``None``.

    ``None`` where cooling, the price or COP is missing or non-finite, or the
    COP is not positive. A zero or negative price divides as is, its sign kept.
    """
    if cooling:
        return [None] * n
    price, cop = _finite(prices[:n], np.nan), _finite(cops[:n], np.nan)
    out: list[float | None] = [p / c if p == p and c > 0.0 else None for p, c in zip(price.tolist(), cop.tolist(), strict=False)]
    return out + [None] * (n - len(out))


def heat_prices(
    prices: list[float], cops: list[float], n: int, cooling: bool,
) -> list[float | None]:
    """Per step of ``n``, ``prices[i] / cops[i]`` rounded to ``HEAT_PRICE_DECIMALS``, else ``None``.

    ``None`` where the price is missing, the COP list is short, the COP is
    not finite or not positive, and on every step while the pump reads
    cooling, where a heating price would describe heat nobody buys. A zero
    or negative price divides as is, its sign kept.
    """
    return [
        None if raw is None else round(raw, HEAT_PRICE_DECIMALS)
        for raw in raw_heat_prices(prices, cops, n, cooling)
    ]
