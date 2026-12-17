"""The hybrid second heat source: its switches and store, its availability, its options' D7
refusals, the solve's source fields and the interval replay's facts.

Outside request #4001 (Markus8510), design 558aa60aa6 section 3. Pure: the
flags live in a per-coordinator side table, written only through
``coordinator.async_set_hybrid_source``; ``boost.py`` persists and restores
them with the session's other held switches, so this module reaches no
Home Assistant import. The entities are read through the caller's
``InputReader``.

The keys live in ``const.py``, all on the options flow's plumbing page. The mode,
the entity saying the source is enabled for the season, and whether it owns hot
water. Its cost per kWh of heat: a number, and an entity that wins while fresh.
Its most kW (0: uncapped), the temperature it holds its section at (0: it tops
the flow up to the curve), and the emitters' design flow-to-return spread
(design 4f7c96badd D2, D6).
"""
from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any, TypeGuard
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
    CONF_HYBRID_SOURCE_CAPACITY_KW,
    CONF_HYBRID_SOURCE_COST,
    CONF_HYBRID_SOURCE_COST_ENTITY,
    CONF_HYBRID_SOURCE_DESIGN_SPREAD,
    CONF_HYBRID_SOURCE_ENABLED,
    CONF_HYBRID_SOURCE_HOLD_TEMP,
    CONF_HYBRID_SOURCE_OWNS_DHW,
    CONF_TOPOLOGY_LAYOUT,
    DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K,
    HYBRID_SOURCE,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
    finite_float,
)
from .inputs import UNBOUNDED
from .payload import HybridSource, HybridSourceView, SpaceForecastStep
from .thermal_model import ThermalParameters, partload_factor
from .valve_store import SecondSource, SourceStep
from .wood_fuel import cheaper_steps, derated_cops, plan_partload, wood_furnace_on

#: D7: the series lift is modelled on ``single_tank_valve`` only; each other
#: layout is refused with its own error key. ``slab_shunt`` never resolves (the
#: model falls back from it), so its refusal reads the drawn key.
_LAYOUT_REFUSALS = {
    TOPOLOGY_NO_VALVE: "hybrid_needs_valve",
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: "hybrid_direct_slab",
    TOPOLOGY_TWO_TANK_4WAY: "hybrid_two_tank",
    TOPOLOGY_SLAB_SHUNT: "hybrid_slab_shunt",
}
REFUSED_WITH_WOOD = "hybrid_with_wood"

HYBRID_STORE_VERSION = 1

#: Why the source is not available this cycle (``availability_reason``).
REASON_DISABLED = "disabled"
REASON_MANUAL = "manual"
REASON_COOLING = "cooling"
REASON_OFF = "off"
REASON_UNKNOWN = "unknown"
REASON_STALE = "stale"
#: Nothing models the source under these, yet it may be heating: the
#: house-response learners idle (D8; the parent's carry r2).
_UNMODELLED = frozenset({REASON_MANUAL, REASON_UNKNOWN, REASON_STALE})

STATE_ACTIVE = "active"
STATE_STANDBY = "standby"
STATE_NO_COST = "no_cost"
STATE_REFUSED = "refused"
#: SensorDeviceClass.ENUM options for HybridSourceSensor; order is fixed.
STATES: tuple[str, ...] = (
    STATE_ACTIVE,
    STATE_STANDBY,
    STATE_NO_COST,
    REASON_DISABLED,
    REASON_MANUAL,
    REASON_COOLING,
    REASON_OFF,
    REASON_UNKNOWN,
    REASON_STALE,
    STATE_REFUSED,
)
#: Why space learning stays frozen when ``freeze_fields()["hybrid_source"]`` is True.
FREEZE_REASONS: tuple[str, ...] = (
    "delivering",
    REASON_MANUAL,
    REASON_UNKNOWN,
    REASON_STALE,
    "unreplayed",
    "refused_unmodelled",
)


@dataclass(frozen=True)
class HybridFlags:
    """The two switches. Defaults: a configured mode runs on its availability entity alone."""

    #: the source may run; off is a definite "not available"
    enabled: bool = True
    #: manual control: the mode is suspended, and the integration commands no boiler
    manual: bool = False


_DEFAULT_FLAGS = HybridFlags()
_FLAGS: WeakKeyDictionary[Any, HybridFlags] = WeakKeyDictionary()


