"""Firewood price and the cheaper-than-pump rule. Does not detect fires."""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timedelta, tzinfo
import math
from typing import Any, cast

from . import heat_price
from .drift import comparable_ts, stored_instant, utc_elapsed_seconds, utc_instant, utc_shift, utc_step_starts
from .entry_config import EntryConfig
from .const import (
    CONF_DHW_WOOD_COIL_ENABLED,
    CONF_EXTERNAL_HEAT_ENABLED,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_WOOD_FURNACE_EFFICIENCY,
    CONF_WOOD_FURNACE_ENABLED,
    CONF_WOOD_PACKING,
    CONF_WOOD_PRICE_SEK_M3,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TYPE,
    DEFAULT_MIN_TEMP,
    WOOD_TANK_MAX_TEMP,
)
from .const import finite_float
from .payload import NightAdvice, Payload, WoodFuel, WoodSlot, WoodWindow

# ``thermal_model.partload_factor``'s signature: (params, draw kW) -> multiplier.
PartloadAt = Callable[[Any, float], Any]

WOOD_KWH_M3 = {
    "birch": {"packed": 1900.0, "loose": 1140.0},
    "pine": {"packed": 1500.0, "loose": 900.0},
    "mixed": {"packed": 1700.0, "loose": 1020.0},
}


def wood_tank_soc_from_probes(
    tank_temp: float | None,
    comfort_min: float,
    tank_max: float = WOOD_TANK_MAX_TEMP,
) -> float | None:
    """Fraction of the wood-tank probe span that is above the comfort floor.

    Same (T − T_min) / (T_max − T_min) clip as ``StorageComponent.soc``
    in battery.py. Reimplemented here so this module does not import
    battery. ``None`` when there is no live tank temperature, or when
    the span is not a positive interval.
    """
    if tank_temp is None:
        return None
    span = float(tank_max) - float(comfort_min)
    if span <= 1e-9:
        return None
    return min(1.0, max(0.0, float(tank_temp) - float(comfort_min)) / span)


def useful_kwh_m3(wood_type: str, packing: str, efficiency: float) -> float:
    return WOOD_KWH_M3[wood_type][packing] * float(efficiency) / 100.0


def liters_to_kwh(
    liters: float, wood_type: str, packing: str, efficiency: float
) -> float:
    return float(liters) / 1000.0 * useful_kwh_m3(wood_type, packing, efficiency)


def wood_sek_per_kwh(
    price_sek_m3: float, wood_type: str, packing: str, efficiency: float
) -> float:
    useful = liters_to_kwh(1000.0, wood_type, packing, efficiency)
    if useful <= 0.0:
        raise ValueError("useful_kwh_m3 must be positive")
    return float(price_sek_m3) / useful


def wood_furnace_inferred(config: Mapping[str, Any]) -> bool:
    if config.get(CONF_WOOD_TANK_TOP_ENTITY) or config.get(
        CONF_WOOD_TANK_BOTTOM_ENTITY
    ):
        return True
    if config.get(CONF_DHW_WOOD_COIL_ENABLED):
        return True
    if config.get(CONF_EXTERNAL_HEAT_ENABLED):
        return True
    if config.get(CONF_EXTERNAL_HEAT_ENTITY):
        return True
    return False


def wood_furnace_on(config: Mapping[str, Any]) -> bool:
    if CONF_WOOD_FURNACE_ENABLED in config:
        return bool(config[CONF_WOOD_FURNACE_ENABLED])
    return wood_furnace_inferred(config)


#: The supplier name wood's fuel is planned and booked under.
WOOD_SOURCE = "wood"

#: The payload key carrying ``wood_fuel_sek_per_kwh`` on a wood house.
WOOD_FUEL_PRICE_KEY = "wood_fuel_sek_per_kwh"


def saving_includes_wood(data: Mapping[str, Any]) -> bool:
    """Whether the payload's saving includes wood's heat: wood is configured.

    The reference has no wood, so its heat lowers only the plan's and the
    meter's side; ``saving_wood_cost`` says whether firewood's cost is
    subtracted against it. Every surface stating that saving reads these two.
    """
    return bool((data.get("wood_fuel") or {}).get("show_whatif"))


