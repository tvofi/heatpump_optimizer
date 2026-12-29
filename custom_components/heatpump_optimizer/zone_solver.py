"""The solver's arithmetic over the zones of a house: any number of groups, or its older one or two floors.

THE FIGURES. A group may store its own day, night, lowest and highest
temperature (``zone_groups.ZoneGroupSpec``). ``own_figures`` states what those
figures decide in one solve, after the rules of a mode, and ``zone_configs``
reads them back as one configuration per group. A figure the group does not
store is not in its entry, so it follows the house, whatever writes the
house's figure later.

THE TABLE. ``zone_table`` states the house as rows, one per zone, and the cost,
the stored heat and the reference thermostat run over the rows. The rows of a
house without groups carry the parameters' own figures, and every sum keeps
the order the two-floor code had: the floats are the goldens'.

Pure: no Home Assistant import and no state. It imports neither the optimizer
nor the thermal model at runtime.
"""
from __future__ import annotations

import math
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import timedelta
from typing import TYPE_CHECKING, Any, Literal, Protocol

import numpy as np
from scipy.optimize import minimize

from . import mixing_valve
from .batchmath import rounded_hinge, row_sums
from .comfort_floor import BAND_GAP_C
from .const import ECONOMY_ABSOLUTE_FLOOR
from .emitters import circuit_nodes, floor_slabs, house_emitters, zone_heat
from .zone_groups import legacy_zone_groups, with_zone_temperatures, zone_arrays, zone_temperatures

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, _Horizon
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState
    from .zone_groups import ZoneGroupSpec

#: A comfort target, the house's one or one per zone group; and a step's
#: outdoor temperature, wind, rain and sun, as the forecast has them.
Target = float | tuple[float, ...]
StepWeather = tuple[float, float, float, float]

#: The targets a group's own day or night figure decides: the everyday, the
#: weekend and the holiday one, and what else follows the day.
_DAY_TARGETS = ("comfort_temp_day", "comfort_temp_day_weekend", "holiday_comfort_day", "target_temp")
_NIGHT_TARGETS = ("comfort_temp_night", "comfort_temp_night_weekend", "holiday_comfort_night")


def schedule_targets(config: OptimizationConfig) -> dict[str, float]:
    """Every comfort target ``config`` sets, by its field: the target, day and
    night, and the weekend and holiday overrides that replace them on their days."""
    targets = {
        "target_temp": config.target_temp,
        "comfort_temp_day": config.comfort_temp_day, "comfort_temp_night": config.comfort_temp_night,
        "comfort_temp_day_weekend": config.comfort_temp_day_weekend,
        "comfort_temp_night_weekend": config.comfort_temp_night_weekend,
        "holiday_comfort_day": config.holiday_comfort_day, "holiday_comfort_night": config.holiday_comfort_night,
    }
    return {name: value for name, value in targets.items() if value is not None}


@dataclass(frozen=True)
class ZoneComfort:
    """What a solve reads of one stored group's comfort, °C; None: the house's own."""

    group_id: str
    rooms: tuple[str, ...] = ()
    day_c: float | None = None
    night_c: float | None = None
    min_c: float | None = None
    max_c: float | None = None


def zone_comforts(groups: Iterable[ZoneGroupSpec]) -> tuple[ZoneComfort, ...]:
    return tuple(ZoneComfort(
        g.group_id, g.rooms, g.comfort_day_c, g.comfort_night_c, g.comfort_min_c, g.comfort_max_c,
    ) for g in groups)


def widened_floor(floor: float, widen_by: tuple[float, ...]) -> float:
    """``floor`` lowered by each of ``widen_by``, never below
    ``ECONOMY_ABSOLUTE_FLOOR`` and never raising one already under it (#4430)."""
    return min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by)))


def _band_edges(config: OptimizationConfig, zone: ZoneComfort) -> tuple[float, float]:
    """The lowest and highest temperature ``zone``'s figures stay inside: its
    own, and the house's for one it does not store, ``BAND_GAP_C`` from its own."""
    low, high = zone.min_c, zone.max_c
    if low is None:
        low = config.min_temp if high is None else min(config.min_temp, high - BAND_GAP_C)
    if high is None:
        high = config.max_temp if zone.min_c is None else max(config.max_temp, low + BAND_GAP_C)
    return low, high


def own_figures(
    config: OptimizationConfig, zone: ZoneComfort, away_target: float | None, widen_by: tuple[float, ...],
) -> dict[str, float]:
    """The fields of ``config`` that the figures ``zone`` stores decide, and only those.

    ``config`` holds the house's figures before any mode. The group's figure
    is kept inside its bounds. Its weekend figure and ``target_temp`` stand as
    far from the house's as its everyday figure does. A holiday figure never
    raises it. ``away_target`` then caps them all, and last ``widen_by`` lowers
    a stored minimum.

    ``mold_cap_c`` caps the mold guard's floor at the group's target before
    away, so leaving does not disarm the guard. Without a day figure it is the
    stored maximum: the guard's series arrives cut at the house's target.
    """
    low, high = zone.min_c, zone.max_c
    bottom, top = _band_edges(config, zone)

    def inside(value: float) -> float:
        return min(max(value, bottom), top)

    out: dict[str, float] = {} if low is None else {"min_temp": low}
    house = schedule_targets(config)
    for own, (everyday, weekend, holiday, *day_only) in ((zone.day_c, _DAY_TARGETS), (zone.night_c, _NIGHT_TARGETS)):
        if own is None:
            continue
        moved = own - house[everyday]
        out[everyday] = inside(own)
        if weekend in house:
            out[weekend] = inside(house[weekend] + moved)
        if holiday in house:
            out[holiday] = min(house[holiday], out[everyday])
        for name in day_only:
            out[name] = inside(house[name] + moved)
    mold_cap = out.get("target_temp", high)
    if away_target is not None:
        out = {name: min(value, away_target) for name, value in out.items()}
    if widen_by and low is not None:
        out["unwidened_min_temp"] = out["min_temp"]
        out["min_temp"] = widened_floor(out["min_temp"], widen_by)
    if high is not None:
        out["max_temp"] = high
    if mold_cap is not None:
        out["mold_cap_c"] = mold_cap
    return out


def _entries(config: OptimizationConfig) -> tuple[Mapping[str, float], ...]:
    """Each group's entry: ``solve_bands``', or without bands the one no mode touched.

    ``zone_shift_c`` has already moved ``config``'s own targets. The entry is
    taken from where they stood, because its reader adds the shift.
    """
    if config.zone_bands:
        return config.zone_bands
    if shift := config.zone_shift_c:
        stood: dict[str, Any] = {name: value - shift for name, value in schedule_targets(config).items()}
        config = replace(config, **stood)
    return tuple(own_figures(config, zone, None, ()) for zone in config.zones)


def _band(
    config: OptimizationConfig, entry: Mapping[str, float], low: float | None, high: float | None,
) -> dict[str, float | None]:
    if low is not None:
        return {
            "min_temp": entry["min_temp"], "unwidened_min_temp": entry.get("unwidened_min_temp"),
            "max_temp": max(config.max_temp, low + BAND_GAP_C) if high is None else high}
    if high is None:
        return {}
    unwidened = config.unwidened_min_temp
    return {
        "min_temp": min(config.min_temp, high - BAND_GAP_C),
        "unwidened_min_temp": None if unwidened is None else min(unwidened, high - BAND_GAP_C),
        "max_temp": high}


def _zone_fields(config: OptimizationConfig, zone: ZoneComfort, entry: Mapping[str, float]) -> dict[str, Any]:
    """The fields of ``config`` as ``zone`` reads them: the entry's figure where the group's own
    decides one, else ``config``'s inside the bounds the group stores. That clip
    comes before the shift, or it would undo a tile's degree."""
    shift, house = config.zone_shift_c, schedule_targets(config)
    low, high = entry.get("unwidened_min_temp", entry.get("min_temp")), entry.get("max_temp")

    def kept(name: str) -> float | None:
        if (value := house.get(name)) is None:
            return None
        asked = value - shift
        floor = -math.inf if low is None or name.startswith("holiday") else low
        inside = min(max(asked, floor), math.inf if high is None else high)
        return float(value if inside == asked else inside + shift)

    out: dict[str, Any] = {}
    for own, names in ((zone.day_c, _DAY_TARGETS), (zone.night_c, _NIGHT_TARGETS)):
        if own is None:
            out |= {name: kept(name) for name in names}
        else:
            out |= {name: entry[name] + shift if name in entry else None for name in names}
    out |= _band(config, entry, low, high)
    return out


