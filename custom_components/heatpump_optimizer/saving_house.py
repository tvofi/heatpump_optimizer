"""The thermostat's house the month's saving is measured against, carried from cycle to cycle.

Kept as its gap to the real house, K per store: what the model did not foresee (a window,
guests, a loss it has wrong) then happens to both, and a house run as the thermostat would
run it has no gap and states no saving. One settled interval moves it one step; the ledger
stores it (``MonthlyLedger.house``) beside the lines it books.
"""
from __future__ import annotations

import math
from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Mapping, NamedTuple

import numpy as np

from .drift import stored_instant, utc_elapsed_seconds, utc_shift
from .thermal_model import ThermalState, WeatherSeries

if TYPE_CHECKING:
    from .optimizer import HeatPumpOptimizer

#: The stores that can differ: every room and slab, and the space tank. Hot water is held at its set-point.
STORES = ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature",
          "upper_slab_temperature", "zone_temperatures", "zone_slab_temperatures", "buffer_tank_temperature")

#: Colder than any zone it could feed: the thermostat's house has no wood.
_NO_WOOD_C = 0.0

Gap = Mapping[str, Any]


class Step(NamedTuple):
    """One interval: the gap at its end, the thermostat's mean kW, and the heat the real house gained beyond its, kWh."""

    gap: dict[str, Any]
    kw: float
    stored_kwh: float


def _plus(a: Any, b: Any, sign: float = 1.0) -> Any:
    if a is None or b is None:
        return None
    return [x + sign * y for x, y in zip(a, b)] if isinstance(a, (tuple, list)) else a + sign * b


def _without_wood(state: ThermalState) -> ThermalState:
    return state if state.wood_tank_temperature is None else replace(state, wood_tank_temperature=_NO_WOOD_C)


def beside(real: ThermalState, gap: Gap) -> ThermalState:
    """The thermostat's house: the real one plus ``gap``, without its wood."""
    moved = {name: _plus(vars(real)[name], k) for name, k in gap.items()}
    return _without_wood(replace(real, **{
        name: tuple(v) if isinstance(v, list) else v for name, v in moved.items() if v is not None}))


def step(
    opt: HeatPumpOptimizer, gap: Gap, opening: ThermalState, closing: ThermalState, plan: Mapping[str, Any],
    hours: float, target: Any, *, fire: bool, fuel_kw: float,
) -> Step:
    """Both houses over one interval, under ``plan``'s weather: the real one at its commanded power, the other
    under its thermostat. While a fire heats the real house its surprise is the fire's, not both houses'."""
    n = max(1, math.ceil(hours / 0.25 - 1e-9))
    dt, start = hours / n, beside(opening, gap)
    sky = {"outdoor_temps": plan["outdoor_temp"], "wind_speeds": plan["wind_speed"],
           "precipitation": plan["precipitation"], "solar_radiation": plan["solar_radiation"], "humidity": plan["humidity"]}
    weather = WeatherSeries(**{name: None if v is None else np.full(n, float(v)) for name, v in sky.items()})
    targets = np.array([np.full(n, t) for t in target]) if isinstance(target, tuple) else np.full(n, target)
    kw, end = opt._compute_baseline_power(weather, start, dt, targets, start=start)
    foreseen = opening
    for _ in range(n):
        foreseen = opt.model.simulate_step(
            foreseen, plan["electrical_power"], plan["outdoor_temp"], plan["wind_speed"], plan["precipitation"],
            plan["solar_radiation"], dt, humidity=plan["humidity"], external_heat_kw=fuel_kw)
    real = closing if fire else foreseen
    moved = {name: k for name in STORES if (k := _plus(vars(end)[name], vars(real)[name], -1.0)) is not None}
    heat = opt._stored_thermal_energy
    gained = heat(_without_wood(closing)) - heat(_without_wood(opening)) - heat(beside(closing, moved)) + heat(start)
    return Step(moved, float(np.mean(kw)), gained)


def settled(house: dict[str, Any] | None, opt: HeatPumpOptimizer, pending: Mapping[str, Any], closing: ThermalState,
            hours: float, longest_h: float) -> dict[str, Any]:
    """``pending`` with the two readings its interval settles on, and the stored house after it.

    The house starts anew, as the real one, where it has none, where more than ``longest_h`` went unsettled
    since, or where its stores are not this house's. An interval without a plan's target settles nothing."""
    diag, target, when = pending.get("diag"), pending.get("reference_target"), pending["when"]
    if diag is None or target is None:
        return {**pending}
    opening = diag["state"]
    gap: Gap = house["gap"] if house and _fits(house, opening, when, longest_h) else {}
    fuel_kw = sum(float(kw) for kw, _cost in (pending.get("fuel") or {}).values() if kw is not None)
    now = step(opt, gap, opening, closing, diag["planned"], hours, target,
               fire=pending.get("wood_heated") is True, fuel_kw=fuel_kw)
    return {**pending, "reference_house": {"at": utc_shift(when, timedelta(hours=hours)).isoformat(), "gap": now.gap},
            "baseline_kw": now.kw + float(pending.get("reference_dhw_kw") or 0.0), "stored_kw_th": now.stored_kwh / hours}


def _fits(house: Mapping[str, Any], real: ThermalState, when: datetime, longest_h: float) -> bool:
    """Whether the stored house continues at ``when`` in this house."""
    at = stored_instant(house["at"], when.tzinfo)
    if at is None or not -60.0 <= utc_elapsed_seconds(when, at) <= longest_h * 3600.0:
        return False
    held = {name: np.shape(v) for name in STORES if (v := vars(real)[name]) is not None}
    return {name: np.shape(k) for name, k in house["gap"].items()} == held
