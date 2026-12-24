"""The published plan's one horizon, and the row lists the entities draw from it.

The payload carries each planned step once, as columns (``payload.PlanHorizon``). The
four row lists automations and the card read -- ``schedule``, ``dhw_schedule`` and the
two plans' ``forecast`` -- are projections of those columns, built where an entity
publishes them, so the payload holds no step twice. A column holds the solve's own
unrounded value; each projection rounds as its list always did.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .payload import DhwForecastStep, DhwScheduleStep, PlanHorizon, ScheduleStep, SpaceForecastStep


def horizon_of(data: Mapping[str, Any] | None) -> PlanHorizon:
    """``data``'s horizon; empty before a plan."""
    held: PlanHorizon = (data or {}).get("horizon") or {}
    return held


def _two(values: list[float | None]) -> list[float | None]:
    return [None if v is None else round(float(v), 2) for v in values]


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


def dhw_schedule_rows(h: PlanHorizon) -> list[DhwScheduleStep]:
    """The legacy ``dhw_schedule`` attribute: empty where the plan has no hot water."""
    if not h:
        return []
    return [
        {"time": t, "dhw_power": round(p, 2), "dhw_temp": 0.0 if c is None else round(c, 1)}
        for t, p, c in zip(h["t"], h["dhw_power"], h["dhw_temp"]) if p is not None
    ]


def space_forecast(h: PlanHorizon) -> list[SpaceForecastStep]:
    """The space plan's ``forecast`` rows."""
    if not h:
        return []
    extra: SpaceForecastStep = {"heat_source_price": h["heat_source_price"]} if "heat_source_price" in h else {}
    return [
        {"t": t, "price": pr, "price_known": k, "outdoor": o, "space_power": p, "room": r, "upper": u, "lower": lo,
         "reason": why, "pv_surplus": pv, "heat_price": hp, **extra}
        for t, pr, k, o, p, r, u, lo, why, pv, hp in zip(
            h["t"], _two(h["price"]), h["price_known"], h["outdoor"], _two(h["space_power"]), _two(h["room"]),
            _two(h["upper"]), _two(h["lower"]), h["space_reason"], h["pv_surplus"], h["space_heat_price"])
    ]


def dhw_forecast(h: PlanHorizon) -> list[DhwForecastStep]:
    """The hot-water plan's ``forecast`` rows."""
    if not h:
        return []
    return [
        {"t": t, "price": pr, "price_known": k, "outdoor": o, "dhw_power": p, "dhw_temp": c, "dhw_temp_lo": lo,
         "dhw_temp_hi": hi, "reason": why, "heat_price": hp}
        for t, pr, k, o, p, c, lo, hi, why, hp in zip(
            h["t"], _two(h["price"]), h["price_known"], h["outdoor"], _two(h["dhw_power"]), _two(h["dhw_temp"]),
            h["dhw_temp_lo"], h["dhw_temp_hi"], h["dhw_reason"], h["dhw_heat_price"])
    ]