def saving_wood_cost(data: Mapping[str, Any]) -> str | None:
    """How the saving counts firewood's cost: ``"estimated"``, the modelled
    wood heat times the firewood price is subtracted (owner ruling,
    2026-12-02); ``"not_counted"``, the price or the sensors estimating it are
    missing; ``None`` without wood, where every surface omits the key."""
    if not saving_includes_wood(data):
        return None
    return "estimated" if data.get(WOOD_FUEL_PRICE_KEY) is not None else "not_counted"


def wood_advisor_waiting_for(fuel: Mapping[str, Any]) -> str | None:
    """Missing precondition for the wood-burn advisor, or ``None`` when ready and read."""
    if not fuel.get("ready"):
        return "wood_furnace"
    if fuel.get("wood_tank_temperature") is None:
        return "wood_tank"
    return None


def wood_fuel_sek_per_kwh(config: Mapping[str, Any]) -> float | None:
    """The firewood price per kWh of useful heat the saving subtracts.

    ``None`` where wood's fuel is not estimable: no complete fuel setup
    (``wood_fuel_ready``), or a missing input of the detector's free heat, the
    valve outlet and the wood-tank top probes. So is a detector switched off,
    whose free heat never leaves 0 (design verdict note w9)."""
    if not (wood_fuel_ready(config) and config.get(CONF_VALVE_OUTLET_TEMP_ENTITY)
            and config.get(CONF_WOOD_TANK_TOP_ENTITY) and _detecting(config)):
        return None
    cfg = EntryConfig.from_mapping(config)
    assert cfg.wood_price_sek_m3 is not None
    return wood_sek_per_kwh(
        cfg.wood_price_sek_m3, config[CONF_WOOD_TYPE],
        config[CONF_WOOD_PACKING], cfg.wood_furnace_efficiency)


def wood_settlement(config: Mapping[str, Any], heating: bool, free_heat_kw: float) -> dict[str, Any]:
    """The pending snapshot's wood keys, both from one detector read, so a
    fading fire cannot book heat on an interval marked wood-free.

    ``wood_heated`` is ``None`` without wood. A heated interval adds its
    ``fuel`` supplier entry, [modelled kW, price per kWh], both ``None`` where
    not estimable: the ledger books that interval as unpriced hours. With the
    detector off no interval reads heated, so every one is booked unpriced.
    """
    if not wood_furnace_on(config):
        return {"wood_heated": None}
    if not heating and _detecting(config):
        return {"wood_heated": False}
    price = wood_fuel_sek_per_kwh(config)
    return {"wood_heated": bool(heating),
            "fuel": {WOOD_SOURCE: [None if price is None else float(free_heat_kw), price]}}


def _detecting(config: Mapping[str, Any]) -> bool:
    """Whether the external-heat detector runs, so ``heating`` is a reading."""
    return EntryConfig.from_mapping(config).external_heat_detection_enabled


def wood_fuel_ready(config: Mapping[str, Any]) -> bool:
    if not wood_furnace_on(config):
        return False
    if not (
        config.get(CONF_WOOD_TANK_TOP_ENTITY)
        or config.get(CONF_WOOD_TANK_BOTTOM_ENTITY)
    ):
        return False
    if not (
        config.get(CONF_EXTERNAL_HEAT_ENABLED)
        or config.get(CONF_DHW_WOOD_COIL_ENABLED)
    ):
        return False
    cfg = EntryConfig.from_mapping(config)
    return _sane_fuel(
        config.get(CONF_WOOD_TYPE), config.get(CONF_WOOD_PACKING),
        cfg.wood_price_sek_m3, cfg.wood_furnace_efficiency,
    ) is not None


def _sane_fuel(wtype: Any, packing: Any, price: float | None, eff: float | None) -> tuple[str, str, float, float] | None:
    """``(type, packing, price, efficiency)`` of a priced, sane fuel, else None."""
    if (
        wtype not in WOOD_KWH_M3
        or packing not in WOOD_KWH_M3["birch"]
        or price is None
        or price <= 0.0
        or eff is None
        or not 10.0 <= eff <= 95.0
    ):
        return None
    return cast(str, wtype), cast(str, packing), price, eff


def cheaper_steps(
    wood_sek: float,
    prices: Sequence[object],
    cops: Sequence[object],
    runs: Sequence[bool],
) -> list[bool]:
    """Per step: the plan runs the pump and its heat costs more than wood's.

    ``runs`` is the plan's own on schedule (``heat_pump_on_schedule``): a
    step it calls off buys no pump heat for wood to undercut (D8-s1-01).
    A step with no usable price or COP is never cheaper.
    """
    n = min(len(prices), len(cops))
    raw = heat_price.raw_heat_prices(prices, cops, n, cooling=False)
    return [
        bool(on) and pump_cost is not None and wood_sek < pump_cost
        for on, pump_cost in zip(runs, raw, strict=False)
    ]


