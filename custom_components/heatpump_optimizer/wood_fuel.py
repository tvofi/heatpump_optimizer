"""Firewood price and the cheaper-than-pump rule. Does not detect fires."""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime, timedelta, tzinfo
from itertools import zip_longest
from typing import Any

from .drift import utc_elapsed_seconds, utc_instant
from .entry_config import EntryConfig
from .const import (
    CONF_DHW_WOOD_COIL_ENABLED,
    CONF_EXTERNAL_HEAT_ENABLED,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_TOPOLOGY_LAYOUT,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_WOOD_FURNACE_EFFICIENCY,
    CONF_WOOD_FURNACE_ENABLED,
    CONF_WOOD_PACKING,
    CONF_WOOD_PRICE_SEK_M3,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TYPE,
    DEFAULT_MIN_TEMP,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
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

_HYBRID_LAYOUT_REFUSALS = {
    TOPOLOGY_NO_VALVE: "hybrid_needs_valve",
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: "hybrid_direct_slab",
    TOPOLOGY_TWO_TANK_4WAY: "hybrid_two_tank",
    TOPOLOGY_SLAB_SHUNT: "hybrid_slab_shunt",
}


def hybrid_layout_refusal(
    config: Mapping[str, Any], layout_resolved: str, wood: bool
) -> str | None:
    """D7: why a configured second heat source cannot run on ``layout_resolved`` and ``wood``."""
    drawn = config.get(CONF_TOPOLOGY_LAYOUT)
    layout = drawn if drawn == TOPOLOGY_SLAB_SHUNT else layout_resolved
    return _HYBRID_LAYOUT_REFUSALS.get(layout) or ("hybrid_with_wood" if wood else None)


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


def wood_fuel_sek_per_kwh(config: Mapping[str, Any]) -> float | None:
    """The firewood price per kWh of useful heat the saving subtracts.

    ``None`` where wood's fuel is not estimable: no complete fuel setup
    (``wood_fuel_ready``), or a missing input of the detector's free heat, the
    valve outlet and the wood-tank top probes. So is a detector switched off,
    whose free heat never leaves 0 (design verdict note w9)."""
    if not (wood_fuel_ready(config) and config.get(CONF_VALVE_OUTLET_TEMP_ENTITY)
            and config.get(CONF_WOOD_TANK_TOP_ENTITY) and _detecting(config)):
        return None
    return wood_sek_per_kwh(
        float(config[CONF_WOOD_PRICE_SEK_M3]), config[CONF_WOOD_TYPE],
        config[CONF_WOOD_PACKING], float(config[CONF_WOOD_FURNACE_EFFICIENCY]))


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
    if config.get(CONF_WOOD_TYPE) not in WOOD_KWH_M3:
        return False
    packing = config.get(CONF_WOOD_PACKING)
    if packing not in WOOD_KWH_M3["birch"]:
        return False
    try:
        price = float(config.get(CONF_WOOD_PRICE_SEK_M3) or 0.0)
        eff = float(config.get(CONF_WOOD_FURNACE_EFFICIENCY) or 0.0)
    except (TypeError, ValueError):
        return False
    return price > 0.0 and 10.0 <= eff <= 95.0


def cheaper_steps(
    wood_sek: float,
    prices: Sequence[object],
    cops: Sequence[object],
    runs: Sequence[bool],
) -> list[bool]:
    """Per step: the plan runs the pump and its heat costs more than wood's.

    ``runs`` is the plan's own on schedule (``heat_pump_on_schedule``): a
    step it calls off buys no pump heat for wood to undercut (D8-s1-01).
    A step with no usable COP is never cheaper.
    """
    out: list[bool] = []
    for price, cop, on in zip(prices, cops, runs, strict=False):
        cop_f = finite_float(cop, 0.0)
        out.append(
            bool(on)
            and cop_f > 0.0
            and wood_sek < finite_float(price, 0.0) / cop_f
        )
    return out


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
    step = timestamps[1] - timestamps[0]
    out: list[tuple[datetime, datetime]] = []
    for ts, cheap in zip(timestamps, cheaper, strict=False):
        if day(ts) != today:
            break
        if not cheap:
            continue
        if out and out[-1][1] == ts:
            out[-1] = (out[-1][0], ts + step)
        else:
            out.append((ts, ts + step))
    return out


def lighting_window(
    first_start: datetime, now: datetime, lead_minutes: float
) -> tuple[datetime, datetime]:
    """When to light so the furnace is up to temperature as the window opens.

    Opens ``lead_minutes`` before the window and closes at its start; never
    opens before ``now``, so a window already open means "light now".
    """
    return max(first_start - timedelta(minutes=lead_minutes), now), first_start


def _scan_wood_night(
    now: datetime,
    prices: Sequence[object],
    timestamps: Sequence[datetime],
    cops: Sequence[object],
    wood_sek: float,
    n: int,
) -> tuple[int | None, bool]:
    horizon_end = timestamps[0] + timedelta(hours=48)
    best_i: int | None = None
    best_margin = 0.0
    expensive_next = False
    for i in range(n):
        when = timestamps[i]
        if when < now or when >= horizon_end:
            continue
        cop = finite_float(cops[i] if i < len(cops) else 0.0, 0.0)
        if cop <= 0.0:
            continue
        pump = finite_float(prices[i], 0.0) / cop
        margin = pump - float(wood_sek)
        hour = when.hour + when.minute / 60.0
        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:
            best_margin = margin
            best_i = i
        if when.date() > now.date() and margin < -0.05:
            expensive_next = True
    return best_i, expensive_next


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
        return {"action": "none", "text": "", "when": None, "reason": ""}
    cop_n = len(cops) if cops else len(prices)
    n = min(len(prices), len(timestamps), cop_n)
    if n <= 0:
        return {"action": "none", "text": "", "when": None, "reason": ""}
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
    return {"action": "none", "text": "", "when": None, "reason": ""}


def _iso(ts: object) -> str:
    return ts.isoformat() if hasattr(ts, "isoformat") else str(ts)


def _as_dt(raw: object, stamps: Sequence[datetime]) -> datetime | None:
    if raw is None:
        return None
    if isinstance(raw, datetime):
        ts = raw
    else:
        try:
            ts = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return None
    if not stamps:
        return ts
    ref = stamps[0]
    if ts.tzinfo is None and ref.tzinfo is not None:
        return ts.replace(tzinfo=ref.tzinfo)
    if ts.tzinfo is not None and ref.tzinfo is None:
        return ts.replace(tzinfo=None)
    return ts


def wood_slots_to_kw(
    slots: list[dict[str, Any]],
    timestamps: Sequence[datetime],
    dt_hours: float,
    wood_type: str,
    packing: str,
    efficiency: float,
) -> list[float]:
    """kW-thermal per step. liters<=0 or hours<=0 skipped (caller may refuse)."""
    n = len(timestamps)
    out = [0.0] * n
    step = timedelta(hours=float(dt_hours))
    for slot in slots:
        try:
            liters = float(slot.get("liters") or 0.0)
        except (TypeError, ValueError, AttributeError):
            continue
        start = _as_dt(slot.get("start") if isinstance(slot, dict) else None, timestamps)
        end = _as_dt(slot.get("end") if isinstance(slot, dict) else None, timestamps)
        if liters <= 0.0 or start is None or end is None or end <= start:
            continue
        hours = utc_elapsed_seconds(end, start) / 3600.0
        if hours <= 0.0:
            continue
        rate = liters_to_kwh(liters, wood_type, packing, efficiency) / hours
        for i, ts in enumerate(timestamps):
            if ts < end and ts + step > start:
                out[i] += rate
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
    for slot in slots:
        if not isinstance(slot, dict):
            return INVALID_WOOD_SLOTS
        try:
            liters = float(slot.get("liters") or 0.0)
        except (TypeError, ValueError, OverflowError):
            return INVALID_WOOD_SLOTS
        start = _as_dt(slot.get("start"), stamps)
        end = _as_dt(slot.get("end"), stamps)
        if liters <= 0.0 or start is None or end is None or end <= start:
            return INVALID_WOOD_SLOTS
    return None


def _wood_override_fuel(
    overrides: dict[str, Any], config: Mapping[str, Any]
) -> tuple[str, str, float, float] | None:
    """Type, packing, price, efficiency — or None when not computable."""
    wtype = overrides.get(CONF_WOOD_TYPE, config.get(CONF_WOOD_TYPE))
    packing = overrides.get(CONF_WOOD_PACKING, config.get(CONF_WOOD_PACKING))
    try:
        price = float(
            overrides[CONF_WOOD_PRICE_SEK_M3]
            if CONF_WOOD_PRICE_SEK_M3 in overrides
            else (config.get(CONF_WOOD_PRICE_SEK_M3) or 0.0)
        )
        eff = float(
            overrides[CONF_WOOD_FURNACE_EFFICIENCY]
            if CONF_WOOD_FURNACE_EFFICIENCY in overrides
            else (config.get(CONF_WOOD_FURNACE_EFFICIENCY) or 0.0)
        )
    except (TypeError, ValueError):
        return None
    if (
        wtype not in WOOD_KWH_M3
        or packing not in WOOD_KWH_M3["birch"]
        or price <= 0.0
        or not (10.0 <= eff <= 95.0)
    ):
        return None
    return wtype, packing, price, eff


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
    stamps = [
        anchor + timedelta(hours=i * dt_hours) for i in range(n_steps)
    ]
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
            dt = timestamps[1] - timestamps[0]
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
        end_ts = last + dt if dt is not None else last
        out.append(
            {
                "start": _iso(timestamps[run_start]),
                "end": _iso(end_ts),
                "source": "detected",
            }
        )
    return out


def _cops(outdoor: Iterable[object], cop_at: Callable[[float], object]) -> list[float]:
    out: list[float] = []
    for temp in outdoor:
        if temp is None:
            out.append(0.0)
            continue
        try:
            out.append(finite_float(cop_at(finite_float(temp, 0.0)), 0.0))
        except (TypeError, ValueError):
            out.append(0.0)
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
    the plan's own draw (``wood_fuel_from_parts``); the view only prices it.

    ``forecast_kw`` is the detector's free-heat forecast, empty while it is
    not suppressing, so detected slots exist only while it suppresses.
    ``cheaper_windows`` and the lighting window are present only while
    today has a cheaper window, so a view without one is unchanged.
    """
    wtype = config.get(CONF_WOOD_TYPE)
    packing = config.get(CONF_WOOD_PACKING)
    price = finite_float(config.get(CONF_WOOD_PRICE_SEK_M3))
    eff = finite_float(config.get(CONF_WOOD_FURNACE_EFFICIENCY))
    sek = None
    if (
        wtype in WOOD_KWH_M3
        and packing in WOOD_KWH_M3["birch"]
        and price is not None
        and price > 0.0
        and eff is not None
        and 10.0 <= eff <= 95.0
    ):
        try:
            sek = wood_sek_per_kwh(price, wtype, packing, eff)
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
        "efficiency": eff,
        "price_sek_m3": price,
        "cheaper_hour_count": count,
        "slots": slots,
    }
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


def derated_cops(cops: list[float], partload: Sequence[float]) -> list[float]:
    """``cops`` times each step's part-load factor; a step past ``partload``
    (and every step, when it is empty) keeps its COP."""
    return [c * f for c, f in zip(cops, partload, strict=False)] + cops[len(partload):]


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
    thermal_model: Any,
    current_state: Any,
    result: Any,
    local_tz: tzinfo,
    partload_at: PartloadAt | None = None,
) -> WoodFuel:
    """The published wood-fuel view from the coordinator's parts (#1739).

    Every input is passed by the coordinator's one call site: the external
    heat detector, the optimization and thermal parameters, the model's COP
    curve, the thermal state and the plan. Nothing reaches a private.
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
        cops=derated_cops(
            _cops(result.outdoor_temps if result is not None else [],
                  thermal_model.compute_cop),
            plan_partload(thermal_params, result, partload_at),
        ),
        runs=(
            list(result.heat_pump_on_schedule or []) if result is not None else []
        ),
        timestamps=list(result.timestamps) if result is not None else [],
        forecast_kw=forecast_kw,
        wood_tank_temperature=getattr(current_state, "wood_tank_temperature", None),
        comfort_min=getattr(opt_config, "min_temp", None),
        local_tz=local_tz,
    )


def plan_partload(
    thermal_params: Any, result: Any, partload_at: PartloadAt | None
) -> list[float]:
    """Per step, the COP multiplier at the plan's own total draw (space plus
    hot water): a step's pump heat is bought at ``cop * partload_factor(P)``,
    so pricing it at ``cop`` alone under-prices it by up to ``d / (1 - d)``
    (R10-PARTLOAD-RESIDUE). ``partload_at`` is ``thermal_model.partload_factor``,
    passed in because ``thermal_model`` imports this module. Empty with no
    plan or no ``partload_at``; at a 0 derate every factor is exactly 1.0, so
    the default prices every step bit for bit as before."""
    if result is None or partload_at is None:
        return []
    return [
        float(partload_at(thermal_params, finite_float(p, 0.0) + finite_float(h, 0.0)))
        for p, h in zip_longest(
            result.power_schedule or [],
            getattr(result, "dhw_power_schedule", None) or [],
            fillvalue=0.0,
        )
    ]