def _until_return(config: OptimizationConfig) -> OptimizationConfig:
    """``config`` as it stands before a return inside the plan (``in_force_at``); without one, itself."""
    until = config.away_until
    return config if until is None else config.in_force_at(until - timedelta(days=1))


def zone_configs(config: OptimizationConfig) -> tuple[OptimizationConfig, ...]:
    """One configuration per stored group, each with the comfort that group is
    held to, a mode and an override included; ``()`` on a house without groups.
    Where the plan reaches a return, each also has its own set-back fields for
    the steps before it (``away_band``)."""
    own = tuple(replace(config, **_zone_fields(config, zone, entry)) for zone, entry in zip(config.zones, _entries(config)))
    if (gone := _until_return(config)) is config:
        return own
    return tuple(replace(after, away_band={**config.away_band, **_zone_fields(gone, zone, entry)})
                 for after, zone, entry in zip(own, config.zones, _entries(gone)))


def zone_mold_floors(config: OptimizationConfig, floors: np.ndarray | None) -> list[np.ndarray | None]:
    """The mold guard's ``floors`` per group, cut at the group's own target before away."""
    caps = [entry.get("mold_cap_c") for entry in _entries(config)]
    return [floors if floors is None or cap is None else np.minimum(floors, cap + config.zone_shift_c) for cap in caps]


def zone_away_drops(config: OptimizationConfig, house_drop: float | None) -> list[float | None]:
    """How far away lowered each group's floor, before any widening, where it
    lowered the house's by ``house_drop``; None for each while no setback is in force."""
    if house_drop is None:
        return [None] * len(config.zones)
    config = _until_return(config)

    def before(floor: float) -> float:
        return floor if floor_c is None else floor_c

    drops: list[float | None] = []
    for zone, own in zip(config.zones, zone_configs(config)):
        floor_c = zone.min_c
        after = own.min_temp if own.unwidened_min_temp is None else own.unwidened_min_temp
        house = config.min_temp if config.unwidened_min_temp is None else config.unwidened_min_temp
        top = before(house + house_drop)
        if floor_c is None and zone.max_c is not None:
            top = min(top, zone.max_c - BAND_GAP_C)
        drops.append(max(0.0, top - after))
    return drops


@dataclass(frozen=True, slots=True)
class Zone:
    """One row of the zone table. The names are its tracks in a simulated batch
    and its keys among the settlement's caps.

    Masses are kWh/K, 0 for a slab the row has not; the slab's transfer, the
    loss ``ua`` (after the learned split, before the learned scale) and each
    neighbour's exchange, by its row, are kW/K. The cost weights add up to 1
    and weigh the quadratic breach and the pull. ``exposure`` is the row's part
    of the wind and rain the house stands in.
    """

    air: str
    air_cap: str
    slab: str | None
    air_mass: float
    slab_mass: float
    slab_transfer: float
    ua: float
    cost_weight: float
    solar_share: float
    gain_share: float
    exposure: float
    neighbours: tuple[tuple[int, float], ...]


_ZONE_TABLE_MEMO: list[Any] = [None, ()]


def zone_table(p: ThermalParameters) -> tuple[Zone, ...]:
    key = (p.zone_groups, tuple(p.zone_heat_losses) if p.nzone_active else (), p.two_zone_enabled, p.room_thermal_mass,
           floor_slabs(p), p.heat_loss_coefficient, p.slab_heat_transfer, p.upper_floor_thermal_mass,
           p.lower_floor_thermal_mass, p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned,
           p.radiator_power_fraction, p.solar_upper_fraction, p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_fed_direct, p.upper_slab_fit, p.upper_floor_emitter, p.lower_floor_emitter)
    if key == _ZONE_TABLE_MEMO[0]:
        cached: tuple[Zone, ...] = _ZONE_TABLE_MEMO[1]
        return cached
    groups = p.zone_groups or legacy_zone_groups(p)
    arrays = zone_arrays(groups)
    neighbours = [tuple((j, g) for j, g in enumerate(row) if g != 0.0) for row in arrays.conductance.tolist()]
    if p.nzone_active:
        table = tuple(Zone(f"air:{g.group_id}", f"air:{g.group_id}", f"slab:{g.group_id}" if slab else None,
                           g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k, g.slab_transfer_kw_per_k if slab else 1.0,
                           ua, area, solar, area, g.exposure_factor, near)
                      for g, slab, ua, area, solar, near in zip(
                          groups, arrays.is_slab.tolist(), p.zone_heat_losses, arrays.area_share.tolist(), arrays.solar_share.tolist(), neighbours))
    else:
        names, losses = (("upper", "lower"), (p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned)) if p.two_zone_enabled else (("room",), (p.heat_loss_coefficient,))
        table = tuple(Zone(name, "room", slab.cap if slab is not None else None, g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k,
                           slab.transfer if slab is not None else 1.0, ua, 1.0 / len(groups), g.solar_share, g.area_share, g.exposure_factor, near)
                      for name, g, slab, ua, near in zip(names, groups, floor_slabs(p), losses, neighbours))
    _ZONE_TABLE_MEMO[:] = [key, table]
    return table


def per_zone(target: Target, zones: Sequence[Zone]) -> tuple[float, ...]:
    return target if isinstance(target, tuple) else (target,) * len(zones)


def zone_state(p: ThermalParameters, state: ThermalState) -> tuple[list[float], list[float]]:
    """Each row's air and slab temperature in ``state``; a row without a slab repeats a figure nothing reads."""
    if p.nzone_active:
        air, slab = zone_temperatures(p, state)
        return air.tolist(), slab.tolist()
    air_c = [state.upper_floor_temperature, state.lower_floor_temperature] if p.two_zone_enabled else [state.room_temperature]
    slabs = floor_slabs(p)
    return air_c, list(circuit_nodes(slabs, state))


def zone_room_heat(zones: Sequence[Zone], columns: Sequence[float]) -> tuple[float, ...]:
    """The rooms' own heat per row, kW: a figure per row as given, and two
    floors' over another number of rows summed and shared by area."""
    if len(columns) == len(zones):
        return tuple(columns)
    total = 0.0
    for kw in columns:
        total = total + kw
    return tuple(total * zone.gain_share for zone in zones)


def _exchange_kw(zone: Zone, own: float, air: Sequence[float]) -> float:
    """What the other rows give this one at ``air`` when it stands at ``own``, kW."""
    gained = 0.0
    for j, conductance in zone.neighbours:
        gained = gained + conductance * (air[j] - own)
    return gained