@dataclass(frozen=True)
class Observed:
    """What the coordinator last read for the mode: the availability entity's
    reading at the last solve, and the executed interval's modelled source kWh
    and store charge kWh from its replay (``None``: not replayed). ``settled`` is
    the same for the interval the settlement closes, replayed whatever the fabric
    learners' gates, under the source its settlement opened with; read once."""

    reading: Any = None
    interval: tuple[float, float] | None = None
    settled: tuple[float, float] | None = None


_DEFAULT_OBSERVED = Observed()
_OBSERVED: WeakKeyDictionary[Any, Observed] = WeakKeyDictionary()


def configured(config: Mapping[str, Any] | None) -> TypeGuard[Mapping[str, Any]]:
    """Whether the hybrid mode is configured on this entry."""
    return bool((config or {}).get(CONF_HYBRID_SOURCE_ENABLED))


def flags_of(coord: Any) -> HybridFlags:
    """The live flags of ``coord``; the defaults before a write or a restore."""
    return _FLAGS.get(coord, _DEFAULT_FLAGS) if type(coord).__weakrefoffset__ else _DEFAULT_FLAGS


def flags_from(raw: Mapping[str, Any] | None) -> HybridFlags:
    """The stored flags; a missing, unreadable or predating field reads as its default."""
    raw = raw or {}
    enabled, manual = raw.get("enabled"), raw.get("manual")
    return HybridFlags(enabled=enabled if isinstance(enabled, bool) else True,
                       manual=manual if isinstance(manual, bool) else False)


def adopt(coord: Any, flags: HybridFlags) -> HybridFlags:
    """Publish ``flags`` as ``coord``'s live flags."""
    _FLAGS[coord] = flags
    return flags


def changed(flags: HybridFlags, enabled: bool | None, manual: bool | None) -> HybridFlags:
    """``flags`` with each given switch set; ``None`` keeps it."""
    return replace(flags, enabled=flags.enabled if enabled is None else bool(enabled),
                   manual=flags.manual if manual is None else bool(manual))


def observed(coord: Any) -> Observed:
    """``coord``'s last reading and replayed interval."""
    return _OBSERVED.get(coord, _DEFAULT_OBSERVED) if type(coord).__weakrefoffset__ else _DEFAULT_OBSERVED


def observe(coord: Any, **fields: Any) -> None:
    """Record a new reading or replayed interval for ``coord``."""
    _OBSERVED[coord] = replace(observed(coord), **fields)


def take_settled(coord: Any) -> tuple[float, float] | None:
    """``coord``'s settled interval replay, cleared: booked once, so a cycle that replays none settles none."""
    settled = observed(coord).settled
    observe(coord, settled=None)
    return settled


def refusal(config: Mapping[str, Any] | None) -> str | None:
    """D7: why a configured mode cannot run on this plant, as an error key; ``None`` where it can.

    The layout is the one the model resolves (``ThermalParameters.topology_layout``);
    the wood furnace group refuses on any. A stored mode a later change refuses is inert.
    """
    if not configured(config):
        return None
    drawn = config.get(CONF_TOPOLOGY_LAYOUT)
    layout = drawn if drawn == TOPOLOGY_SLAB_SHUNT else ThermalParameters.from_config(dict(config)).topology_layout
    return _LAYOUT_REFUSALS.get(layout) or (REFUSED_WITH_WOOD if wood_furnace_on(config) else None)


def setup_summary(config: Mapping[str, Any], label: str) -> dict[str, Any]:
    """The configured mode as ``topology.describe_setup`` publishes it, under ``label``."""
    refuse = refusal(config)
    return {
        "label": label,
        "modelled": refuse is None,
        "refusal": refuse,
        "owns_dhw": bool(config.get(CONF_HYBRID_SOURCE_OWNS_DHW)),
        "cost": finite_float(config.get(CONF_HYBRID_SOURCE_COST)),
        "cost_entity": config.get(CONF_HYBRID_SOURCE_COST_ENTITY) or None,
        "availability_entity": config.get(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY) or None,
        "capacity_kw": finite_float(config.get(CONF_HYBRID_SOURCE_CAPACITY_KW)) or 0.0,
        "hold_temp_c": finite_float(config.get(CONF_HYBRID_SOURCE_HOLD_TEMP)) or 0.0,
        "design_spread_k": finite_float(config.get(CONF_HYBRID_SOURCE_DESIGN_SPREAD)) or DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K,
    }


