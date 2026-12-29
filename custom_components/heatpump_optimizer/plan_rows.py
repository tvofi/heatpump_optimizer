"""The published plan's one horizon, and the row lists the entities draw from it.

The payload carries each planned step once, as columns (``payload.PlanHorizon``). The
four row lists automations and the card read -- ``schedule``, ``dhw_schedule`` and the
two plans' ``forecast`` -- are projections of those columns, built where an entity
publishes them, so the payload holds no step twice. A column holds the solve's own
unrounded value; each projection rounds as its list always did.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from functools import wraps
from typing import Any, Final

from .payload import DhwForecastStep, DhwScheduleStep, PlanHorizon, ScheduleStep, SpaceForecastStep


def horizon_of(data: Mapping[str, Any] | None) -> PlanHorizon:
    """``data``'s horizon; empty before a plan."""
    held: PlanHorizon | None = (data or {}).get("horizon")
    return held or {}


def _two_decimals(values: list[float | None]) -> list[float | None]:
    return [None if v is None else round(float(v), 2) for v in values]


def _memo_rows(fn: Any) -> Any:
    slot: list[Any] = [None, ()]

    @wraps(fn)
    def cached(h: PlanHorizon) -> list[Any]:
        rows = slot[1] if h is slot[0] else tuple(fn(h))
        slot[0], slot[1] = h, rows
        return list(rows)

    return cached


@_memo_rows
def schedule_rows(h: PlanHorizon) -> list[ScheduleStep]:
    """The legacy ``schedule`` attribute: raw figures, hot water 0.0 where the plan has none."""
    if not h:
        return []
    n = h["schedule_steps"]
    return [
        {"time": t, "power": p, "dhw_power": 0.0 if d is None else d, "setpoint": s, "price": pr, "room_temp": rt,
         "upper_temp": ut, "lower_temp": lt, "solar_gain": sg, "displace": dc, "heat_pump_on": on}
        for t, p, d, s, pr, rt, ut, lt, sg, dc, on in zip(
            h["t"][:n], h["space_power"], h["dhw_power"], h["setpoint"], h["price"], h["room"],
            h["upper"], h["lower"], h["solar_gain"], h["displace"], h["heat_pump_on"])
    ]


@_memo_rows
def dhw_schedule_rows(h: PlanHorizon) -> list[DhwScheduleStep]:
    """The legacy ``dhw_schedule`` attribute: empty where the plan has no hot water."""
    if not h:
        return []
    # A plan with no tank temperature at all reads 0.0; one whose tank series stops early ends the rows.
    untracked = all(c is None for c in h["dhw_temp"])
    return [
        {"time": t, "dhw_power": round(p, 2), "dhw_temp": 0.0 if c is None else round(c, 1)}
        for t, p, c in zip(h["t"], h["dhw_power"], h["dhw_temp"]) if p is not None and (untracked or c is not None)
    ]


@_memo_rows
def space_forecast(h: PlanHorizon) -> list[SpaceForecastStep]:
    """The space plan's ``forecast`` rows."""
    if not h:
        return []
    extra: SpaceForecastStep = {"heat_source_price": h["heat_source_price"]} if "heat_source_price" in h else {}
    return [
        {"t": t, "price": pr, "price_known": k, "outdoor": o, "space_power": p, "room": r, "upper": u, "lower": lo,
         "reason": why, "pv_surplus": pv, "heat_price": hp, **extra}
        for t, pr, k, o, p, r, u, lo, why, pv, hp in zip(
            h["t"], _two_decimals(h["price"]), h["price_known"], h["outdoor"], _two_decimals(h["space_power"]), _two_decimals(h["room"]),
            _two_decimals(h["upper"]), _two_decimals(h["lower"]), h["space_reason"], h["pv_surplus"], h["space_heat_price"])
    ]


@_memo_rows
def dhw_forecast(h: PlanHorizon) -> list[DhwForecastStep]:
    """The hot-water plan's ``forecast`` rows."""
    if not h:
        return []
    return [
        {"t": t, "price": pr, "price_known": k, "outdoor": o, "dhw_power": p, "dhw_temp": c, "dhw_temp_lo": lo,
         "dhw_temp_hi": hi, "reason": why, "heat_price": hp}
        for t, pr, k, o, p, c, lo, hi, why, hp in zip(
            h["t"], _two_decimals(h["price"]), h["price_known"], h["outdoor"], _two_decimals(h["dhw_power"]), _two_decimals(h["dhw_temp"]),
            h["dhw_temp_lo"], h["dhw_temp_hi"], h["dhw_reason"], h["dhw_heat_price"])
    ]


#: Each plan's payload key -> the rows its sensor publishes as ``forecast``.
FORECASTS: Final[Mapping[str, Callable[[PlanHorizon], Sequence[Mapping[str, Any]]]]] = {
    "space_plan": space_forecast,
    "dhw_plan": dhw_forecast,
}