def comfort_terms(
    air: np.ndarray, comfort: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    zones: Sequence[Zone], weight: float, prices: tuple[float, float], width: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """The breach penalty and the pull to the target of ``[B, K, n]`` air, one entry per plan.

    ``comfort`` is the target, the floor, the ceiling and the pull's band,
    ``[K, n]`` or one series for every row. ``prices`` is what a kelvin-step
    under the floor, beside its square, and a full band off the target cost; ``width`` rounds the
    bounds' corners (``batchmath.rounded_hinge``). A kelvin over the ceiling costs half the square of one
    under the floor, and no linear price. The quadratic breach
    and the pull are averaged by the rows' cost weights. The linear price is
    not: a small cold room pays it whole. The additions run left to right in
    the rows' order, which the two floors' floats need.
    """
    target, low, high, band = (np.broadcast_to(np.asarray(x, dtype=float), (air.shape[1], air.shape[2])) for x in comfort)
    breach_price, pull = prices
    plans, _, n = air.shape
    half = 0.5 * max(width, 0.0)
    # Keep both scratch buffers below glibc's mmap threshold (~96 KB at n=96) and inside L2 cache.
    chunk = max(1, 12288 // max(n, 1))
    buf, tmp = np.empty((min(plans, chunk), n)), np.empty((min(plans, chunk), n))
    quadratic, linear, near = np.zeros(plans), np.zeros(plans), np.zeros(plans)
    for k, zone in enumerate(zones):
        low_k, high_k, target_k, band_k = low[k], high[k], target[k], band[k]
        w_q = zone.cost_weight
        for start in range(0, plans, chunk):
            stop = min(plans, start + chunk)
            span = stop - start
            ak = air[start:stop, k, :]
            b, t = buf[:span], tmp[:span]
            np.subtract(low_k, ak, out=b)
            if not np.all(b <= -half):
                rounded_hinge(b, width, t, b)
                linear[start:stop] += row_sums(t)
                np.multiply(t, t, out=t)
                quadratic[start:stop] += w_q * row_sums(t) * 10.0
            np.subtract(ak, high_k, out=b)
            if not np.all(b <= -half):
                rounded_hinge(b, width, t, b)
                np.multiply(t, t, out=t)
                quadratic[start:stop] += w_q * row_sums(t) * 5.0
            np.subtract(ak, target_k, out=b)
            np.divide(b, band_k, out=b)
            np.multiply(b, b, out=b)
            near[start:stop] += w_q * row_sums(b)
    return weight * quadratic + weight * linear * breach_price, pull * weight * near


def stores(zones: Sequence[Zone]) -> list[tuple[float, str, str]]:
    return [(z.air_mass, z.air, z.air_cap) for z in zones] + [
        (z.slab_mass, z.slab, z.slab) for z in zones if z.slab is not None]


def stored_heat_kwh(p: ThermalParameters, state: ThermalState, caps: Mapping[str, float]) -> float:
    """The building's heat in ``state``, each store no warmer than its cap: the slabs, then the airs."""
    zones = zone_table(p)
    air, slab = zone_state(p, state)

    def capped(value: float, key: str) -> float:
        cap = caps.get(key)
        return value if cap is None else min(value, cap)

    total = 0.0
    for zone, value in zip(zones, slab):
        if zone.slab is not None:
            total = total + zone.slab_mass * capped(value, zone.slab)
    for zone, value in zip(zones, air):
        total = total + zone.air_mass * capped(value, zone.air_cap)
    return total


def named_tracks(p: ThermalParameters, tracks: Mapping[str, Any]) -> Mapping[str, Any]:
    """``simulate_trajectory_batch``'s tracks, the groups' own under their rows' names as well."""
    if not p.nzone_active:
        return tracks
    named = dict(tracks)
    for k, zone in enumerate(zone_table(p)):
        named[zone.air] = tracks["zone_air"][:, k]
        if zone.slab is not None:
            named[zone.slab] = tracks["zone_slab"][:, k]
    return named


def zone_caps(
    p: ThermalParameters, target: Target, out_mean: float, room_kw: Sequence[float] | None = None,
) -> dict[str, float]:
    """The temperature past which each row's air and slab hold no useful heat.

    The air's is its own target. A slab has to run above its room to heat it,
    so its cap is the temperature that sustains the row's own target at
    ``out_mean``, the heat its neighbours take included. The store water that
    feeds it is the upper bound: a weak slab transfer raises the cap without
    limit, to a heat no slab can hold (#87).
    """
    zones = zone_table(p)
    targets = per_zone(target, zones)
    room = None if room_kw is None else zone_room_heat(zones, room_kw)
    caps: dict[str, float] = {}
    for k, (zone, own) in enumerate(zip(zones, targets)):
        caps[zone.air_cap] = own
        if zone.slab is None:
            continue
        need = (zone.ua * p.house_heat_loss_scale * (own - out_mean) - p.internal_gains * zone.gain_share
                - _exchange_kw(zone, own, targets))
        if room is not None:
            need -= max(0.0, room[k])
        caps[zone.slab] = min(own + max(0.0, need) / zone.slab_transfer, p.buffer_max_temp)
    return caps


def demand_terms(
    model: ThermalModel, zones: Sequence[Zone], wind: float, rain: float, sun: float,
) -> list[tuple[float, float, float]]:
    """``(u, a, b)`` per row: its steady need at ``T``, exchange aside, is ``u*(T - out) - a - b`` kW."""
    solar, gains = model.compute_solar_gain(sun), model.params.internal_gains
    return [(
        model.effective_heat_loss_coefficient(zone.ua, wind * zone.exposure, rain * zone.exposure),
        solar * zone.solar_share, gains * zone.gain_share,
    ) for zone in zones]


def thermostat_demand_kw(
    model: ThermalModel, state: ThermalState, target: Target, weather: StepWeather, dt: float,
) -> float:
    """The heat a thermostat's emitters need this step, summed over the rows, kW.

    A row with a direct emitter reaches its air within the step, so its need
    is met directly, the pull-back on any drift included. A slab is driven to
    the temperature that sustains its room and charged over the step. One
    control cannot hold every row exactly, which is true of the real system
    as well: the sum is what an outdoor-reset curve on one valve would ask.
    """
    p = model.params
    zones = zone_table(p)
    out, *sky = weather
    air, slab = zone_state(p, state)
    total = 0.0
    for k, (zone, own, (u, a, b)) in enumerate(zip(zones, per_zone(target, zones), demand_terms(model, zones, *sky))):
        need = u * (own - out) - a - b - _exchange_kw(zone, air[k], air)
        if zone.slab is None:
            need = need + zone.air_mass * (own - air[k]) / dt
        else:
            goal = own + max(0.0, need) / zone.slab_transfer + 2.0 * (own - air[k])
            need = zone.slab_transfer * (slab[k] - air[k]) + zone.slab_mass * (goal - slab[k]) / dt
        total = total + max(0.0, need)
    return total


def shortfall_kw(
    model: ThermalModel, target: Target, air: tuple[Sequence[float], Sequence[float]], weather: StepWeather,
    room_kw: Sequence[float] | None,
) -> float:
    """The heat a plan left out by standing under ``target`` this step, kW.

    ``air`` is the zones' temperatures at the step's two ends, and a zone's
    share is its steady need at its target less that at their midpoint. The
    groups are all judged; a house without groups by its slab-fed zone alone,
    as its published history has been.
    """
    zones = zone_table(model.params)
    out, *sky = weather
    room = (0.0,) * len(zones) if room_kw is None else zone_room_heat(zones, room_kw)
    judged = range(len(zones)) if model.params.nzone_active else range(len(zones) - 1, len(zones))
    terms, targets = demand_terms(model, zones, *sky), per_zone(target, zones)
    short = 0.0
    for k, before, after in zip(judged, *air):
        u, a, b = terms[k]
        asked = u * (targets[k] - out) - a - b - room[k]
        given = u * (0.5 * (before + after) - out) - a - b - room[k]
        short = short + (max(asked, 0.0) - max(given, 0.0))
    return short


def held_zones(
    model: ThermalModel, state: ThermalState, weather: StepWeather, target: Target,
) -> ThermalState:
    """``state`` with every row's air at its ``target`` and its slab at the
    temperature that delivers the row's steady need there, its exchange with
    the others included: the cascade's own slab target with no pull-back."""
    p = model.params
    zones = zone_table(p)
    out, *sky = weather
    air = per_zone(target, zones)
    parts: tuple[float, ...] = (1.0,) * len(zones)
    if not p.nzone_active and not (house := house_emitters(p)).alone:
        parts = tuple(1.0 - a / kw if kw else 1.0 for kw, a in zip(*zone_heat(house, [c.share for c in house.circuits])))
    slab = [
        own + max(0.0, u * (own - out) - a - b - _exchange_kw(zone, own, air)) * part / zone.slab_transfer
        if zone.slab is not None else own
        for zone, own, part, (u, a, b) in zip(zones, air, parts, demand_terms(model, zones, *sky))]
    if p.nzone_active:
        return with_zone_temperatures(p, state, np.array(air), np.array(slab))
    return replace(
        state, room_temperature=air[0], upper_floor_temperature=air[0], lower_floor_temperature=air[0],
        slab_temperature=slab[-1])


def own_temperatures(p: ThermalParameters, held: ThermalState) -> Target:
    return tuple(zone_state(p, held)[0]) if p.nzone_active else held.room_temperature


def steady_loss_kw(p: ThermalParameters, target: Target, out_mean: Any) -> Any:
    if isinstance(target, tuple):
        lost = 0.0
        for zone, own in zip(zone_table(p), target):
            lost = lost + zone.ua * p.house_heat_loss_scale * (own - out_mean)
        return lost
    return p.house_heat_loss_base * p.house_heat_loss_scale * (target - out_mean)


def ua_mean(p: ThermalParameters, target: Target) -> float:
    """``target`` as one figure for the house: its groups' weighed by their loss."""
    if not isinstance(target, tuple):
        return target
    losses = [zone.ua for zone in zone_table(p)]
    return sum(ua * own for ua, own in zip(losses, target)) / sum(losses)


def _binding(air: np.ndarray, floors: np.ndarray) -> np.ndarray:
    return np.argmin(air[:, 1:] - floors, axis=0)


def binding_room(air: np.ndarray, floors: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The binding group's temperature, ``[n + 1]``, and its floor, ``[n]``, of
    ``[K, n + 1]`` air and ``[K, n]`` floors."""
    group = _binding(air, floors)
    steps = np.arange(group.size)
    return np.concatenate([air[group[:1], 0], air[group, steps + 1]]), floors[group, steps]


def binding_view(h: _Horizon, air: np.ndarray) -> _Horizon:
    group = _binding(air, h.temp_min_bounds)
    steps = np.arange(group.size)

    def bound(series: np.ndarray) -> np.ndarray:
        picked: np.ndarray = series[group, steps]
        return picked

    def bound_if(series: np.ndarray | None) -> np.ndarray | None:
        return None if series is None else bound(series)

    return replace(
        h, comfort_targets=bound(h.comfort_targets), temp_min_bounds=bound(h.temp_min_bounds),
        temp_max_bounds=bound(h.temp_max_bounds), away_floor_drops=bound_if(h.away_floor_drops),
        room_lifts=bound_if(h.room_lifts))


# ---------------------------------------------------------------------------
# Helpers extracted from optimizer.py (R13-NZONE-P4 budget payment)
# ---------------------------------------------------------------------------


def zone_trajectories(
    zone_temps: Mapping[str, list[float]], two_zone: bool, upper: list[float], lower: list[float],
) -> tuple[list[float], list[float]] | None:
    """The (upper, lower) floor trajectories, or None on one zone or zone groups."""
    if zone_temps or not (two_zone and upper and lower):
        return None
    return upper, lower


def zone_temps_map(
    groups: Sequence[ZoneGroupSpec], walk: tuple[np.ndarray, np.ndarray] | None,
) -> dict[str, list[float]]:
    """Map each group id to its simulated air temperature series, empty without groups."""
    if walk is None:
        return {}
    return {group.group_id: air for group, air in zip(groups, walk[0].tolist())}


def zone_target(nzone_active: bool, config: OptimizationConfig) -> Target:
    """The comfort target: the house's, or with zone groups each group's own."""
    if not nzone_active:
        return config.target_temp
    return tuple(own.target_temp for own in zone_configs(config))


def zone_comfort_bounds(
    config: OptimizationConfig,
    steps: list[tuple[float, Any]],
    n_steps: int,
    min_temp_margins: np.ndarray | None,
    min_temp_floors: np.ndarray | None,
    zone_lifts: np.ndarray | None,
    bounds_fn: Callable[..., tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]],
    padded_fn: Callable[[np.ndarray, int], np.ndarray],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
    """Per-group ``[K, n]`` comfort targets, floors, ceilings and lifts."""
    margins = np.zeros(n_steps) if min_temp_margins is None else padded_fn(min_temp_margins, n_steps)
    targets, lows, highs, lifts = zip(*(
        bounds_fn(
            own, steps, min_temp_margins if zone_lifts is None else margins + zone_lifts[k], mold,
            None if zone_lifts is None else zone_lifts[k])
        for k, (own, mold) in enumerate(zip(zone_configs(config), zone_mold_floors(config, min_temp_floors)))))
    return np.array(targets), np.array(lows), np.array(highs), None if lifts[0] is None else np.array(lifts)


def simulate_zone_walk(
    model: ThermalModel,
    initial_state: ThermalState,
    heat_power: np.ndarray,
    weather: Any,
    dt_hours: float,
    valve_targets: Any,
    step_hours: Any,
) -> tuple[np.ndarray, np.ndarray] | None:
    """The groups' air and slab under a shipped plan, ``[K, n + 1]`` each,
    from the one-row batch its objective scores; None without groups."""
    if not model.params.nzone_active:
        return None
    rows = model.simulate_trajectory_batch(
        initial_state, heat_power[None], weather,
        dt_hours=dt_hours, valve_targets=valve_targets, step_hours=step_hours)
    return rows["zone_air"][0], rows["zone_slab"][0]


# ---------------------------------------------------------------------------
# Stage B: Joint (P, u) Optimizer, Blocking, C3/C9/C14 & Slow-Device Envelope
# ---------------------------------------------------------------------------

CONTROL_MODE_MONITOR: Literal["monitor"] = "monitor"
CONTROL_MODE_CLIMATE: Literal["climate"] = "climate"
CONTROL_MODE_VALVE: Literal["valve"] = "valve"
CLOSED_THERMOSTAT_PART = 0.1
VALVE_BLOCK_MINUTES = 30.0
MIN_FLOW_FLOOR_FRAC = 0.25
MIN_FLOW_DELTA_T_FLOOR_K = 5.0
DEFAULT_MAX_OUTLET_C = 55.0
DEFAULT_TRV_BAND_K = 2.0
DEFAULT_GIL_YIELD_EVERY = 25
DEFAULT_GIL_YIELD_S = 0.002
DEFAULT_GIL_YIELD_MIN_ZONES = 8
_LIFT_BISECTIONS = 40
_FLOOR_TOL = 1e-12


class AdjointObjective(Protocol):
    """Consistent C1-smooth ``(J_tilde, grad_P, grad_u)`` plus sharp ``J`` (``zone_adjoint.py``)."""

    def value_and_grad(self, power: np.ndarray, u_full: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
        ...

    def sharp_value(self, power: np.ndarray, u_full: np.ndarray) -> float:
        ...


@dataclass(frozen=True, slots=True)
class ZoneControlSpec:
    """Per-zone actuator metadata matching Revision 2 §6.1 ``ZoneActuationSlot``."""

    group_id: str
    control_mode: Literal["monitor", "climate", "valve"] = CONTROL_MODE_MONITOR
    min_flow_share: float = 0.0
    min_setpoint_c: float = 15.0
    max_setpoint_c: float = 25.0
    step_c: float = 0.5
    deadband_c: float = 0.5
    override_hold_minutes: int = 120
    trv_proportional_band_k: float = DEFAULT_TRV_BAND_K
    closed_leak_part: float = CLOSED_THERMOSTAT_PART
    silent: bool = False
    multi_room: bool = False
    shadow_ready: bool = True
    climate_entity: str | None = None
    valve_entity: str | None = None
    trv_temp_c: float | None = None


@dataclass(frozen=True, slots=True)
class JointSolveBudget:
    """Execution envelope matching ``work.py`` slow-device guard & D9 Pi 4 budgets."""

    maxfun: int = 200
    maxiter: int = 60
    polish_maxiter: int = 10
    wall_budget_s: float = 30.0
    gil_yield_every: int = DEFAULT_GIL_YIELD_EVERY
    gil_yield_s: float = DEFAULT_GIL_YIELD_S
    gil_yield_min_zones: int = DEFAULT_GIL_YIELD_MIN_ZONES
    min_wall_remaining_s: float = 0.05


@dataclass(frozen=True, slots=True)
class GateDecision:
    """D12/E8 eligibility result for Stage B joint ``(P, u)`` optimization."""

    active: bool
    reason: str | None
    active_indices: tuple[int, ...]
    silent_indices: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class JointSolveResult:
    """Output of :func:`solve_joint_nzone`, guaranteeing ``objective_value <= baseline_objective``."""

    power_schedule: np.ndarray
    valve_open: np.ndarray
    valve_blocks: np.ndarray
    objective_value: float
    baseline_objective: float
    accepted: bool
    fallback_reason: str | None
    c9_lifted: bool
    c14_shift_delta_k: float
    evaluations: int
    iterations: int
    elapsed_s: float
    gil_yields: int
    status: str

    def valve_schedule_map(self, group_ids: Sequence[str]) -> dict[str, list[float]]:
        """Per-group opening schedule when Stage B beat Stage A; empty dict otherwise."""
        if not self.accepted:
            return {}
        return {gid: self.valve_open[:, k].tolist() for k, gid in enumerate(group_ids)}


@dataclass(frozen=True, slots=True)
class ZoneStageBInputs:
    """Optional Stage B inputs carried on a solve horizon."""

    adjoint: AdjointObjective
    controls: Sequence[ZoneControlSpec] | None = None
    budget: Any | None = None
    cooling_active: bool = False
    has_bypass_loop: bool = False
    wanted_temps_by_zone: Sequence[Sequence[float]] | None = None
    max_temps_by_zone: Sequence[float] | None = None
    u_init_alt: np.ndarray | None = None


class _StopForBudget(Exception):
    """Internal sentinel halting L-BFGS-B cleanly when the budget envelope expires."""


def _mode_literal(raw: Any) -> Literal["monitor", "climate", "valve"]:
    if raw == CONTROL_MODE_CLIMATE:
        return CONTROL_MODE_CLIMATE
    if raw == CONTROL_MODE_VALVE:
        return CONTROL_MODE_VALVE
    return CONTROL_MODE_MONITOR


def control_specs_from_groups(groups: Sequence[Any]) -> tuple[ZoneControlSpec, ...]:
    """Read optional ``actuation_slot`` bindings (P1) without requiring them on R12 specs."""
    specs: list[ZoneControlSpec] = []
    for group in groups:
        slot = getattr(group, "actuation_slot", None)
        multi = len(getattr(group, "rooms", ())) > 1
        if slot is None:
            specs.append(ZoneControlSpec(group_id=str(group.group_id), multi_room=multi))
            continue
        specs.append(ZoneControlSpec(
            group_id=str(group.group_id),
            control_mode=_mode_literal(getattr(slot, "control_mode", CONTROL_MODE_MONITOR)),
            min_flow_share=float(getattr(slot, "min_flow_share", 0.0)),
            min_setpoint_c=float(getattr(slot, "min_setpoint_c", 15.0)),
            max_setpoint_c=float(getattr(slot, "max_setpoint_c", 25.0)),
            step_c=float(getattr(slot, "step_c", 0.5)),
            deadband_c=float(getattr(slot, "deadband_c", 0.5)),
            override_hold_minutes=int(getattr(slot, "override_hold_minutes", 120)),
            trv_proportional_band_k=float(getattr(slot, "trv_proportional_band_k", DEFAULT_TRV_BAND_K)),
            multi_room=multi,
            climate_entity=getattr(slot, "climate_entity", None),
            valve_entity=getattr(slot, "valve_entity", None),
        ))
    return tuple(specs)


def _read_env_field(envelope: Any, *names: str) -> Any:
    for name in names:
        if isinstance(envelope, Mapping) and name in envelope and envelope[name] is not None:
            return envelope[name]
        val = getattr(envelope, name, None)
        if val is not None:
            return val
    return None


def _bounded_int(raw: Any, default: int) -> int:
    if raw is None:
        return default
    return max(0, int(raw))


def _bounded_float(raw: Any, default: float) -> float:
    if raw is None:
        return default
    val = float(raw)
    return max(0.0, val) if math.isfinite(val) else default


def budget_from_envelope(
    envelope: Any | None = None,
    *,
    base: JointSolveBudget | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> JointSolveBudget:
    """Adapt a ``work.py`` slow-device budget envelope (object or mapping) into :class:`JointSolveBudget`."""
    ref = JointSolveBudget() if base is None else base
    if isinstance(envelope, JointSolveBudget):
        return envelope
    if envelope is None:
        return ref
    wall = _bounded_float(_read_env_field(envelope, "wall_budget_s", "budget_s", "deadline_s"), ref.wall_budget_s)
    if (deadline := _read_env_field(envelope, "deadline")) is not None and math.isfinite(float(deadline)):
        wall = min(wall, max(0.0, float(deadline) - clock()))
    return replace(
        ref,
        maxfun=_bounded_int(_read_env_field(envelope, "maxfun"), ref.maxfun),
        maxiter=_bounded_int(_read_env_field(envelope, "maxiter"), ref.maxiter),
        polish_maxiter=_bounded_int(_read_env_field(envelope, "polish_maxiter"), ref.polish_maxiter),
        wall_budget_s=wall,
        gil_yield_every=_bounded_int(_read_env_field(envelope, "gil_yield_every"), ref.gil_yield_every),
        gil_yield_s=_bounded_float(_read_env_field(envelope, "gil_yield_s"), ref.gil_yield_s),
    )


def valve_block_map(n_steps: int, dt_hours: float) -> tuple[np.ndarray, int]:
    """Map ``n_steps`` horizon steps onto ``dt_valve = max(dt_hours, 30 min)`` control blocks."""
    if n_steps <= 0:
        return np.empty(0, dtype=np.intp), 0
    steps_per_block = max(1, math.ceil((VALVE_BLOCK_MINUTES / 60.0) / max(dt_hours, 1e-9) - 1e-12))
    n_ctrl = math.ceil(n_steps / steps_per_block)
    block_of = np.minimum(np.arange(n_steps, dtype=np.intp) // steps_per_block, n_ctrl - 1)
    return block_of, n_ctrl


def expand_valve_blocks(u_blocks: np.ndarray, block_of: np.ndarray) -> np.ndarray:
    """Expand ``[n_ctrl, ...]`` blocked valve controls to ``[n_steps, ...]``."""
    return np.asarray(u_blocks[block_of], dtype=np.float64)


def reduce_valve_grad(grad_u_full: np.ndarray, block_of: np.ndarray, n_ctrl: int) -> np.ndarray:
    """Exact transpose of :func:`expand_valve_blocks`: sum step gradients per block."""
    out = np.zeros((n_ctrl, *grad_u_full.shape[1:]), dtype=np.float64)
    if grad_u_full.shape[0] > 0 and n_ctrl > 0:
        np.add.at(out, block_of, grad_u_full)
    return out


def trv_opening_from_ceiling(ceiling_c: float, trv_temp_c: float, band_k: float = DEFAULT_TRV_BAND_K) -> float:
    """Single consistent TRV opening law (§6.2) anchored on the TRV's own temperature."""
    band = max(band_k, 1e-6)
    return min(1.0, max(0.0, (ceiling_c - trv_temp_c) / band + 0.5))


def trv_ceiling_from_opening(
    opening: float, trv_temp_c: float, lo_c: float, hi_c: float,
    band_k: float = DEFAULT_TRV_BAND_K, step_c: float = 0.5,
) -> float:
    """Inverse TRV ceiling command (§6.2), clipped to ``[lo_c, hi_c]`` and quantized to ``step_c``."""
    raw = min(max(trv_temp_c + (opening - 0.5) * max(band_k, 1e-6), lo_c), hi_c)
    if step_c <= 0.0:
        return float(raw)
    snapped = round(raw / step_c) * step_c
    return float(min(max(snapped, lo_c), hi_c))


def c3_opening_bounds(
    control: ZoneControlSpec,
    wanted_temps_c: Sequence[float] | None,
    trv_temp_c: float | None = None,
    max_temp_c: float | None = None,
) -> tuple[float, float]:
    """C3 safe lower/upper opening bounds: never hold a room below its day-max wanted + half band."""
    band = max(control.trv_proportional_band_k, 1e-6)
    trv = control.trv_temp_c if trv_temp_c is None else trv_temp_c
    if trv is None or not math.isfinite(trv) or not wanted_temps_c:
        return 0.0, 1.0
    t_lo = max(control.min_setpoint_c, max(wanted_temps_c) + 0.5 * band)
    t_hi = control.max_setpoint_c if max_temp_c is None else min(control.max_setpoint_c, max_temp_c)
    t_lo = min(t_lo, t_hi)
    cmd_lo = trv_ceiling_from_opening(trv_opening_from_ceiling(t_lo, trv, band), trv, t_lo, t_hi, band, control.step_c)
    return trv_opening_from_ceiling(cmd_lo, trv, band), 1.0


def physical_min_flow_ratio(
    min_electrical_power_kw: float,
    cop_nominal: float,
    ua_total_kw_k: float,
    pump_max_outlet_c: float | None,
    air_ref_c: float,
) -> float:
    """Physics-derived hydraulic minimum-flow floor ratio ``rho_min_flow`` (§6.3)."""
    if ua_total_kw_k <= 0.0:
        return 1.0
    q_min_th = max(0.0, min_electrical_power_kw) * max(0.0, cop_nominal)
    out_max = DEFAULT_MAX_OUTLET_C if pump_max_outlet_c is None else pump_max_outlet_c
    delta_t = max(out_max - air_ref_c, MIN_FLOW_DELTA_T_FLOOR_K)
    return min(1.0, max(MIN_FLOW_FLOOR_FRAC, q_min_th / (ua_total_kw_k * delta_t)))


def _meets_min_flow(
    u: np.ndarray,
    ua_open: np.ndarray,
    closed_leak: np.ndarray,
    shares: np.ndarray,
    silent_mask: np.ndarray,
    rho_min_flow: float,
    ua_total: float,
    check_shares: bool,
) -> bool:
    u_eff = np.where(silent_mask, 0.0, u)
    if check_shares and float(np.sum(shares * u_eff)) < 1.0 - _FLOOR_TOL:
        return False
    if rho_min_flow <= 0.0 or ua_total <= 0.0:
        return True
    ua_active = float(np.sum(np.where(silent_mask, 0.0, ua_open * (closed_leak + (1.0 - closed_leak) * u))))
    return ua_active >= rho_min_flow * ua_total - _FLOOR_TOL


def enforce_min_flow_lift(
    u_step: np.ndarray,
    ua_open: np.ndarray,
    closed_leak: np.ndarray,
    min_flow_shares: np.ndarray,
    controlled_mask: np.ndarray,
    silent_mask: np.ndarray,
    rho_min_flow: float,
    trv_bands_k: np.ndarray,
    *,
    has_bypass_loop: bool = False,
    u_upper: np.ndarray | None = None,
) -> tuple[np.ndarray, float]:
    """Lift all non-silent controlled rooms by the smallest common ``dT_lift`` satisfying C9 and ``rho_min_flow``."""
    u = np.asarray(u_step, dtype=np.float64).copy()
    if has_bypass_loop:
        return u, 0.0
    ua_total = float(np.sum(ua_open))
    check_shares = float(np.sum(min_flow_shares)) > 0.0
    if _meets_min_flow(u, ua_open, closed_leak, min_flow_shares, silent_mask, rho_min_flow, ua_total, check_shares):
        return u, 0.0
    u_hi = np.ones_like(u) if u_upper is None else np.asarray(u_upper, dtype=np.float64)
    liftable = controlled_mask & ~silent_mask & (u_hi > u)
    if not np.any(liftable):
        return u, 0.0
    bands = np.maximum(np.asarray(trv_bands_k, dtype=np.float64), 1e-6)
    hi = float(np.max((u_hi[liftable] - u[liftable]) * bands[liftable]))

    def lifted(dt_k: float) -> np.ndarray:
        return np.where(liftable, np.minimum(u_hi, u + dt_k / bands), u)

    u_max = lifted(hi)
    if not _meets_min_flow(u_max, ua_open, closed_leak, min_flow_shares, silent_mask, rho_min_flow, ua_total, check_shares):
        return u_max, hi
    lo = 0.0
    for _ in range(_LIFT_BISECTIONS):
        mid = 0.5 * (lo + hi)
        if _meets_min_flow(lifted(mid), ua_open, closed_leak, min_flow_shares, silent_mask, rho_min_flow, ua_total, check_shares):
            hi = mid
        else:
            lo = mid
    return lifted(hi), hi


def _enforce_min_flow_horizon(
    u_full: np.ndarray,
    controls: Sequence[ZoneControlSpec],
    ua_open: np.ndarray,
    gate: GateDecision,
    rho_min_flow: float,
    *,
    has_bypass_loop: bool,
) -> tuple[np.ndarray, bool, float]:
    n_steps, k_zones = u_full.shape
    closed_leak = np.array([c.closed_leak_part for c in controls], dtype=np.float64)
    shares = np.array([c.min_flow_share for c in controls], dtype=np.float64)
    bands = np.array([c.trv_proportional_band_k for c in controls], dtype=np.float64)
    controlled = np.zeros(k_zones, dtype=bool)
    silent = np.zeros(k_zones, dtype=bool)
    if gate.active_indices:
        controlled[list(gate.active_indices)] = True
    if gate.silent_indices:
        silent[list(gate.silent_indices)] = True
    out = np.empty_like(u_full)
    max_lift = 0.0
    for i in range(n_steps):
        out[i], lift_i = enforce_min_flow_lift(
            u_full[i], ua_open, closed_leak, shares, controlled, silent, rho_min_flow, bands,
            has_bypass_loop=has_bypass_loop)
        max_lift = max(max_lift, lift_i)
    return out, max_lift > 0.0, max_lift


def _has_configured_control(controls: Sequence[ZoneControlSpec]) -> bool:
    return any(
        c.control_mode != CONTROL_MODE_MONITOR or c.climate_entity is not None or c.valve_entity is not None
        for c in controls
    )


def _gate_climate_indices(
    controls: Sequence[ZoneControlSpec],
    climate_idx: list[int],
    *,
    buffer_is_store: bool,
    has_bypass_loop: bool,
) -> GateDecision:
    if any(controls[i].multi_room for i in climate_idx):
        return GateDecision(False, "multi_room_group", (), ())
    silent = tuple(i for i in climate_idx if controls[i].silent)
    active = tuple(i for i in climate_idx if not controls[i].silent)
    if not active:
        return GateDecision(False, "silent", (), silent)
    if not buffer_is_store and not has_bypass_loop and sum(c.min_flow_share for c in controls) <= 0.0:
        return GateDecision(False, "no_flow_share", (), silent)
    return GateDecision(True, None, active, silent)


def evaluate_stage_b_gate(
    controls: Sequence[ZoneControlSpec],
    *,
    mixing_valve_mode: str | None = None,
    buffer_is_store: bool = False,
    cooling_active: bool = False,
    has_bypass_loop: bool = False,
) -> GateDecision:
    """Evaluate D12 setup matrix & E8 ``throttled_valve`` eligibility before running Stage B."""
    if not _has_configured_control(controls):
        return GateDecision(False, "no_active_slots", (), ())
    if cooling_active:
        return GateDecision(False, "cooling", (), ())
    if mixing_valve.is_throttling(mixing_valve_mode):
        return GateDecision(False, "throttled_valve", (), ())
    climate_idx = [i for i, c in enumerate(controls) if c.control_mode == CONTROL_MODE_CLIMATE]
    if not climate_idx:
        return GateDecision(False, "monitor_only", (), ())
    return _gate_climate_indices(controls, climate_idx, buffer_is_store=buffer_is_store, has_bypass_loop=has_bypass_loop)


def _project_power_vector(
    power: np.ndarray,
    power_bounds: Sequence[tuple[float, float]],
    p_min: float,
    p_max: float | None,
    clamp_levels: bool,
    project_power: Callable[[np.ndarray, float, float], np.ndarray] | None,
) -> np.ndarray:
    lo = np.array([b[0] for b in power_bounds], dtype=np.float64)
    hi = np.array([b[1] for b in power_bounds], dtype=np.float64)
    out = np.clip(np.asarray(power, dtype=np.float64), lo, hi)
    if not clamp_levels or p_max is None or p_min <= 0.0:
        return out
    out = np.where((lo == 0.0) & (hi < p_min), 0.0, out)
    if project_power is not None:
        projected = np.asarray(project_power(out, p_min, p_max), dtype=np.float64)
    else:
        capped = np.clip(out, 0.0, p_max)
        projected = np.where((capped > 0.0) & (capped < p_min), np.where(capped < 0.5 * p_min, 0.0, p_min), capped)
    return np.clip(projected, lo, hi)


def _assemble_full_u(
    u_blocks_active: np.ndarray,
    block_of: np.ndarray,
    gate: GateDecision,
    k_zones: int,
) -> np.ndarray:
    full = np.ones((len(block_of), k_zones), dtype=np.float64)
    if gate.silent_indices:
        full[:, list(gate.silent_indices)] = 0.0
    if gate.active_indices:
        full[:, list(gate.active_indices)] = expand_valve_blocks(u_blocks_active, block_of)
    return full


def _build_alt_blocks(
    u_init_alt: np.ndarray | None,
    block_of: np.ndarray,
    n_ctrl: int,
    active_indices: tuple[int, ...],
    u_lo: np.ndarray,
    u_hi: np.ndarray,
) -> np.ndarray:
    if u_init_alt is None:
        return np.broadcast_to(0.5 * (u_lo + u_hi), (n_ctrl, len(active_indices))).copy()
    arr = np.asarray(u_init_alt, dtype=np.float64)
    sub = arr[:, list(active_indices)] if arr.ndim == 2 and arr.shape[1] > len(active_indices) else arr
    if sub.shape[0] == n_ctrl:
        return np.asarray(np.clip(sub, u_lo, u_hi), dtype=np.float64)
    blocked = np.stack([np.mean(sub[block_of == b], axis=0) for b in range(n_ctrl)])
    return np.asarray(np.clip(blocked, u_lo, u_hi), dtype=np.float64)


class _RunTracker:
    """Mutable per-solve counters, deadline, and GIL yield hook."""

    def __init__(
        self,
        budget: JointSolveBudget,
        n_zones: int,
        clock: Callable[[], float],
        sleeper: Callable[[float], None],
    ) -> None:
        self.budget = budget
        self.n_zones = n_zones
        self.clock = clock
        self.sleeper = sleeper
        self.start_t = clock()
        self.deadline = self.start_t + budget.wall_budget_s
        self.evals = 0
        self.iters = 0
        self.yields = 0
        self.timed_out = False

    def check_budget(self) -> None:
        if self.evals >= self.budget.maxfun or self.clock() >= self.deadline - self.budget.min_wall_remaining_s:
            self.timed_out = True
            raise _StopForBudget

    def on_iter(self, xk: np.ndarray[tuple[int], np.dtype[np.float64]]) -> None:
        del xk
        self.iters += 1
        every = self.budget.gil_yield_every
        if self.n_zones >= self.budget.gil_yield_min_zones and every > 0 and self.iters % every == 0:
            self.sleeper(self.budget.gil_yield_s)
            self.yields += 1
        if self.clock() >= self.deadline - self.budget.min_wall_remaining_s:
            self.timed_out = True
            raise _StopForBudget

    def remaining_evals(self) -> int:
        return max(0, self.budget.maxfun - self.evals)


def _run_lbfgs_box(
    adjoint: AdjointObjective,
    x0: np.ndarray,
    bounds: list[tuple[float, float]],
    n_steps: int,
    block_of: np.ndarray,
    n_ctrl: int,
    gate: GateDecision,
    k_zones: int,
    tracker: _RunTracker,
    *,
    maxiter: int,
    p_fixed: np.ndarray | None = None,
) -> tuple[np.ndarray | None, str | None]:
    active_list = list(gate.active_indices)
    n_act = len(active_list)
    offset = 0 if p_fixed is not None else n_steps
    best_x: np.ndarray | None = None
    best_f = math.inf

    def fun_and_grad(x: np.ndarray[tuple[int], np.dtype[np.float64]]) -> tuple[float, np.ndarray]:
        nonlocal best_x, best_f
        tracker.check_budget()
        tracker.evals += 1
        p_vec = p_fixed if p_fixed is not None else x[:n_steps]
        u_full = _assemble_full_u(x[offset:].reshape(n_ctrl, n_act), block_of, gate, k_zones)
        val, g_p, g_u_full = adjoint.value_and_grad(p_vec, u_full)
        if not math.isfinite(val) or not (np.all(np.isfinite(g_p)) and np.all(np.isfinite(g_u_full))):
            raise ValueError("non-finite adjoint objective or gradient")
        if val < best_f:
            best_f, best_x = val, np.array(x, dtype=np.float64, copy=True)
        g_u_blk = reduce_valve_grad(g_u_full[:, active_list], block_of, n_ctrl).ravel()
        grad = g_u_blk if p_fixed is not None else np.concatenate([np.asarray(g_p, dtype=np.float64), g_u_blk])
        return float(val), grad

    rem = tracker.remaining_evals()
    if rem <= 0 or maxiter <= 0:
        tracker.timed_out = True
        return None, "budget_exhausted"
    x0_f: np.ndarray[tuple[int], np.dtype[np.float64]] = np.asarray(x0, dtype=np.float64)
    try:
        res = minimize(
            fun_and_grad, x0_f, method="L-BFGS-B", jac=True, bounds=bounds,
            callback=tracker.on_iter, options={"maxiter": maxiter, "maxfun": rem},
        )
        return np.asarray(res.x, dtype=np.float64) if best_x is None else best_x, None
    except _StopForBudget:
        return best_x, "budget_exhausted"
    except Exception:
        return best_x, "solver_error"


def _score_candidate(
    adjoint: AdjointObjective,
    p_cand: np.ndarray,
    u_blk: np.ndarray,
    block_of: np.ndarray,
    controls: Sequence[ZoneControlSpec],
    ua_arr: np.ndarray,
    gate: GateDecision,
    eff_rho: float,
    eff_bypass: bool,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float]:
    u_raw = _assemble_full_u(u_blk, block_of, gate, len(controls))
    u_cand, lifted, shift_k = _enforce_min_flow_horizon(
        u_raw, controls, ua_arr, gate, eff_rho, has_bypass_loop=eff_bypass)
    return float(adjoint.sharp_value(p_cand, u_cand)), p_cand, u_blk, u_cand, lifted, shift_k


def _fallback_result(
    p0: np.ndarray,
    k_zones: int,
    n_ctrl: int,
    j_base: float,
    reason: str,
    tracker: _RunTracker | None,
) -> JointSolveResult:
    elapsed = 0.0 if tracker is None else max(0.0, tracker.clock() - tracker.start_t)
    return JointSolveResult(
        power_schedule=p0.copy(),
        valve_open=np.ones((len(p0), k_zones), dtype=np.float64),
        valve_blocks=np.ones((n_ctrl, k_zones), dtype=np.float64),
        objective_value=j_base, baseline_objective=j_base, accepted=False,
        fallback_reason=reason, c9_lifted=False, c14_shift_delta_k=0.0,
        evaluations=0 if tracker is None else tracker.evals,
        iterations=0 if tracker is None else tracker.iters,
        elapsed_s=elapsed, gil_yields=0 if tracker is None else tracker.yields,
        status=f"stage_a ({reason})",
    )


def _full_valve_blocks(u_blocks_active: np.ndarray, n_ctrl: int, k_zones: int, gate: GateDecision) -> np.ndarray:
    full = np.ones((n_ctrl, k_zones), dtype=np.float64)
    if gate.silent_indices:
        full[:, list(gate.silent_indices)] = 0.0
    if gate.active_indices:
        full[:, list(gate.active_indices)] = u_blocks_active
    return full


def _joint_bounds(
    power_bounds: Sequence[tuple[float, float]],
    u_bounds_zone: Sequence[tuple[float, float]] | None,
    k_zones: int,
    active_idx: tuple[int, ...],
    n_ctrl: int,
) -> tuple[np.ndarray, np.ndarray, list[tuple[float, float]], list[tuple[float, float]]]:
    zone_bounds = [(0.0, 1.0)] * k_zones if u_bounds_zone is None else list(u_bounds_zone)
    u_lo = np.array([zone_bounds[k][0] for k in active_idx], dtype=np.float64)
    u_hi = np.array([zone_bounds[k][1] for k in active_idx], dtype=np.float64)
    u_bounds = [(float(u_lo[j]), float(u_hi[j])) for _ in range(n_ctrl) for j in range(len(active_idx))]
    return u_lo, u_hi, u_bounds, [(float(b[0]), float(b[1])) for b in power_bounds] + u_bounds


def _polish_joint_candidate(
    adjoint: AdjointObjective,
    best: tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float],
    u_bounds: list[tuple[float, float]],
    block_of: np.ndarray,
    n_ctrl: int,
    controls: Sequence[ZoneControlSpec],
    ua_arr: np.ndarray,
    gate: GateDecision,
    env: JointSolveBudget,
    tracker: _RunTracker,
    eff_rho: float,
    eff_bypass: bool,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float]:
    if env.polish_maxiter <= 0 or tracker.remaining_evals() <= 0 or tracker.timed_out:
        return best
    pol_x, _ = _run_lbfgs_box(
        adjoint, best[2].ravel(), u_bounds, len(best[1]), block_of, n_ctrl, gate, len(controls), tracker,
        maxiter=env.polish_maxiter, p_fixed=best[1])
    if pol_x is None:
        return best
    pol = _score_candidate(
        adjoint, best[1], pol_x.reshape(n_ctrl, len(gate.active_indices)),
        block_of, controls, ua_arr, gate, eff_rho, eff_bypass)
    return pol if math.isfinite(pol[0]) and pol[0] < best[0] else best


def _run_joint_candidates(
    adjoint: AdjointObjective,
    p0: np.ndarray,
    power_bounds: Sequence[tuple[float, float]],
    u_init_alt: np.ndarray | None,
    u_bounds_zone: Sequence[tuple[float, float]] | None,
    block_of: np.ndarray,
    n_ctrl: int,
    controls: Sequence[ZoneControlSpec],
    ua_arr: np.ndarray,
    gate: GateDecision,
    env: JointSolveBudget,
    tracker: _RunTracker,
    *,
    p_min: float,
    p_max: float | None,
    clamp_planned_levels: bool,
    project_power: Callable[[np.ndarray, float, float], np.ndarray] | None,
    eff_rho: float,
    eff_bypass: bool,
) -> tuple[tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float] | None, str | None]:
    n_steps, k_zones = len(p0), len(controls)
    active_idx = gate.active_indices
    u_lo, u_hi, u_bounds, joint_bounds = _joint_bounds(power_bounds, u_bounds_zone, k_zones, active_idx, n_ctrl)
    starts = [
        np.concatenate([p0, np.broadcast_to(u_hi, (n_ctrl, len(active_idx))).ravel()]),
        np.concatenate([p0, _build_alt_blocks(u_init_alt, block_of, n_ctrl, active_idx, u_lo, u_hi).ravel()]),
    ]
    best: tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float] | None = None
    last_err: str | None = None
    for z0 in starts:
        if tracker.timed_out or tracker.remaining_evals() <= 0:
            break
        z_opt, err = _run_lbfgs_box(
            adjoint, z0, joint_bounds, n_steps, block_of, n_ctrl, gate, k_zones, tracker, maxiter=env.maxiter)
        last_err = err or last_err
        if z_opt is None:
            continue
        p_cand = _project_power_vector(z_opt[:n_steps], power_bounds, p_min, p_max, clamp_planned_levels, project_power)
        cand = _score_candidate(
            adjoint, p_cand, z_opt[n_steps:].reshape(n_ctrl, len(active_idx)),
            block_of, controls, ua_arr, gate, eff_rho, eff_bypass)
        if math.isfinite(cand[0]) and (best is None or cand[0] < best[0]):
            best = cand
    if best is None:
        return None, last_err
    return _polish_joint_candidate(
        adjoint, best, u_bounds, block_of, n_ctrl, controls, ua_arr, gate, env, tracker, eff_rho, eff_bypass), last_err


