"""Why the plan does what it does at one step, as signed weights (R10-WHY-NOW-WIDGET).

``classify_space_steps`` names one ranked reason per step; this module says
how much each of five inputs, six when a room lift is on the record, pushed
that step towards running or idling. Each push is read from the solve's own
inputs at the step, in [-1, 1], positive meaning run, and they are normalised
into signed percents of one push whose magnitudes sum to 100. They are read
after the solve and never written back, so the plan cannot move.

Pure numpy and no Home Assistant import: the optimizer calls
``space_drivers`` once per result, and ``get_current_action`` reads step
``i``'s entry through ``why_now_at`` at the index it already found.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from .zone_solver import zone_away_drops, zone_configs

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, OptimizationResult, _Horizon
    from .payload import CurrentAction, WhyNow, WhyNowDriver

#: The drivers, in the order a tie in weight is listed; ``room_lift`` only
#: where the solve's record carries a room lift (#3616).
DRIVER_CODES = ("price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast")
#: The forecast window: the eight hours ``_anticipatory_weights`` looks ahead.
FORECAST_LOOKAHEAD_H = 8.0
#: One outdoor degree's share of a full forecast push: a 10 °C swing between
#: now and the coming window's mean saturates it.
FORECAST_OUTDOOR_SCALE_C = 10.0
#: The narrowest half-band a comfort push is scaled by, °C, so a band
#: squeezed to its 0.5 °C minimum cannot turn a hundredth of a degree into
#: a full push.
MIN_HALF_BAND_C = 0.5
#: A weight whose magnitude is under this many percent points neither way.
NEUTRAL_BELOW_PCT = 0.5


#: How far ahead harsher weather counts as pre-heated for: about as long as a
#: building holds the heat.
WEATHER_PREHEAT_LOOKAHEAD_H = 12.0
#: A step stores heat when the room ends it this much warmer, above solver noise.
PREHEAT_MIN_ROOM_RISE_C = 0.01


def stores_heat(room_temps: np.ndarray, n_steps: int) -> np.ndarray:
    """Steps the room ends warmer than it started."""
    out = np.zeros(n_steps, dtype=bool)
    rise = np.diff(np.asarray(room_temps, dtype=float))[:n_steps]
    out[: len(rise)] = rise > PREHEAT_MIN_ROOM_RISE_C
    return out


def solar_steps(surplus: np.ndarray | None, draw: np.ndarray, n_steps: int) -> np.ndarray:
    """Steps whose surplus covers at least half of their draw."""
    out = np.zeros(n_steps, dtype=bool)
    if surplus is not None:
        sun = np.asarray(surplus, dtype=float)[:n_steps]
        out[: len(sun)] = (sun > 1e-6) & (sun >= 0.5 * np.asarray(draw, dtype=float)[: len(sun)])
    return out


class WeatherOutlook(NamedTuple):
    """The weather a plan's later steps face, absent when the caller has none."""

    outdoor: np.ndarray | None = None
    targets: np.ndarray | None = None
    dt_hours: float = 0.25


def harsher_ahead(
    heat_loss_factors: np.ndarray,
    outdoor: np.ndarray | None,
    targets: np.ndarray | None,
    n_steps: int,
    dt_hours: float,
) -> np.ndarray:
    """Steps after which the weather asks more heat than now, by over 10 % of the
    larger of this step's need and the horizon's mean need.

    Each comparison holds the step's own target, so a setpoint change is not weather.
    """
    ahead = np.zeros(n_steps, dtype=bool)
    if outdoor is None or targets is None:
        return ahead
    factor = np.ones(n_steps)
    m = min(n_steps, len(heat_loss_factors))
    factor[:m] = heat_loss_factors[:m]
    out = np.asarray(outdoor, dtype=float)[:n_steps]
    span = int(round(WEATHER_PREHEAT_LOOKAHEAD_H / dt_hours))
    mean = float(np.mean(factor * np.maximum(np.asarray(targets, dtype=float)[:n_steps] - out, 0.0)))
    for i in range(n_steps - 1):
        later = slice(i + 1, i + 1 + span)
        need = factor[later] * np.maximum(targets[i] - out[later], 0.0)
        now = factor[i] * max(targets[i] - out[i], 0.0)
        ahead[i] = need.max() - now > 0.1 * max(now, mean)
    return ahead


def away_floor_drops(
    config: OptimizationConfig, step_hours: np.ndarray, times: list[datetime],
    away_floor_drop_c: float | None,
) -> np.ndarray | None:
    """Per step, the floor the away setback and the holiday profile took off.

    The setback arrives as one figure (``SolveLimits.away_floor_drop_c``),
    owed by every step before ``away_until`` where the plan reaches a return.
    The holiday calendar reaches the solve through ``get_temp_bounds``. It
    keys the day/night split on the holiday profile's hours and lowers the
    floor to a holiday target below it. Its drop is that floor against the
    one the same instant has on a working day. None when neither applies.
    With zone groups each has a row of its own, against its own floor.
    """
    if config.zones:
        rows = [away_floor_drops(replace(own, zones=()), step_hours, times, drop)
                for own, drop in zip(zone_configs(config), zone_away_drops(config, away_floor_drop_c))]
        return None if rows[0] is None else np.array(rows)
    hol = config.holiday_dates
    on_holiday = [bool(hol) and t.date() in hol for t in times]
    if away_floor_drop_c is None and not any(on_holiday):
        return None
    regular = replace(config, holiday_dates=frozenset())
    return np.array([
        (max(0.0, float(away_floor_drop_c or 0.0))
         if config.away_until is None or config.in_force_at(t) is not config else 0.0) + (
            max(0.0, regular.in_force_at(t).get_temp_bounds(hour, when=t)[0]
                - config.in_force_at(t).get_temp_bounds(hour, when=t)[0])
            if held else 0.0
        )
        for hour, t, held in zip(step_hours, times, on_holiday)
    ])