def cheaper_hour_count(
    wood_sek: float,
    prices: Sequence[object],
    cops: Sequence[object],
    runs: Sequence[bool],
) -> int:
    """Steps the plan runs the pump at whose heat costs more than wood's."""
    return sum(cheaper_steps(wood_sek, prices, cops, runs))


def _in_zone(ts: datetime, local_tz: tzinfo | None) -> datetime:
    """A plan stamp on ``local_tz``'s wall clock; a naive one is UTC
    (``drift.utc_instant``), never the host's zone (PR #3728 review)."""
    return utc_instant(ts).astimezone(local_tz) if local_tz is not None else ts


def cheaper_windows(
    timestamps: Sequence[datetime],
    cheaper: Sequence[bool],
    local_tz: tzinfo | None,
) -> list[tuple[datetime, datetime]]:
    """Today's contiguous runs of ``cheaper`` steps as (start, end).

    Today is the local calendar day of the plan's first step; a run crossing
    midnight ends there. A step's end is the next step's start, so a plan of
    one step has no measurable step and yields none.
    """
    if len(timestamps) < 2:
        return []

    def day(ts: datetime) -> object:
        return _in_zone(ts, local_tz).date()

    today = day(timestamps[0])
    # One step's length, read off the plan's own grid.
    step = timedelta(seconds=utc_elapsed_seconds(timestamps[1], timestamps[0]))
    out: list[tuple[datetime, datetime]] = []
    for ts, cheap in zip(timestamps, cheaper, strict=False):
        if day(ts) != today:
            break
        if not cheap:
            continue
        if out and utc_instant(out[-1][1]) == utc_instant(ts):
            out[-1] = (out[-1][0], utc_shift(ts, step))
        else:
            out.append((ts, utc_shift(ts, step)))
    return out


def lighting_window(
    first_start: datetime, now: datetime, lead_minutes: float
) -> tuple[datetime, datetime]:
    """When to light so the furnace is up to temperature as the window opens.

    Opens ``lead_minutes`` before the window and closes at its start; never
    opens before ``now``, so a window already open means "light now".
    """
    return max(utc_shift(first_start, -timedelta(minutes=lead_minutes)), now, key=utc_instant), first_start


def _scan_wood_night(
    now: datetime,
    prices: Sequence[object],
    timestamps: Sequence[datetime],
    cops: Sequence[object],
    wood_sek: float,
    n: int,
) -> tuple[int | None, bool]:
    horizon_end = utc_shift(timestamps[0], timedelta(hours=48))
    best_i: int | None = None
    best_margin = 0.0
    expensive_next = False
    pump_costs = heat_price.raw_heat_prices(prices, cops, n, cooling=False)
    for i in range(n):
        when = timestamps[i]
        if utc_instant(when) < utc_instant(now) or utc_instant(when) >= utc_instant(horizon_end):
            continue
        pump = pump_costs[i]
        if pump is None:
            continue
        margin = pump - float(wood_sek)
        hour = when.hour + when.minute / 60.0
        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:
            best_margin = margin
            best_i = i
        if when.date() > now.date() and margin < -0.05:
            expensive_next = True
    return best_i, expensive_next


def _no_advice() -> NightAdvice:
    """The advice record when there is nothing to light or skip: a fresh dict per call."""
    return {"action": "none", "text": "", "when": None, "reason": ""}


def night_advice(
    *,
    now: datetime,
    prices: Sequence[object],
    timestamps: Sequence[datetime],
    cops: Sequence[object],
    wood_sek: float,
    tank_soc: float,
) -> NightAdvice:
    """48 h light/skip advice. Advisory only — never lights the stove."""
    if wood_sek <= 0.0 or not prices or not timestamps:
        return _no_advice()
    cop_n = len(cops) if cops else len(prices)
    n = min(len(prices), len(timestamps), cop_n)
    if n <= 0:
        return _no_advice()
    best_i, expensive_next = _scan_wood_night(
        now, prices, timestamps, cops, wood_sek, n
    )
    if tank_soc < 0.4 and best_i is not None:
        stamp = timestamps[best_i]
        return {
            "action": "light",
            "text": f"light {stamp.strftime('%a %H:%M')}",
            "when": stamp.isoformat(),
            "reason": "cheap night and a low tank",
        }
    if tank_soc > 0.8 and expensive_next:
        nxt = now + timedelta(days=1)
        return {
            "action": "skip",
            "text": f"skip {nxt.strftime('%a')}",
            "when": nxt.date().isoformat(),
            "reason": "expensive next day and a full tank",
        }
    return _no_advice()