def _finalize_joint_result(
    p0: np.ndarray,
    k_zones: int,
    n_ctrl: int,
    j_base: float,
    gate: GateDecision,
    best: tuple[float, np.ndarray, np.ndarray, np.ndarray, bool, float] | None,
    last_err: str | None,
    tracker: _RunTracker,
) -> JointSolveResult:
    if best is None:
        return _fallback_result(
            p0, k_zones, n_ctrl, j_base, "budget_exhausted" if tracker.timed_out else (last_err or "solver_error"), tracker)
    if not (math.isfinite(best[0]) and best[0] < j_base):
        return _fallback_result(
            p0, k_zones, n_ctrl, j_base, "budget_exhausted" if tracker.timed_out else "not_better", tracker)
    return JointSolveResult(
        power_schedule=best[1], valve_open=best[3],
        valve_blocks=_full_valve_blocks(best[2], n_ctrl, k_zones, gate),
        objective_value=best[0], baseline_objective=j_base, accepted=True,
        fallback_reason=None, c9_lifted=best[4], c14_shift_delta_k=best[5],
        evaluations=tracker.evals, iterations=tracker.iters,
        elapsed_s=max(0.0, tracker.clock() - tracker.start_t), gil_yields=tracker.yields,
        status="stage_b_budget_partial" if tracker.timed_out else "stage_b_accepted",
    )


