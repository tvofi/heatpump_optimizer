"""The thermal energy price of each plan step (#4167, requested by rasenschachmatt).

A step's heat price is the electricity price the plan priced the step at,
divided by the COP the plan priced its heat at: currency per kWh of heat. The
COPs are the solver's own, published on the result
(``OptimizationResult.space_cop`` and ``dhw_cop``) by the two functions below.
They call the COP law the solve does, ``compute_cop`` and ``compute_cop_dhw``,
behind which the nameplate law, a performance map and a learned scale all sit.
The chart divides nothing, and nothing computes a second COP for it.

Space heat is priced at ``space_heat_cops``: the COP times the part-load
factor at the step's planned space draw, the draw the solve's simulation
derates space heat at, and the one COP the hybrid source sensor prices pump
heat at. Hot water drawn on the step moves neither, and a step with no space
draw keeps factor 1. Hot water keeps the bare ``dhw_cop``: its planner derates
at its own level (``dhw_charges``).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

import numpy as np

from . import mixing_valve
from .const import finite_float

#: Decimal places a published heat price keeps, the price's own precision.
HEAT_PRICE_DECIMALS = 3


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
    """``cops`` times each step's part-load factor; a step past ``partload``
    (and every step, when it is empty) keeps its COP."""
    return [c * f for c, f in zip(cops, partload, strict=False)] + cops[len(partload):]


def _heat_cops(
    cops: Sequence[float] | None, draws: Sequence[object] | None, thermal_params: Any, partload_at: Any,
) -> list[float]:
    out = list(cops or ())
    if partload_at is None:
        return out
    return derated_cops(out, [float(partload_at(thermal_params, finite_float(p, 0.0))) for p in draws or ()])


def space_heat_cops(result: Any, thermal_params: Any, partload_at: Any) -> list[float]:
    """Per step, the space-heating COP the plan buys heat at: the solve's
    ``space_cop`` times ``partload_at`` at the step's planned space draw,
    ``power_schedule``. The hot-water draw is not added: the simulation
    derates each at its own draw. ``partload_at`` is
    ``thermal_model.partload_factor``, passed in because ``thermal_model``
    imports ``wood_fuel``, which imports this module. The bare COP with no
    ``partload_at``; ``[]`` where the solve published no COP.
    """
    return _heat_cops(result.space_cop, result.power_schedule, thermal_params, partload_at)


def dhw_heat_cops(result: Any, thermal_params: Any, partload_at: Any) -> list[float]:
    """Per step, the hot-water COP the plan buys heat at: ``dhw_cop`` times
    ``partload_at`` at the step's hot-water draw alone, ``dhw_power_schedule``,
    as ``dhw_charges`` prices a level (``heat_per_cop_kw``). Otherwise as
    ``space_heat_cops``.
    """
    return _heat_cops(result.dhw_cop, getattr(result, "dhw_power_schedule", None), thermal_params, partload_at)


def heat_prices(
    prices: list[float], cops: list[float], n: int, cooling: bool,
) -> list[float | None]:
    """Per step of ``n``, ``prices[i] / cops[i]`` rounded to ``HEAT_PRICE_DECIMALS``, else ``None``.

    ``None`` where the price is missing, the COP list is short, the COP is
    not finite or not positive, and on every step while the pump reads
    cooling, where a heating price would describe heat nobody buys. A zero
    or negative price divides as is, its sign kept.
    """
    out: list[float | None] = []
    for i in range(n):
        price = prices[i] if i < len(prices) else None
        cop = cops[i] if i < len(cops) else None
        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:
            out.append(None)
        else:
            out.append(round(float(price) / cop, HEAT_PRICE_DECIMALS))
    return out


def effective_refill_price(
    p_deferred: float, p_immediate: float, margin_k: float, margin_scale_k: float,
) -> float:
    """Interpolate refill price from immediate (margin<=0) to deferred (margin>=scale)."""
    if p_immediate == p_deferred or margin_scale_k <= 0.0 or margin_k >= margin_scale_k:
        return p_deferred
    if margin_k <= 0.0:
        return p_immediate
    return p_immediate + (p_deferred - p_immediate) * (margin_k / margin_scale_k)


def refill_margin_scale_k(
    u_eff: float, c_env: float, quantile: float, n_steps: int, dt_hours: float,
    tail_floor: float, outdoor_temps: np.ndarray,
) -> float:
    """Temperature drop over the refill window used to blend immediate and deferred refill prices."""
    refill_hours = quantile * n_steps * dt_hours
    delta_t = max(0.0, tail_floor - float(np.mean(outdoor_temps)))
    return delta_t * (1.0 - math.exp(-u_eff * refill_hours / c_env))


def refill_price_fn(
    u_eff: float, c_env: float, quantile: float, prices: np.ndarray, outdoor_temps: np.ndarray,
    dt_hours: float, tail_floor: float | None, weight: float = 1.0,
) -> Any:
    """Per-plan refill price closure (p50 -> p25 by floor margin) when tail_floor can bind, else None."""
    if tail_floor is None:
        return None
    p_deferred = float(np.percentile(prices, 100.0 * quantile))
    p_immediate = float(np.percentile(prices, 50.0))
    if p_immediate <= p_deferred:
        return None
    margin_scale_k = refill_margin_scale_k(u_eff, c_env, quantile, len(prices), dt_hours, tail_floor, outdoor_temps)
    if margin_scale_k <= 0.0:
        return None
    return lambda room_end: effective_refill_price(
        p_deferred, p_immediate, max(0.0, room_end - tail_floor), margin_scale_k
    ) * weight


def scalar_refill_price(
    plan_price_fn: Any, fallback: float, two_zone: bool,
    upper: float, lower: float, room: float,
) -> float:
    """Resolve one plan's refill price from ``plan_price_fn``, or ``fallback`` when absent."""
    if plan_price_fn is None:
        return fallback
    return float(plan_price_fn(min(upper, lower) if two_zone else room))


def batch_refill_ends(plan_price_fn: Any, traj: dict[str, np.ndarray], two_zone: bool) -> list[float] | None:
    """Extract per-row end temperatures once for ``_terminal_cost_batch`` when ``plan_price_fn`` is set."""
    if plan_price_fn is None:
        return None
    return (np.minimum(traj["upper"][:, -1], traj["lower"][:, -1]) if two_zone else traj["room"][:, -1]).tolist()