def offered(config: Mapping[str, Any] | None) -> TypeGuard[Mapping[str, Any]]:
    """The mode plans on this configuration: configured and allowed on its plant (D7); the
    supported-installs table's gate (``dev/audit/config/supported_installs.json``)."""
    return configured(config) and refusal(config) is None


def _finite(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def cost_per_kwh(config: Mapping[str, Any], reading: Any = None) -> float | None:
    """D6: the cost entity's value while fresh, else the entered number; ``None`` with neither
    (the mode is inert for that solve). A value below zero is no price."""
    costs = (_finite(v) for v in (reading.value if reading is not None and reading.ok else None,
                                  config.get(CONF_HYBRID_SOURCE_COST)))
    return next((cost for cost in costs if cost is not None and cost >= 0.0), None)


def source_step(config: Mapping[str, Any] | None, flags: HybridFlags, reading: Any, *, cooling: bool) -> SourceStep | None:
    """The source as the kernel takes it; ``None`` unless :func:`offered` and available on ``reading``."""
    if not offered(config) or _reason(config, flags, cooling, reading) is not None:
        return None
    return _available_step(config)


def settlement_step(config: Mapping[str, Any] | None, pending: Mapping[str, Any] | None) -> SourceStep | None:
    """The source an interval's settlement opened with (:func:`pending_settlement`): its step where
    available and priced then, ``None`` where the snapshot books no replayed kWh."""
    if not offered(config) or not pending or not pending.get("hybrid_basis"):
        return None
    if pending.get("hybrid_reason") is not None or pending.get("hybrid_cost") is None:
        return None
    return _available_step(config)


def _available_step(config: Mapping[str, Any]) -> SourceStep:
    capacity, hold = (_finite(config.get(key, 0.0)) or 0.0 for key in (CONF_HYBRID_SOURCE_CAPACITY_KW,
                                                                      CONF_HYBRID_SOURCE_HOLD_TEMP))
    return SourceStep(capacity if capacity > 0.0 else math.inf, hold if hold > 0.0 else None,
                      float(config.get(CONF_HYBRID_SOURCE_DESIGN_SPREAD, DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K)))


def _read_inputs(config: Mapping[str, Any], reader: Any) -> tuple[Any, float | None]:
    avail, priced = config.get(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY), config.get(CONF_HYBRID_SOURCE_COST_ENTITY)
    reading = reader.read_bool(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, max_age_minutes=UNBOUNDED) if avail else None
    cost = cost_per_kwh(config, reader.read(CONF_HYBRID_SOURCE_COST_ENTITY) if priced else None)
    return reading, cost


def _reading_reason(config: Mapping[str, Any], flags: HybridFlags, reading: Any, *, cooling: bool) -> str | None:
    mapped = bool(config.get(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY))
    state = None if reading is None or not reading.ok else reading.flag
    stale = False if reading is None else bool(reading.stale)
    return availability_reason(flags, cooling=cooling, mapped=mapped, state=state, stale=stale)


def forecast(config: Mapping[str, Any], flags: HybridFlags, reader: Any, n_steps: int, *,
             cooling: bool) -> tuple[dict[str, Any], Any]:
    """``ForecastSeries``' source fields for a solve, the source held across the horizon at its
    cost (D6) or none, and the availability reading they rest on. ``reader`` is an
    ``InputReader``: the availability entity is a season switch that rarely changes state, so
    its age is no staleness, as the fault flag's is not."""
    if not configured(config):
        return {}, None
    reading, cost = _read_inputs(config, reader)
    step = source_step(config, flags, reading, cooling=cooling)
    if step is None or cost is None:
        return {}, reading
    return {"second_source": SecondSource(capacity_kw=np.full(n_steps, step.capacity_kw),
                                          hold_temp_c=step.hold_temp_c, design_spread_k=step.design_spread_k),
            "source_cost": np.full(n_steps, cost)}, reading


def pending_settlement(
    config: Mapping[str, Any], flags: HybridFlags, reader: Any, *, cooling: bool,
) -> dict[str, Any]:
    """Capture interval-start hybrid availability reason, fuel price, and basis for settlement."""
    if not offered(config):
        return {}
    reading, cost = _read_inputs(config, reader)
    return {
        "hybrid_basis": True,
        "hybrid_reason": _reading_reason(config, flags, reading, cooling=cooling),
        "hybrid_cost": cost,
    }


def settled_snapshot(
    config: Mapping[str, Any],
    pending: Mapping[str, Any],
    interval: tuple[float, float] | None,
    dt_h: float,
) -> dict[str, Any]:
    """Turn interval-start capture and replayed ``(source_kwh, charged_kwh)`` into ledger snapshot."""
    if not offered(config):
        return {}
    reason = pending.get("hybrid_reason")
    if reason in (REASON_DISABLED, REASON_OFF, REASON_COOLING):
        return {"hybrid_basis": True}
    cost = pending.get("hybrid_cost")
    if reason is not None or interval is None or dt_h <= 0.0:
        return {"hybrid_basis": True, "fuel": {HYBRID_SOURCE: [None, cost]}}
    source_kwh = interval[0]
    if source_kwh <= 0.0:
        return {"hybrid_basis": True}
    return {"hybrid_basis": True, "fuel": {HYBRID_SOURCE: [source_kwh / dt_h, cost]}}


def replay_kwh(step: Callable[..., Any], model: Any, *args: Any) -> tuple[float, float]:
    """The interval replay with the source (``step(model, *args)``, the coordinator's
    ``_replay_step``, ``args[4]`` the hours): its source kWh and the kWh it charged into the
    store, where the emitters drew less than it gave (D2's negative store share)."""
    step(model, *args)
    source_kwh = model._step_source_kw * args[4]
    return source_kwh, max(0.0, source_kwh - model._step_emitter_kwh)


def payload(flags: HybridFlags) -> dict[str, bool]:
    """The stored record (``store.DOMAINS["hybrid_source"]``)."""
    return {"enabled": flags.enabled, "manual": flags.manual}


def availability_reason(
    flags: HybridFlags, *, cooling: bool, mapped: bool, state: bool | None, stale: bool
) -> str | None:
    """Why the source is not available, or ``None``: the flag AND the entity, when one is mapped.

    ``state`` is the availability entity's flag when it reads one; an
    unmapped entity means always available (D6).
    """
    if not flags.enabled:
        return REASON_DISABLED
    if flags.manual:
        return REASON_MANUAL
    if cooling:
        return REASON_COOLING
    if not mapped:
        return None
    if stale:
        return REASON_STALE
    if state is None:
        return REASON_UNKNOWN
    return None if state else REASON_OFF


def _reason(config: Mapping[str, Any], flags: HybridFlags, cooling: bool, reading: Any) -> str | None:
    """:func:`availability_reason` over the availability entity's ``InputReading`` (``read_bool``)."""
    return availability_reason(
        flags, cooling=cooling, mapped=bool(config.get(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY)),
        state=reading.flag if reading is not None and reading.ok else None,
        stale=reading is not None and reading.stale)


def freeze_fields(
    config: Mapping[str, Any] | None, flags: HybridFlags, *, cooling: bool, reading: Any = None,
    interval: tuple[float, float] | None = None,
) -> dict[str, bool]:
    """The hybrid ``learning_freeze.Facts`` fields; none with the mode unconfigured.

    ``reading`` is the availability entity's reading; a mapped entity with no
    reading is unknown, so the learners fail closed. ``interval`` is the
    executed interval's replayed (source kWh, store charge kWh); while the
    source is available and no replay exists, it may have delivered, so the
    space row fails closed too.
    """
    if not configured(config):
        return {}
    reason = _reason(config, flags, cooling, reading)
    delivered, charged = (math.inf, 0.0) if interval is None else interval
    return {
        "hybrid_source": reason in _UNMODELLED or (reason is None and delivered > 0.0),
        "hybrid_store_charge": reason is None and charged > 0.0,
        "hybrid_owns_dhw": reason is None and bool(config.get(CONF_HYBRID_SOURCE_OWNS_DHW)),
    }


def _cost_reading(config: Mapping[str, Any], reader: Any) -> Any:
    """Read the mapped cost entity if configured, else ``None``."""
    return reader.read(CONF_HYBRID_SOURCE_COST_ENTITY) if config.get(CONF_HYBRID_SOURCE_COST_ENTITY) else None


def comparison_cost(
    config: Mapping[str, Any] | None, flags: HybridFlags, reader: Any, *, cooling: bool,
) -> float | None:
    """Source cost per kWh of heat for the plan chart's third price-panel series, or ``None``."""
    if not offered(config) or not flags.enabled or flags.manual or cooling:
        return None
    cost = cost_per_kwh(config, _cost_reading(config, reader))
    return round(cost, 3) if cost is not None else None


def _cops_at_tank(
    result: Any, thermal_model: Any, humidity_of: Sequence[float | None] | None,
) -> list[float]:
    """Per-step pump COP charging the planned tank (at its charging outlet; not multiplied by watch lift)."""
    outdoor, tank_temps = list(result.outdoor_temps or ()), list(result.buffer_temp_trajectory or ())
    hum = list(humidity_of) if humidity_of is not None else [None] * len(outdoor)
    out: list[float] = []
    for i, temp in enumerate(outdoor):
        try:
            flow = float(tank_temps[i]) if i < len(tank_temps) and tank_temps[i] is not None else None
            out.append(_finite(thermal_model.marginal_cop(float(temp), "buffer", flow, hum[i] if i < len(hum) else None)) or 0.0)
        except (TypeError, ValueError):
            out.append(0.0)
    return out


def _freeze_reason(
    space_frozen: bool, refuse: str | None, avail_reason: str | None, interval: Any,
) -> str | None:
    """Why space learning stays frozen when ``hybrid_source`` freeze fact is True."""
    if not space_frozen:
        return None
    if refuse is not None:
        return FREEZE_REASONS[5]
    if avail_reason in _UNMODELLED:
        return avail_reason
    return FREEZE_REASONS[4] if interval is None else FREEZE_REASONS[0]


def _step_label(cost: float | None, pump_cost: float | None) -> str | None:
    if cost is None or pump_cost is None:
        return None
    return "source" if cost < pump_cost else ("pump" if pump_cost < cost else "equal")


def _pump_heat_costs(prices: list[Any], cops: list[float], cooling: bool) -> list[float | None]:
    if cooling:
        return [None] * len(prices)
    return [
        round(float(p) / cops[i], 3) if (i < len(cops) and cops[i] > 0.0 and p is not None) else None
        for i, p in enumerate(prices)
    ]


def _planned_pump_kwh(p_sched: list[Any], cops: list[float], dt_hours: float) -> float:
    return sum(max(0.0, float(p or 0.0)) * cops[i] * dt_hours for i, p in enumerate(p_sched) if i < len(cops))


def _fuel_cost(result: Any, cost: float | None, avail_reason: str | None) -> float | None:
    fuel_raw = getattr(result, "source_fuel_cost", None)
    if fuel_raw is not None:
        return round(float(fuel_raw), 3)
    return 0.0 if (cost is not None and avail_reason is None) else None


def _plan_metrics(
    cost: float | None, result: Any, thermal_params: Any, thermal_model: Any,
    *, cooling: bool, partload_at: Callable[[Any, float], float] | None,
    dt_hours: float, humidity_of: Sequence[float | None] | None, avail_reason: str | None,
) -> HybridSource:
    prices = list(result.prices or ())
    runs = list(result.heat_pump_on_schedule or ())
    sched = list(result.source_kw_schedule or ())
    p_sched = list(result.power_schedule or ())
    cops = derated_cops(_cops_at_tank(result, thermal_model, humidity_of), plan_partload(thermal_params, result, partload_at))
    pump_heat_cost = _pump_heat_costs(prices, cops, cooling)
    cheap = cheaper_steps(cost, prices, cops, runs) if (cost is not None and not cooling) else []
    planned_source_kwh = sum(float(x) for x in sched) * dt_hours
    pump_kwh = _planned_pump_kwh(p_sched, cops, dt_hours)
    return {
        "pump_heat_cost": pump_heat_cost,
        "cheaper_steps": cheap,
        "cheaper_hour_count": sum(cheap),
        "cheaper": bool(any(cheap)),
        "step_cheaper": [_step_label(cost, hc) for hc in pump_heat_cost],
        "planned_source_kwh": round(planned_source_kwh, 3),
        "planned_pump_heat_kwh": round(pump_kwh, 3),
        "fuel_cost": _fuel_cost(result, cost, avail_reason),
        "source_alone_cost": round((pump_kwh + planned_source_kwh) * cost, 3) if cost is not None else None,
    }


def _view_status(
    refuse: str | None, avail_reason: str | None, cost: float | None, planned_source_kwh: float,
) -> str:
    if refuse is not None:
        return STATE_REFUSED
    if avail_reason is not None:
        return avail_reason
    if cost is None:
        return STATE_NO_COST
    return STATE_ACTIVE if planned_source_kwh > 0.0 else STATE_STANDBY


def view_from_parts(
    config: Mapping[str, Any] | None, *, flags: HybridFlags, observed_state: Observed,
    cost_reading: Any = None, thermal_params: Any, thermal_model: Any, result: Any,
    cooling: bool = False, dt_hours: float = 0.25,
) -> HybridSource:
    """D9/D7 diagnostic payload block; empty when hybrid mode is unconfigured."""
    if not configured(config):
        return {}
    refuse = refusal(config)
    avail_reason = _reason(config, flags, cooling, observed_state.reading)
    cost = cost_per_kwh(config, cost_reading)
    facts = freeze_fields(config, flags, cooling=cooling, reading=observed_state.reading,
                          interval=observed_state.interval)
    space_frozen = bool(facts.get("hybrid_source"))
    metrics: HybridSource = (
        _plan_metrics(
            cost, result, thermal_params, thermal_model, cooling=cooling,
            partload_at=partload_factor, dt_hours=dt_hours, humidity_of=None,
            avail_reason=avail_reason,
        )
        if result is not None and refuse is None
        else {
            "pump_heat_cost": [], "cheaper_steps": [], "cheaper_hour_count": 0, "cheaper": False,
            "step_cheaper": [], "planned_source_kwh": 0.0, "planned_pump_heat_kwh": 0.0,
            "fuel_cost": None, "source_alone_cost": None,
        }
    )
    out: HybridSource = {
        "status": _view_status(refuse, avail_reason, cost, metrics.get("planned_source_kwh", 0.0)),
        "refusal": refuse,
        "freeze_reason": _freeze_reason(space_frozen, refuse, avail_reason, observed_state.interval),
        "space_learning_frozen": space_frozen,
        "available": refuse is None and avail_reason is None,
        "availability_reason": avail_reason,
        "enabled": flags.enabled,
        "manual": flags.manual,
        "cost_per_kwh": cost,
    }
    out.update(metrics)
    return out


def step_price_field(
    config: Mapping[str, Any] | None, flags: HybridFlags, hass: Any,
    reader_fn: Callable[..., Any], now_fn: Callable[[], Any], *, cooling: bool,
) -> SpaceForecastStep:
    """Optional ``heat_source_price`` step field for coordinator plan views."""
    if not configured(config):
        return {}
    p = comparison_cost(config, flags, reader_fn(hass, config, now=now_fn()), cooling=cooling)
    return {"heat_source_price": p} if p is not None else {}


def coordinator_payload(
    config: Mapping[str, Any] | None, *, flags: HybridFlags, observed_state: Observed,
    reader_of: Callable[[], Any], thermal_params: Any, thermal_model: Any,
    result: Any, cooling: bool = False, dt_hours: float = 0.25,
) -> HybridSourceView:
    """Optional ``hybrid_source`` payload dict entry for coordinator data dicts."""
    if not configured(config):
        return {}
    cost_rd = (reader_of().read(CONF_HYBRID_SOURCE_COST_ENTITY)
               if config.get(CONF_HYBRID_SOURCE_COST_ENTITY) else None)
    return {"hybrid_source": view_from_parts(
        config, flags=flags, observed_state=observed_state, cost_reading=cost_rd,
        thermal_params=thermal_params, thermal_model=thermal_model, result=result,
        cooling=cooling, dt_hours=dt_hours,
    )}


def sensor_value(data: Mapping[str, Any]) -> str | None:
    block = data.get("hybrid_source")
    return str(block["status"]) if isinstance(block, Mapping) and block.get("status") else None


def sensor_attrs(data: Mapping[str, Any]) -> dict[str, Any]:
    block = data.get("hybrid_source")
    return {k: v for k, v in block.items() if k != "status"} if isinstance(block, Mapping) else {}