def solve_joint_nzone(
    adjoint: AdjointObjective,
    power_init: np.ndarray,
    power_bounds: Sequence[tuple[float, float]],
    dt_hours: float,
    controls: Sequence[ZoneControlSpec],
    ua_open: np.ndarray,
    *,
    u_init_alt: np.ndarray | None = None,
    u_bounds_zone: Sequence[tuple[float, float]] | None = None,
    p_min: float = 0.0,
    p_max: float | None = None,
    clamp_planned_levels: bool = False,
    project_power: Callable[[np.ndarray, float, float], np.ndarray] | None = None,
    rho_min_flow: float = MIN_FLOW_FLOOR_FRAC,
    mixing_valve_mode: str | None = None,
    buffer_is_store: bool = False,
    cooling_active: bool = False,
    has_bypass_loop: bool = False,
    budget: Any | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleeper: Callable[[float], None] = time.sleep,
) -> JointSolveResult:
    """Co-optimize ``(P, u)`` via L-BFGS-B over consistent ``(J_tilde, grad J_tilde)`` with strict sharp-``J`` monotonicity."""
    n_steps, k_zones = len(power_init), len(controls)
    p0 = np.clip(np.asarray(power_init, dtype=np.float64), [b[0] for b in power_bounds], [b[1] for b in power_bounds])
    block_of, n_ctrl = valve_block_map(n_steps, dt_hours)
    gate = evaluate_stage_b_gate(
        controls, mixing_valve_mode=mixing_valve_mode, buffer_is_store=buffer_is_store,
        cooling_active=cooling_active, has_bypass_loop=has_bypass_loop,
    )
    j_base = float(adjoint.sharp_value(p0, np.ones((n_steps, k_zones), dtype=np.float64)))
    if not gate.active:
        return _fallback_result(p0, k_zones, n_ctrl, j_base, gate.reason or "inactive", None)
    env = budget_from_envelope(budget, clock=clock)
    tracker = _RunTracker(env, k_zones, clock, sleeper)
    if env.wall_budget_s <= 0.0 or env.maxfun <= 0 or env.maxiter <= 0:
        return _fallback_result(p0, k_zones, n_ctrl, j_base, "budget_exhausted", tracker)
    eff_bypass = has_bypass_loop or buffer_is_store
    best, last_err = _run_joint_candidates(
        adjoint, p0, power_bounds, u_init_alt, u_bounds_zone, block_of, n_ctrl, controls,
        np.asarray(ua_open, dtype=np.float64), gate, env, tracker,
        p_min=p_min, p_max=p_max, clamp_planned_levels=clamp_planned_levels,
        project_power=project_power, eff_rho=0.0 if eff_bypass else rho_min_flow, eff_bypass=eff_bypass,
    )
    return _finalize_joint_result(p0, k_zones, n_ctrl, j_base, gate, best, last_err, tracker)