def _iso(ts: object) -> str:
    return ts.isoformat() if hasattr(ts, "isoformat") else str(ts)


def _as_dt(raw: object, stamps: Sequence[datetime]) -> datetime | None:
    if not stamps:
        return stored_instant(raw, naive_zone=None)
    ref = stamps[0]
    return comparable_ts(raw, ref, naive_zone=ref.tzinfo)


def _slot_liters_and_hours(
    slot: Any, timestamps: Sequence[datetime]
) -> tuple[float, datetime, datetime, float] | None:
    """Validated ``(liters, start, end, hours)`` for one wood slot, or ``None``."""
    if not isinstance(slot, dict):
        return None
    liters = finite_float(slot.get("liters"))
    start = _as_dt(slot.get("start"), timestamps)
    end = _as_dt(slot.get("end"), timestamps)
    if liters is None or liters <= 0.0 or start is None or end is None:
        return None
    try:
        hours = utc_elapsed_seconds(end, start) / 3600.0
    except OverflowError:
        return None
    return (liters, start, end, hours) if hours > 0.0 else None


def wood_slots_to_kw(
    slots: list[dict[str, Any]],
    timestamps: Sequence[datetime],
    dt_hours: float,
    wood_type: str,
    packing: str,
    efficiency: float,
) -> list[float]:
    """kW-thermal per step. Invalid slots or hours<=0 skipped (caller may refuse)."""
    n = len(timestamps)
    out = [0.0] * n
    step = timedelta(hours=float(dt_hours))
    step_s = step.total_seconds()
    for slot in slots:
        parsed = _slot_liters_and_hours(slot, timestamps)
        if parsed is None:
            continue
        liters, start, end, hours = parsed
        start_u, end_u = utc_instant(start), utc_instant(end)
        rate = liters_to_kwh(liters, wood_type, packing, efficiency) / hours
        for i, ts in enumerate(timestamps):
            ts_u = utc_instant(ts)
            overlap = utc_elapsed_seconds(min(ts_u + step, end_u), max(ts_u, start_u))
            out[i] += rate * max(0.0, overlap) / step_s
    return out


#: The what-if's refusals of a wood override: the answer's ``error`` code, and
#: the service's ``simulate_plan_<code>`` translation key.
INVALID_WOOD_SLOTS = "invalid_wood_slots"
WOOD_FUEL_NOT_READY = "wood_fuel_not_ready"
WOOD_SLOT_ERRORS = (INVALID_WOOD_SLOTS, WOOD_FUEL_NOT_READY)


def _wood_slots_error(slots: object, stamps: Sequence[datetime]) -> str | None:
    """:data:`INVALID_WOOD_SLOTS` or None. Empty list is allowed (no fires)."""
    if not isinstance(slots, list):
        return INVALID_WOOD_SLOTS
    if any(_slot_liters_and_hours(slot, stamps) is None for slot in slots):
        return INVALID_WOOD_SLOTS
    return None


def _wood_override_fuel(
    overrides: dict[str, Any], config: Mapping[str, Any]
) -> tuple[str, str, float, float] | None:
    """Type, packing, price, efficiency — or None when not computable."""
    cfg = EntryConfig.from_mapping(config)
    wtype = overrides.get(CONF_WOOD_TYPE, config.get(CONF_WOOD_TYPE))
    packing = overrides.get(CONF_WOOD_PACKING, config.get(CONF_WOOD_PACKING))
    price = finite_float(overrides.get(CONF_WOOD_PRICE_SEK_M3, cfg.wood_price_sek_m3))
    eff = finite_float(overrides.get(CONF_WOOD_FURNACE_EFFICIENCY, cfg.wood_furnace_efficiency))
    return _sane_fuel(wtype, packing, price, eff)


