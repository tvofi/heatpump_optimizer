"""The thermostat's house the month's saving is measured against, carried from cycle to cycle.

Kept as its gap to the real house, K per store: what the model did not foresee (a window,
guests, a loss it has wrong) then happens to both, and a house run as the thermostat would
run it has no gap and states no saving. Two parts of it follow from how warm the house was run and are
not shared: a large loss in a house warmer than the thermostat's, and the part of a room's move
that follows from its answering quicker than the model says. One settled interval moves it one step; the ledger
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
    from .valve_store import SourceStep

#: The stores that can differ: every room and slab, and the space tank. Hot water is held at its set-point.
STORES = ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature",
          "upper_slab_temperature", "zone_temperatures", "zone_slab_temperatures", "buffer_tank_temperature")

#: A room that loses more than this beyond the model in one interval, K, has a window open: no leak does it.
_OPENED_K = 0.3

#: How long an interval teaches the room's pace, h, and the spread (K squared) below which it teaches little.
_PACE_H, _PACE_RIDGE = 240.0, 0.1

#: A room six times as quick as its model is a wrong reading.
_QUICKEST = 5.0

#: Colder than any zone it could feed: the thermostat's house has no wood.
_NO_WOOD_C = 0.0

_CAP = True
_RATE = False
_OWN: Any = lambda *a: True
Gap = Mapping[str, Any]

#: Per room, the five running sums of ``_told``.
Pace = list[list[float]]


class Step(NamedTuple):
    """One interval: the gap at its end, the thermostat's mean kW, and the heat the real house gained beyond its, kWh."""

    gap: dict[str, Any]
    kw: float
    stored_kwh: float
    pace: Pace | None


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


def _rooms(opt: HeatPumpOptimizer) -> tuple[str, ...]:
    """The rooms the model walks in this house: what a thermometer can surprise."""
    if opt.model.params.nzone_active:
        return ("zone_temperatures",)
    return ("upper_floor_temperature", "lower_floor_temperature") if opt.model.params.two_zone_enabled else ("room_temperature",)


def _quicker(pace: Pace) -> np.ndarray:
    """Per room, how much more it moves than the model says, as a share: the surprise's slope on the modelled change.
    A room that moves less is left at 0: the saving then reads low, never high."""
    n, x, y, xx, xy = np.asarray(pace, dtype=float)
    n = np.maximum(n, 1.0)
    return np.clip((xy - x * y / n) / (xx - x * x / n + _PACE_RIDGE), 0.0, _QUICKEST)


def _told(pace: Pace, change: np.ndarray, surprise: np.ndarray, hours: float) -> Pace:
    """``pace`` after one more interval; one where a window opened teaches nothing."""
    if surprise.min() < -_OPENED_K * (2 * hours if _RATE else 1):
        return pace
    fresh = np.array([np.ones_like(change), change, surprise, change * change, change * surprise])
    kept: Pace = (np.asarray(pace, dtype=float) * math.exp(-hours / _PACE_H) + fresh).tolist()
    return kept


def _unshared(
    rooms: tuple[str, ...], moved: dict[str, Any], walked: tuple[ThermalState, ...], pace: Pace | None, hours: float,
) -> tuple[dict[str, Any], Pace | None]:
    """``moved`` with the rooms' two parts that stay in the real house, and the pace after this interval.

    ``walked``: the real house as foreseen, as it opened and as it closed, then the thermostat's as it opened and closed."""
    if any(vars(s)[name] is None for s in walked for name in rooms):
        return moved, pace  # a group's rooms are unread at first
    modelled, was, shut, other_was, other = (np.hstack([np.asarray(vars(s)[name], dtype=float) for name in rooms]) for s in walked)
    change, surprise, apart = modelled - was, shut - modelled, other - modelled
    if pace is None or len(pace[0]) != change.size:
        pace = [[0.0] * change.size] * 5
    kept = np.where((surprise < -_OPENED_K * (2 * hours if _RATE else 1)) & (apart < 0.0) & _OWN(was, modelled, surprise, apart), np.maximum(surprise, apart) if _CAP else surprise, 0.0)
    kept -= _quicker(pace) * (other - other_was - change)
    left = iter((apart - kept).tolist())
    parted = {name: [next(left) for _ in k] if isinstance(k := moved[name], list) else next(left) for name in rooms}
    return {**moved, **parted}, _told(pace, change, surprise, hours)


def step(
    opt: HeatPumpOptimizer, gap: Gap, opening: ThermalState, closing: ThermalState, plan: Mapping[str, Any],
    hours: float, target: Any, *, fire: bool, pace: Pace | None = None,
) -> Step:
    """Both houses over one interval, under ``plan``'s weather: the real one as it was commanded, the other under
    its thermostat. While a fire heats the real house its surprise is the fire's, not both houses'."""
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
            plan["solar_radiation"], dt, humidity=plan["humidity"], external_heat_kw=plan["external_heat_kw"],
            valve_target=plan.get("valve_target"), source=plan.get("source"))
    real = closing if fire else foreseen
    moved = {name: k for name in STORES if (k := _plus(vars(end)[name], vars(real)[name], -1.0)) is not None}
    if not fire:
        moved, pace = _unshared(_rooms(opt), moved, (foreseen, opening, closing, start, end), pace, hours)
    heat = opt._stored_thermal_energy
    gained = heat(_without_wood(closing)) - heat(_without_wood(opening)) - heat(beside(closing, moved)) + heat(start)
    return Step(moved, float(np.mean(kw)), gained, pace)


def settled(house: dict[str, Any] | None, opt: HeatPumpOptimizer, pending: Mapping[str, Any], closing: ThermalState,
            hours: float, longest_h: float, ran: tuple[SourceStep | None, bool] = (None, True)) -> dict[str, Any]:
    """``pending`` with the two readings its interval settles on, and the stored house after it.

    The house starts anew, as the real one, where it has none, where more than ``longest_h`` went unsettled
    since, or where its stores are not this house's. An interval without a plan's target settles nothing.
    ``ran`` is the second heat source of the interval and whether it is known (``hybrid_source.ran``): the heat of
    an unknown one stays in the real house, as a fire's does."""
    diag, target, when = pending.get("diag"), pending.get("reference_target"), pending["when"]
    if diag is None or target is None:
        return {**pending}
    opening = diag["state"]
    gap: Gap = house["gap"] if house and _fits(house, opening, when, longest_h) else {}
    fuel_kw = sum(float(kw) for kw, _cost in (pending.get("fuel") or {}).values() if kw is not None)
    source, known = ran
    ran_as = {**diag["planned"], "external_heat_kw": fuel_kw, "valve_target": pending.get("valve_target"), "source": source}
    now = step(opt, gap, opening, closing, ran_as, hours, target,
               fire=pending.get("wood_heated") is True or not known, pace=(house or {}).get("pace"))
    return {**pending, "reference_house": {"at": utc_shift(when, timedelta(hours=hours)).isoformat(), "gap": now.gap, "pace": now.pace},
            "baseline_kw": now.kw + float(pending.get("reference_dhw_kw") or 0.0), "stored_kw_th": now.stored_kwh / hours}


def _fits(house: Mapping[str, Any], real: ThermalState, when: datetime, longest_h: float) -> bool:
    """Whether the stored house continues at ``when`` in this house."""
    at = stored_instant(house["at"], when.tzinfo)
    if at is None or not -60.0 <= utc_elapsed_seconds(when, at) <= longest_h * 3600.0:
        return False
    held = {name: np.shape(v) for name in STORES if (v := vars(real)[name]) is not None}
    return {name: np.shape(k) for name, k in house["gap"].items()} == held