def maybe_solve_stage_b(
    params: ThermalParameters,
    power_schedule: np.ndarray,
    power_bounds: Sequence[tuple[float, float]],
    dt_hours: float,
    status: str,
    stage_b: ZoneStageBInputs | None,
    *,
    p_min: float,
    p_max: float,
    clamp_levels: bool,
    project_power: Callable[[np.ndarray, float, float], np.ndarray] | None = None,
) -> tuple[np.ndarray, dict[str, list[float]], str, float | None]:
    """Optimizer hook: returns Stage A untouched (0 ULP) unless Stage B is active and strictly better."""
    if stage_b is None or not params.nzone_active:
        return power_schedule, {}, status, None
    groups = params.zone_groups
    controls = control_specs_from_groups(groups) if stage_b.controls is None else stage_b.controls
    ua_total = p_max * params.cop_nominal_floored / params.emitter_design_delta_t_floored
    ua_open = ua_total * zone_arrays(groups).emitter_share
    rho = physical_min_flow_ratio(p_min, params.cop_nominal_floored, ua_total, params.pump_max_outlet_c, float(params.comfort_ceiling))
    u_bounds = None
    if stage_b.wanted_temps_by_zone is not None:
        max_ts = stage_b.max_temps_by_zone
        u_bounds = [
            c3_opening_bounds(ctrl, wanted, max_temp_c=None if max_ts is None else max_ts[k])
            for k, (ctrl, wanted) in enumerate(zip(controls, stage_b.wanted_temps_by_zone))
        ]
    res = solve_joint_nzone(
        stage_b.adjoint, power_schedule, power_bounds, dt_hours, controls, ua_open,
        u_init_alt=stage_b.u_init_alt, u_bounds_zone=u_bounds,
        p_min=p_min, p_max=p_max, clamp_planned_levels=clamp_levels, project_power=project_power,
        rho_min_flow=rho, mixing_valve_mode=params.mixing_valve_mode,
        buffer_is_store=params.buffer_is_store, cooling_active=stage_b.cooling_active,
        has_bypass_loop=stage_b.has_bypass_loop, budget=stage_b.budget,
    )
    if not res.accepted:
        return power_schedule, {}, status, None
    return res.power_schedule, res.valve_schedule_map([g.group_id for g in groups]), f"{status}+{res.status}", res.objective_value