def simulate_wood_slots(
    overrides: dict[str, Any],
    config: Mapping[str, Any],
    n_steps: int,
    dt_hours: float,
    anchor: datetime,
) -> tuple[str | None, list[float] | None, float]:
    """Shadow-only wood injection. Returns (error, kw_or_None, wood_sek)."""
    if "wood_slots" not in overrides:
        return None, None, 0.0
    slots = overrides.get("wood_slots")
    stamps = utc_step_starts(anchor, n_steps, timedelta(hours=dt_hours))
    err = _wood_slots_error(slots, stamps)
    if err:
        return err, None, 0.0
    fuel = _wood_override_fuel(overrides, config)
    if fuel is None:
        return WOOD_FUEL_NOT_READY, None, 0.0
    if not isinstance(slots, list):
        return INVALID_WOOD_SLOTS, None, 0.0
    typed_slots = [slot for slot in slots if isinstance(slot, dict)]
    wtype, packing, price, eff = fuel
    kw = wood_slots_to_kw(typed_slots, stamps, dt_hours, wtype, packing, eff)
    wood_sek = price * sum(finite_float(slot.get("liters"), 0.0) for slot in typed_slots) / 1000.0
    if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):
        return INVALID_WOOD_SLOTS, None, 0.0
    return None, kw, wood_sek


def detected_wood_slots(
    timestamps: Sequence[datetime], forecast_kw: Sequence[object]
) -> list[WoodSlot]:
    """Merge consecutive steps with ``forecast_kw > 0`` into detected slots."""
    if not timestamps:
        return []
    dt = None
    if len(timestamps) >= 2:
        try:
            dt = timedelta(seconds=utc_elapsed_seconds(timestamps[1], timestamps[0]))
        except TypeError:
            dt = None
    out: list[WoodSlot] = []
    run_start = None
    n = min(len(timestamps), len(forecast_kw))
    for i in range(n):
        if finite_float(forecast_kw[i], 0.0) > 0.0:
            if run_start is None:
                run_start = i
        elif run_start is not None:
            out.append(
                {
                    "start": _iso(timestamps[run_start]),
                    "end": _iso(timestamps[i]),
                    "source": "detected",
                }
            )
            run_start = None
    if run_start is not None:
        last = timestamps[n - 1]
        end_ts = utc_shift(last, dt) if dt is not None else last
        out.append(
            {
                "start": _iso(timestamps[run_start]),
                "end": _iso(end_ts),
                "source": "detected",
            }
        )
    return out


def build_wood_fuel_view(
    config: Mapping[str, Any],
    *,
    prices: list[float],
    cops: Sequence[float],
    runs: list[bool],
    timestamps: Sequence[datetime],
    forecast_kw: list[float],
    wood_tank_temperature: float | None = None,
    comfort_min: float | None = None,
    local_tz: tzinfo | None = None,
) -> WoodFuel:
    """Ready/cheaper/slots. cheaper is False when not ready.

    ``cops`` is the per-step COP the pump buys heat at, already derated at
    the plan's space draw (``wood_fuel_from_parts``); the view only prices it.

    ``forecast_kw`` is the detector's free-heat forecast, empty while it is
    not suppressing, so detected slots exist only while it suppresses.
    ``cheaper_windows`` and the lighting window are present only while
    today has a cheaper window, so a view without one is unchanged.
    ``wood_tank_temperature`` is present only when ready and read, so the
    advisor can wait for an unread tank without altering non-wood payloads.
    """
    cfg = EntryConfig.from_mapping(config)
    wtype = config.get(CONF_WOOD_TYPE)
    packing = config.get(CONF_WOOD_PACKING)
    price = cfg.wood_price_sek_m3
    eff = cfg.wood_furnace_efficiency
    sek = None
    priced = _sane_fuel(wtype, packing, price, eff)
    if priced is not None:
        try:
            sek = wood_sek_per_kwh(priced[2], priced[0], priced[1], priced[3])
        except (KeyError, ValueError):
            sek = None
    ready = wood_fuel_ready(config)
    count = 0
    cheap: list[bool] = []
    if ready and sek is not None:
        count = cheaper_hour_count(sek, prices, cops, runs)
        if count:
            cheap = cheaper_steps(sek, prices, cops, runs)
    cheaper = count > 0
    slots = detected_wood_slots(timestamps, forecast_kw)
    view: WoodFuel = {
        "ready": ready,
        "cheaper": cheaper,
        "show_whatif": wood_furnace_on(config),
        "sek_per_kwh": sek,
        "type": wtype if wtype in WOOD_KWH_M3 else None,
        "packing": packing if packing in WOOD_KWH_M3["birch"] else None,
        # The furnace a wood type prices; an install with none publishes none, not a default.
        "efficiency": eff if wtype in WOOD_KWH_M3 else None,
        "price_sek_m3": price,
        "cheaper_hour_count": count,
        "slots": slots,
    }
    if ready and wood_tank_temperature is not None:
        view["wood_tank_temperature"] = wood_tank_temperature
    _attach_windows(view, config, timestamps, cheap, local_tz)
    _attach_night_advice(
        view,
        config,
        prices,
        timestamps,
        cops,
        sek,
        wood_tank_temperature,
        comfort_min,
    )
    return view


