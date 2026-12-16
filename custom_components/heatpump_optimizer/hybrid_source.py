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
from collections.abc import Callable, Mapping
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
)
from .inputs import UNBOUNDED
from .thermal_model import ThermalParameters
from .valve_store import SecondSource, SourceStep
from .wood_fuel import wood_furnace_on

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


@dataclass(frozen=True)
class HybridFlags:
    """The two switches. Defaults: a configured mode runs on its availability entity alone."""

    #: the source may run; off is a definite "not available"
    enabled: bool = True
    #: manual control: the mode is suspended, and the integration commands no boiler
    manual: bool = False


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


_OBSERVED: WeakKeyDictionary[Any, Observed] = WeakKeyDictionary()


def configured(config: Mapping[str, Any] | None) -> TypeGuard[Mapping[str, Any]]:
    """Whether the hybrid mode is configured on this entry."""
    return bool((config or {}).get(CONF_HYBRID_SOURCE_ENABLED))


def flags_of(coord: Any) -> HybridFlags:
    """The live flags of ``coord``; the defaults before a write or a restore."""
    return _FLAGS.get(coord, HybridFlags())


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
    return _OBSERVED.get(coord, Observed())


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
