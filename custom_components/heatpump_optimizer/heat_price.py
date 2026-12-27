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

import math
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np

from . import mixing_valve
from .const import finite_float
from .cop_law import derated_cop

#: Decimal places a published heat price keeps, the price's own precision.
HEAT_PRICE_DECIMALS = 3


def _per_cop_curve(cop_at: Callable[[float], float], low: float, high: float) -> Callable[[float], float]:
    """An antiderivative of ``1 / cop_at(T)``: ``cop_at`` read at whole degrees
    around ``[low, high]`` and its inverse linear between them, as the Carnot
    ratio's is. Below ``low`` the first degree's line goes on."""
    first = math.floor(low)
    rate = [1.0 / max(cop_at(float(t)), 1e-3) for t in range(first, math.floor(high) + 2)]
    total = [0.0]
    for a, b in zip(rate, rate[1:], strict=False):
        total.append(total[-1] + 0.5 * (a + b))

    def at(temp: float) -> float:
        i = max(math.floor(temp) - first, 0)
        x = temp - first - i
        return total[i] + x * (rate[i] + 0.5 * x * (rate[i + 1] - rate[i]))

    return at


def tank_span_per_cop(cop_at: Callable[[float], float], start_c: float, end_c: float) -> float:
    """Heat over COP to take a tank from ``start_c`` to ``end_c``, per kWh/K of it;
    negative where it cools.

    A tank is charged through every temperature it spans, each kelvin at the
    COP met there: the integral of ``1 / cop_at(T)`` (ADR-R12-052). The cap's
    COP would price the whole span at its dearest kelvin.
    """
    at = _per_cop_curve(cop_at, min(start_c, end_c), max(start_c, end_c))
    return at(end_c) - at(start_c)


def tank_refill_per_cop(
    cop_at: Callable[[float], float], cap_c: float, kwh_per_k: float,
) -> Callable[[float], float]:
    """``tank_span_per_cop`` from a deficit in kWh of heat below ``cap_c`` up to it,
    its curve read once for every plan a solve scores."""
    at = _per_cop_curve(cop_at, 0.0, cap_c)
    full = at(cap_c)
    return lambda deficit: kwh_per_k * (full - at(cap_c - deficit / kwh_per_k)) if deficit else 0.0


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


def derated_cops(cops: list[float], partload: Sequence[float]) -> list[float]:
    """``cops`` times each step's part-load factor, floored at the resistive
    bound 1.0 wherever ``cops[i] >= 1.0``; a step past ``partload`` (and every
    step, when it is empty) keeps its COP."""
    n = min(len(cops), len(partload))
    if not n:
        return list(cops)
    scaled: list[float] = derated_cop(np.asarray(cops[:n], dtype=float), np.asarray(partload[:n], dtype=float)).tolist()
    return scaled + cops[n:]


def _heat_cops(
    cops: Sequence[float] | None, draws: Sequence[object] | None, thermal_params: Any, partload_at: Any,
    other_draws: Sequence[object] | None = None,
) -> list[float]:
    out = list(cops or ())
    if partload_at is None:
        return out
    other = list(other_draws or ())
    levels = []
    for i, p in enumerate(draws or ()):
        own = p if isinstance(p, float) and math.isfinite(p) else finite_float(p, 0.0)
        both = own + (q if isinstance((q := other[i]), float) and math.isfinite(q) else finite_float(q, 0.0)) if own > 0.0 and i < len(other) else own
        levels.append(float(partload_at(thermal_params, both)))
    return derated_cops(out, levels)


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


def _finite_at(seq: Sequence[Any], i: int) -> float | None:
    if i >= len(seq):
        return None
    v = seq[i]
    return v if type(v) is float and math.isfinite(v) else finite_float(v)


def raw_heat_prices(
    prices: Sequence[Any], cops: Sequence[Any], n: int, cooling: bool,
) -> list[float | None]:
    """Per step of ``n``, unrounded ``prices[i] / cops[i]``, else ``None``.

    ``None`` where cooling, the price or COP is missing or non-finite, or the
    COP is not positive. A zero or negative price divides as is, its sign kept.
    """
    if cooling:
        return [None] * n
    out: list[float | None] = []
    for i in range(n):
        price, cop = _finite_at(prices, i), _finite_at(cops, i)
        out.append(None if price is None or cop is None or cop <= 0.0 else price / cop)
    return out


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
