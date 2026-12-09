"""The thermal energy price of each plan step (#4167, requested by rasenschachmatt).

A step's heat price is the electricity price the plan priced the step at,
divided by the COP the plan priced its heat at: currency per kWh of heat. The
COPs are the solver's own, published on the result
(``OptimizationResult.space_cop`` and ``dhw_cop``) by the two functions below,
which call the very COP law the solve does -- the nameplate law, a performance
map or a learned scale alike, since each sits behind ``compute_cop`` and
``compute_cop_dhw``. The chart divides nothing, and nothing computes a second
COP for it.

The figure excludes the part-load derate (``heat_per_cop_kw``), which is
undefined on a step the pump is not planned to run.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from . import mixing_valve
from .thermal_model import _step_humidity

#: Decimal places a published heat price keeps, the price's own precision.
HEAT_PRICE_DECIMALS = 3


def space_cops(
    model: Any,
    outdoor_temps: np.ndarray,
    humidity: np.ndarray | None,
    buffer_temps: np.ndarray | None,
) -> list[float]:
    """Per step, the space-heating COP at the step's start, as the simulator prices it.

    Behind a throttling valve the tank is the flow, so the law reads the
    planned tank temperature at the step's start (``buffer_temps[i]``), as
    ``_simulate_step_single`` and ``_simulate_step_two_zone`` do; where
    ``_substeps_and_loss`` splits a step, this is its first sub-step's COP.
    A throttled plan without a tank trajectory to read returns ``[]``.
    """
    n = len(outdoor_temps)
    throttled = mixing_valve.is_throttling(model.params.mixing_valve_mode)
    if throttled and (buffer_temps is None or len(buffer_temps) < n):
        return []
    return [
        float(model.compute_cop(
            float(outdoor_temps[i]),
            humidity=_step_humidity(humidity, i),
            flow_temp=float(buffer_temps[i]) if throttled else None,
        ))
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