def _price_push(prices: np.ndarray) -> np.ndarray:
    """1 - 2r, r the step's rank in the horizon (ties share the middle)."""
    n = prices.size
    if n < 2:
        return np.zeros(n)
    less = (prices[None, :] < prices[:, None]).sum(axis=1)
    equal = (prices[None, :] == prices[:, None]).sum(axis=1)
    rank: np.ndarray = (less + 0.5 * (equal - 1)) / (n - 1)
    return 1.0 - 2.0 * rank


def _forecast_push(h: _Horizon, p_max_kw: float) -> np.ndarray:
    """Weather now against the coming window's mean: run ahead of the cold,
    the wind and rain, idle ahead of the sun."""
    n = h.n_steps
    span = max(1, int(FORECAST_LOOKAHEAD_H / h.dt))
    out = np.asarray(h.outdoor_temps[:n], dtype=float)
    hlf = np.asarray(h.heat_loss_factors[:n], dtype=float)
    sun = np.asarray(h.solar_gains[:n], dtype=float)
    push = np.zeros(n)
    for i in range(n):
        end = min(i + span, n)
        push[i] = (
            (out[i] - out[i:end].mean()) / FORECAST_OUTDOOR_SCALE_C
            + (hlf[i:end].mean() - hlf[i])
            - (sun[i:end].mean() - sun[i]) / max(p_max_kw, 1.0)
        )
    return np.clip(push, -1.0, 1.0)


def space_pushes(
    h: _Horizon, room_temps: np.ndarray, p_max_kw: float,
) -> dict[str, np.ndarray]:
    """Code -> one push per step in [-1, 1], positive meaning run.

    The room lift's share of the floor (``h.room_lifts``) is its own row and
    the comfort push is read against the floor without it, so where nothing
    clips the two sum to the one comfort push the lifted floor gives.
    """
    n = h.n_steps
    room = np.asarray(room_temps[:n], dtype=float)
    ceiling = np.asarray(h.temp_max_bounds[:n], dtype=float)
    floor = np.asarray(
        h.comfort_floors if h.comfort_floors is not None else h.temp_min_bounds,
        dtype=float,
    )[:n]
    half = np.maximum((ceiling - floor) / 2.0, MIN_HALF_BAND_C)
    mold = (
        np.nan_to_num(np.asarray(h.mold_floors, dtype=float)[:n], nan=-1e9, neginf=-1e9)
        if h.mold_floors is not None else floor
    )
    drops = h.away_floor_drops[:n] if h.away_floor_drops is not None else np.zeros(n)
    lifts = None if h.room_lifts is None else np.asarray(h.room_lifts, dtype=float)[:n]
    pushes = {
        "price_rank": _price_push(np.asarray(h.prices[:n], dtype=float)),
        "comfort_floor": np.clip((floor - (0.0 if lifts is None else lifts) + half - room) / half, -1.0, 1.0),
        "room_lift": None if lifts is None else np.clip(lifts / half, 0.0, 1.0),
        "mold_guard": np.clip((mold - floor) / half, 0.0, 1.0),
        "away": -np.clip(drops / half, 0.0, 1.0),
        "forecast": _forecast_push(h, p_max_kw),
    }
    return {code: pushes[code] for code in DRIVER_CODES if pushes[code] is not None}


def space_drivers(
    h: _Horizon, room_temps: np.ndarray, p_max_kw: float,
) -> dict[str, list[float]]:
    """Code -> one signed weight per step, percent of that step's push."""
    pushes = space_pushes(h, room_temps, p_max_kw)
    push = np.vstack(list(pushes.values()))
    total = np.abs(push).sum(axis=0)
    weights = np.divide(
        100.0 * push, total, out=np.zeros_like(push), where=total > 0
    )
    return {
        code: [round(float(w), 1) + 0.0 for w in row]  # + 0.0: no -0.0
        for code, row in zip(pushes, weights)
    }


def _direction(weight: float) -> str:
    if abs(weight) < NEUTRAL_BELOW_PCT:
        return "neutral"
    return "run" if weight > 0 else "idle"


def step_reasons(result: OptimizationResult, i: int) -> CurrentAction:
    """Step ``i``'s reason codes, then its why-now drivers when it has any:
    every per-step explanation the current action carries."""
    out: CurrentAction = {
        "space_reason": result.space_reasons[i] if i < len(result.space_reasons) else None,
        "dhw_reason": result.dhw_reasons[i] if i < len(result.dhw_reasons) else None,
    }
    if (why_now := why_now_at(result, i)) is not None:
        out["why_now"] = why_now
    return out


def why_now_at(result: OptimizationResult, i: int) -> WhyNow | None:
    """Step ``i``'s drivers, largest first; None where the plan has none,
    ``i`` is past them, or the step's price is unknown."""
    drivers: dict[str, list[Any]] = result.space_drivers
    if not drivers or any(i >= len(v) for v in drivers.values()):
        return None
    if i >= len(result.prices) or not np.isfinite(result.prices[i]):
        return None
    if result.price_known and (i >= len(result.price_known) or not result.price_known[i]):
        return None
    rows: list[WhyNowDriver] = [
        {"code": code, "direction": _direction(w), "weight": w}
        for code in DRIVER_CODES
        if code in drivers
        for w in (float(drivers[code][i]),)
    ]
    rows.sort(key=lambda d: -abs(d["weight"]))
    return {"t": result.timestamps[i].isoformat(), "drivers": rows}