def _attach_windows(
    view: WoodFuel,
    config: Mapping[str, Any],
    timestamps: Sequence[datetime],
    cheap: Sequence[bool],
    local_tz: tzinfo | None,
) -> None:
    runs = cheaper_windows(timestamps, cheap, local_tz)
    if not runs:
        return

    def iso(ts: datetime) -> str:
        return _in_zone(ts, local_tz).isoformat()

    windows: list[WoodWindow] = [
        {"start": iso(start), "end": iso(end)} for start, end in runs
    ]
    lead = EntryConfig.from_mapping(config).wood_lighting_lead_minutes
    light_start, light_end = lighting_window(runs[0][0], timestamps[0], lead)
    view["cheaper_windows"] = windows
    view["lighting_start"] = iso(light_start)
    view["lighting_end"] = iso(light_end)


def _attach_night_advice(
    view: WoodFuel,
    config: Mapping[str, Any],
    prices: list[float],
    timestamps: Sequence[datetime],
    cops: Sequence[float],
    sek: float | None,
    wood_tank_temperature: float | None,
    comfort_min: float | None,
) -> None:
    if not wood_furnace_on(config) or sek is None or not prices or not timestamps:
        return
    floor = DEFAULT_MIN_TEMP if comfort_min is None else comfort_min
    soc = wood_tank_soc_from_probes(wood_tank_temperature, floor)
    if soc is None:
        return
    advice = night_advice(
        now=timestamps[0],
        prices=prices,
        timestamps=timestamps,
        cops=list(cops) if cops else [3.0] * len(prices),
        wood_sek=sek,
        tank_soc=soc,
    )
    if advice.get("action") in {"light", "skip"}:
        view["night_advice"] = advice


def wood_fuel_price(config: Mapping[str, Any]) -> Payload:
    """The payload's ``WOOD_FUEL_PRICE_KEY`` on a wood house, the price the
    saving charges (``wood_fuel_sek_per_kwh``); nothing without wood."""
    out: Payload = {}
    if wood_furnace_on(config):
        out["wood_fuel_sek_per_kwh"] = wood_fuel_sek_per_kwh(config)
    return out


def wood_fuel_from_parts(
    config: Mapping[str, Any],
    *,
    external_heat: Any,
    opt_config: Any,
    thermal_params: Any,
    tank_c: float | None,
    result: Any,
    local_tz: tzinfo,
    partload_at: PartloadAt | None = None,
) -> WoodFuel:
    """The published wood-fuel view from the coordinator's parts (#1739).

    Every input is passed by the coordinator's one call site: the external
    heat detector, the optimization and thermal parameters, the wood tank as its
    probes read it (``external_heat.wood_mean_temperature``), and the plan. Pump heat is priced at ``heat_price.space_heat_cops``, the
    COP the hybrid source sensor and the chart's space heat price read.
    Nothing reaches a private.
    ``local_tz`` has no default: without it "today" would be the UTC day.
    """
    n = len(result.timestamps) if result is not None else 0
    det = external_heat
    if result is not None and det.suppressing:
        forecast_kw = det.forecast_free_heat(
            n,
            opt_config.dt_hours,
            thermal_params.two_tank_modelled,
        )
    else:
        forecast_kw = []
    return build_wood_fuel_view(
        config,
        prices=list(result.prices) if result is not None else [],
        cops=heat_price.space_heat_cops(result, thermal_params, partload_at) if result is not None else [],
        runs=(
            list(result.heat_pump_on_schedule or []) if result is not None else []
        ),
        timestamps=list(result.timestamps) if result is not None else [],
        forecast_kw=forecast_kw,
        wood_tank_temperature=tank_c,
        comfort_min=getattr(opt_config, "min_temp", None),
        local_tz=local_tz,
    )

