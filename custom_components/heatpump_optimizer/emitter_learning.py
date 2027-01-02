"""Per-zone emitter strength learner driven by the store's heat balance and daily zone use.

One dimensionless strength factor per zone, times its first value, starting at
the nameplate figure the plan uses while nothing is learned (#5067)
for any number of single-kind zones; a zone with mixed emitter kinds stays at
its nameplate.

Source 1 (the store's energy balance) pins the house's total draw without
reading room slopes, so 0.5 K room sensors suffice and other learners' room
freezes do not stop it. Source 2 (each read, separable zone's daily heat use)
separates the zones while obeying the loss learner's freeze and using the
configured loss times the house level, never the learned zone ratio.
Source 3 uses thermostat-closing reports when available (a closed zone draws
a tenth).

Pure: no Home Assistant import and no coordinator reference.
``ThermalLearning`` owns one instance, persists it under ``emitter_output``,
and publishes the learned factors into ``ThermalParameters``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, NamedTuple

import numpy as np

from . import mixing_valve
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY, CONF_WOOD_TANK_TOP_ENTITY,
)
from .emitters import (
    EMITTER_FLOOR, EMITTER_RADIATORS, LAWS, buffer_capacity,
    emitter_ends, evidence_stay, floor_slabs, heat_shares, loop_stopped, nzone_first_ua, nzone_nameplate_uas, steepening,
    zone_conductances, zone_entries, zone_ids,
)
from .external_heat import wood_surplus_k
from .heat_energy import Attribution, store_heat_kw
from .valve_store import buffer_loss_kw

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

#: Multiplier bounds relative to each zone's first value, and to its start where that lies further out.
SCALE_MIN, SCALE_MAX = 0.1, 5.0
#: Bounds of the start itself: a zone told to take no heat starts at the lower one.
START_MIN, START_MAX = 1e-3, 1e3
#: Prior uncertainty relative to the starting value (the nameplate's, or Part 1's position).
PRIOR_REL_SD = 0.7
#: Store-balance window bounds (hours) and minimum draw (kWh).
WINDOW_MIN_H, WINDOW_MAX_H, WINDOW_MIN_KWH = 0.99, 6.0, 0.5
#: Daily per-zone balance window (hours).
DAY_WINDOW_H = 24.0
#: Rest after a missing reading or gap (hours), and maximum step gap (hours).
SETTLE_H, MAX_GAP_H = 2.0, 1.25
#: Store-balance observation error: base kWh, draw fraction, correlation factor, and what a modelled slab may be off, K.
STORE_ERR_BASE_KWH, STORE_ERR_DRAW_FRAC, STORE_CORR_FACTOR, SLAB_ERR_K = 0.1, 0.15, 9.0, 0.5
#: Daily zone-use relative errors (loss, exchange), half-step sensor K, and repeat factor.
LOSS_ERR_FRAC, EXCHANGE_ERR_FRAC, HALF_STEP_K, DAY_CORR_FACTOR = 0.3, 0.7, 0.25, 7.0
#: A closed thermostat leaves this share of open-circuit emitter draw.
CLOSED_THERMOSTAT_PART = 0.1
#: One-year exponential forgetting half-life (hours).
HALF_LIFE_H = 365.0 * 24.0
#: Added relative uncertainty in the radiator exponent away from mean learned excess.
EXPONENT_SD = 0.1
#: Pump-state disagreement threshold: windows per state and relative leftover gap.
DISAGREE_MIN_WINDOWS, DISAGREE_MAX_GAP = 10, 0.30
#: Tank rise with pump off that signals unmetered heat entering the store (K).
UNMETERED_RISE_K = 0.05
#: Relative uncertainty above which a zone is reported as ``total_only``.
TOTAL_ONLY_SD = 0.30
#: Water temperatures published in diagnostics (°C, at a 21 °C room).
PUBLISH_WATER_C = (35.0, 45.0, 55.0)
PUBLISH_ROOM_C = 21.0
#: The water's excess over the room, K, taken for day samples kept without one: that of 31 degC water.
NOMINAL_EXCESS_K = 10.0
#: Projected coordinate-descent sweeps for bounded least squares.
_CD_SWEEPS = 60


class ZoneSpec(NamedTuple):
    """Static physical description of one zone seen by the emitter learner."""

    zone_id: str
    first_values: tuple[tuple[str, float, float], ...]  # (kind, ua_first_at_30k, bend)
    air_mass_kwh_per_k: float
    configured_loss_kw_per_k: float
    internal_gain_kw: float
    slab_mass_kwh_per_k: float = 0.0
    slab_transfer_kw_per_k: float = 0.0
    direct_to_tank: bool = False
    start: float = 1.0  # the nameplate figure over the first value: the strength in use before any evidence

    @property
    def has_slab(self) -> bool:
        return self.slab_mass_kwh_per_k > 0.0 and self.slab_transfer_kw_per_k > 0.0

    @property
    def first_total(self) -> float:
        return sum(ua for _, ua, _ in self.first_values)

    @property
    def ua_fingerprint(self) -> tuple[float, ...]:
        return tuple(round(ua, 8) for _, ua, _ in self.first_values)


class Sample(NamedTuple):
    """One cycle's readings handed to :meth:`EmitterLearner.observe`."""

    hour: float
    tank_c: float | None
    outlet_c: float | None
    rooms_c: tuple[float | None, ...]
    outdoor_c: float
    pump_heat_kw: float | None
    pump_on: bool
    has_heat_meter: bool
    has_outlet: bool
    tank_capacity_kwh_per_k: float
    tank_loss_kw: float
    house_loss_scale: float
    exchange_kw_per_k: tuple[tuple[float, ...], ...]
    water_moves: tuple[bool, ...]
    thermostat_open: tuple[float | None, ...]
    separable: tuple[bool, ...]
    refused: bool = False
    room_frozen: bool = False
    reading_valid: bool = True
    unmetered_heat: bool = False
    store_stopped_reason: str | None = None


class CycleMeter(NamedTuple):
    """Cycle time, metered or estimated pump heat, and attribution split."""

    hour: float
    heat_kw: float | None
    has_meter: bool
    pump_on: bool
    served: Attribution


class CycleFlags(NamedTuple):
    """Cycle confounders that pause or void emitter learning."""

    immersion: bool = False
    defrost: bool = False
    room_frozen: bool = False
    fire: bool = False
    cooling: bool = False
    store_frozen: bool = False


@dataclass
class _StoreWindow:
    start_h: float
    start_tank_c: float
    unit_kwh: np.ndarray
    heat_kwh: float = 0.0
    loss_kwh: float = 0.0
    rad_excess_num: float = 0.0
    rad_excess_den: float = 0.0
    excess_max: float = 0.0
    on_kwh: float = 0.0
    off_seen: bool = False

    def accumulate(
        self, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float,
        unit_kw: np.ndarray, rad_xw: float, rad_kw: float,
    ) -> None:
        heat = float(s.pump_heat_kw or 0.0)
        self.unit_kwh += unit_kw * dt_h
        self.heat_kwh += heat * dt_h
        self.loss_kwh += s.tank_loss_kw * dt_h
        self.rad_excess_num += rad_xw * dt_h
        self.rad_excess_den += rad_kw * dt_h
        self.on_kwh += heat * dt_h if s.pump_on else 0.0
        self.off_seen |= not s.pump_on
        self.update_excess(specs, s)

    def update_excess(self, specs: tuple[ZoneSpec, ...], s: Sample) -> None:
        if s.outlet_c is None or s.tank_c is None:
            return
        for k, sp in enumerate(specs):
            if any(b > 0.0 for _, _, b in sp.first_values):
                room = r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C
                self.excess_max = max(self.excess_max, max(0.0, (s.tank_c if sp.direct_to_tank else s.outlet_c) - room))


@dataclass
class _DayWindow:
    start_h: float
    start_rooms: list[float | None]
    start_slabs: list[float | None]
    unit_kwh: np.ndarray
    loss_kwh: np.ndarray
    ex_kwh: np.ndarray
    gains_kwh: np.ndarray

    def accumulate(self, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, unit_kw: np.ndarray) -> None:
        self.unit_kwh += unit_kw * dt_h
        for k, sp in enumerate(specs):
            tk = s.rooms_c[k]
            if tk is None:
                self.start_rooms[k] = None
                continue
            self.loss_kwh[k] += sp.configured_loss_kw_per_k * s.house_loss_scale * (tk - s.outdoor_c) * dt_h
            self.ex_kwh[k] += sum(c * (tk - rj) for c, rj in zip(s.exchange_kw_per_k[k], s.rooms_c) if c and rj is not None) * dt_h
            self.gains_kwh[k] += sp.internal_gain_kw * dt_h


def solve_bounded(
    a_mat: np.ndarray, b_vec: np.ndarray, lo: Any = SCALE_MIN, hi: Any = SCALE_MAX,
) -> np.ndarray:
    """Minimize ``0.5 * x' A x - b' x`` subject to ``lo <= x <= hi``, each one bound or one per element."""
    n = len(b_vec)
    lo, hi = np.broadcast_to(lo, n), np.broadcast_to(hi, n)
    if n == 0:
        return np.zeros(0)
    try:
        x = np.clip(np.linalg.solve(a_mat, b_vec), lo, hi)
    except np.linalg.LinAlgError:
        x = np.clip(b_vec / np.maximum(np.diag(a_mat), 1e-12), lo, hi)
    if n == 1:
        return np.asarray(x, dtype=float)
    for _ in range(_CD_SWEEPS):
        for i in range(n):
            diag = float(a_mat[i, i])
            if diag <= 1e-18:
                continue
            off = float(a_mat[i] @ x) - diag * float(x[i])
            x[i] = float(np.clip((float(b_vec[i]) - off) / diag, lo[i], hi[i]))
    return np.asarray(x, dtype=float)


def _start_scale(nameplate: float, first: float) -> float:
    """The strength at which ``first`` gives the ``nameplate`` figure, kW/K; 1 where the zone has neither."""
    if first <= 0.0:
        return 1.0 if nameplate <= 0.0 else START_MAX
    return min(max(nameplate / first, START_MIN), START_MAX)


def zone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    """Build per-zone static specs in zone order from ``ThermalParameters``."""
    if p.nzone_active:
        return _nzone_specs(p)
    ids, floors, shares, entries = zone_ids(p.two_zone_enabled), floor_slabs(p), heat_shares(p), zone_entries(p)
    nameplate_tail, first_tail = (end[-sum(len(e) for e in entries):] for end in emitter_ends(p))
    air_masses = (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass) if p.two_zone_enabled else (p.room_thermal_mass,)
    losses = (p.upper_floor_heat_loss, p.lower_floor_heat_loss) if p.two_zone_enabled else (p.heat_loss_coefficient,)
    idx = 0
    out: list[ZoneSpec] = []
    for k, (zid, z_entries, share, slab) in enumerate(zip(ids, entries, shares, floors)):
        circuits = tuple((one.kind, float(first_tail[idx + j]), LAWS[one.kind].bend) for j, one in enumerate(z_entries))
        nameplate = sum(nameplate_tail[idx:idx + len(z_entries)])
        idx += len(z_entries)
        out.append(ZoneSpec(
            zone_id=zid, first_values=circuits,
            air_mass_kwh_per_k=float(air_masses[k]),
            configured_loss_kw_per_k=float(losses[k]),
            internal_gain_kw=float(p.internal_gains * share),
            slab_mass_kwh_per_k=float(slab.mass) if slab is not None else 0.0,
            slab_transfer_kw_per_k=float(slab.transfer) if slab is not None else 0.0,
            direct_to_tank=bool(p.slab_fed_direct and slab is not None),
            start=_start_scale(nameplate, sum(ua for _, ua, _ in circuits)),
        ))
    return tuple(out)


def _nzone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    groups = p.zone_groups
    total_loss = sum(g.ua_share for g in groups) or 1.0
    total_area = sum(g.area_share for g in groups) or float(len(groups) or 1)
    out: list[ZoneSpec] = []
    for g, nameplate in zip(groups, nzone_nameplate_uas(p)):
        is_slab = g.emitter_kind == "slab"
        kind = EMITTER_FLOOR if is_slab else EMITTER_RADIATORS
        ua1 = nzone_first_ua(p, g)
        out.append(ZoneSpec(
            zone_id=g.group_id,
            first_values=((kind, float(ua1), 0.0),),  # the plan runs every group on a straight line
            air_mass_kwh_per_k=float(g.thermal_mass_kwh_per_k),
            configured_loss_kw_per_k=float(p.heat_loss_coefficient * g.ua_share / total_loss),
            internal_gain_kw=float(p.internal_gains * g.area_share / total_area),
            slab_mass_kwh_per_k=float(g.slab_mass_kwh_per_k) if is_slab else 0.0,
            slab_transfer_kw_per_k=float(g.slab_transfer_kw_per_k) if is_slab else 0.0,
            direct_to_tank=bool(g.bypasses_valve),
            start=_start_scale(nameplate, float(ua1)),
        ))
    return tuple(out)


def seed_scales_from_evidence(raw_evidence: Any, p: ThermalParameters) -> dict[str, float] | None:
    """One-time conversion of Part 1's stored ``emitter_evidence`` position into zone factors."""
    if not isinstance(raw_evidence, dict):
        return None
    try:
        pos = float(raw_evidence["position"])
    except (KeyError, TypeError, ValueError):
        return None
    if not math.isfinite(pos) or pos <= 0.0:
        return None
    pos = min(1.0, pos)
    specs, (today_all, first_all), entries = zone_specs(p), emitter_ends(p), zone_entries(p)
    n_tot = sum(len(e) for e in entries)
    if len(today_all) < n_tot or len(first_all) < n_tot:
        return None
    today_tail, first_tail = today_all[-n_tot:], first_all[-n_tot:]
    out: dict[str, float] = {}
    idx = 0
    for spec, z_entries in zip(specs, entries):
        num = sum((max(float(today_tail[idx + j]), 1e-9) ** (1.0 - pos)) * (max(float(first_tail[idx + j]), 1e-9) ** pos) for j in range(len(z_entries)))
        den = sum(max(float(first_tail[idx + j]), 1e-9) for j in range(len(z_entries)))
        idx += len(z_entries)
        if den > 0.0:
            out[spec.zone_id] = float(np.clip(num / den, SCALE_MIN, SCALE_MAX))
    return out or None


def _zone_unit_draw(
    spec: ZoneSpec, water_c: float, air_c: float, slab_c: float | None, open_part: float, bend_part: float = 1.0,
) -> tuple[float, float, float, float]:
    """Return ``(total_kw, slab_kw, rad_kw, rad_excess_weighted)`` at scale 1.0, each bend at ``bend_part`` of its own."""
    if open_part <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    total = slab_kw = rad_kw = rad_xw = 0.0
    for kind, ua1, bend in spec.first_values:
        node_c = slab_c if (kind == EMITTER_FLOOR and slab_c is not None) else air_c
        excess = max(0.0, water_c - node_c)
        kw = ua1 * excess * float(steepening(excess, bend * bend_part)) * open_part
        total += kw
        if kind == EMITTER_FLOOR:
            slab_kw += kw
        elif bend > 0.0:
            rad_kw += kw
            rad_xw += kw * excess
    return total, slab_kw, rad_kw, rad_xw


def _exchange_matrix(p: ThermalParameters) -> tuple[tuple[float, ...], ...]:
    if p.nzone_active:
        ids = {g.group_id: i for i, g in enumerate(p.zone_groups)}
        n = len(p.zone_groups)
        mat = [[0.0] * n for _ in range(n)]
        for i, g in enumerate(p.zone_groups):
            for other, cond in g.adjacency:
                j = ids.get(other)
                if j is not None and j != i:
                    mat[i][j] = mat[j][i] = float(cond)
        return tuple(tuple(row) for row in mat)
    return ((0.0, float(p.inter_zone_transfer)), (float(p.inter_zone_transfer), 0.0)) if p.two_zone_enabled else ((0.0,),)


def make_sample(
    p: ThermalParameters, hour: float, *, tank_c: float | None, outlet_c: float | None,
    rooms_c: tuple[float | None, ...], outdoor_c: float, pump_heat_kw: float | None,
    pump_on: bool, has_heat_meter: bool, has_outlet: bool,
    water_moves: tuple[bool, ...] | None = None,
    thermostat_open: tuple[float | None, ...] | None = None,
    separable: tuple[bool, ...] | None = None,
    refused: bool = False, room_frozen: bool = False, reading_valid: bool = True,
    unmetered_heat: bool = False, store_stopped_reason: str | None = None,
) -> Sample:
    """Build a :class:`Sample` using ``p``'s tank capacity, standing loss, and exchange."""
    k = len(zone_specs(p))
    return Sample(
        hour=hour, tank_c=tank_c, outlet_c=outlet_c, rooms_c=rooms_c, outdoor_c=outdoor_c,
        pump_heat_kw=pump_heat_kw, pump_on=pump_on, has_heat_meter=has_heat_meter, has_outlet=has_outlet,
        tank_capacity_kwh_per_k=buffer_capacity(p),
        tank_loss_kw=float(buffer_loss_kw(p, tank_c)) if tank_c is not None else 0.0,
        house_loss_scale=float(p.house_heat_loss_scale),
        exchange_kw_per_k=_exchange_matrix(p),
        water_moves=(True,) * k if water_moves is None else water_moves,
        thermostat_open=(None,) * k if thermostat_open is None else thermostat_open,
        separable=(True,) * k if separable is None else separable,
        refused=refused, room_frozen=room_frozen, reading_valid=reading_valid,
        unmetered_heat=unmetered_heat, store_stopped_reason=store_stopped_reason,
    )


def _nzone_vectors(params: ThermalParameters, state: Any, watch: Any) -> tuple[tuple[float | None, ...], tuple[float | None, ...], tuple[bool, ...]]:
    groups = params.zone_groups
    temps = tuple(state.zone_temperatures or ())
    read = tuple(watch.read) if watch is not None else ()
    raw_calls = tuple(watch.calls) if watch is not None else ()
    rooms = tuple(
        temps[k] if k < len(temps) and k < len(read) and read[k] else None
        for k in range(len(groups))
    )
    calls: tuple[float | None, ...] = tuple(
        raw_calls[k] if k < len(raw_calls) else None
        for k in range(len(groups))
    )
    moves = tuple((c is None or c > 0.0) and g.group_id not in params.still_fans for g, c in zip(groups, calls))
    return rooms, calls, moves


def _read_zone_vectors(
    params: ThermalParameters, state: Any, reader: Any, cfg: Any, watch: Any,
) -> tuple[tuple[float | None, ...], tuple[float | None, ...], tuple[bool, ...]]:
    if params.nzone_active:
        rooms, calls, moves = _nzone_vectors(params, state, watch)
    elif params.two_zone_enabled:
        rooms = (
            state.upper_floor_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,
            state.lower_floor_temperature if reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY).ok else None,
        )
        calls, moves = (None, None), ("upper" not in params.still_fans, "lower" not in params.still_fans)
    else:
        rooms = (state.room_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,)
        calls, moves = (None,), ("house" not in params.still_fans,)
    return rooms, calls, tuple(False for _ in moves) if loop_stopped(reader) else moves


def _read_outlet(reader: Any) -> tuple[Any, bool]:
    outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
    if outlet.problem == "not_configured":
        outlet = reader.read(CONF_HOUSE_SUPPLY_TEMP_ENTITY)
    return outlet, outlet.problem != "not_configured" and outlet.ok_value is not None


def _cycle_stop_and_refused(params: ThermalParameters, has_outlet: bool, served: Any, immersion: bool, defrost: bool, wood: bool, fire: bool = False, cooling: bool = False, store_frozen: bool = False) -> tuple[str | None, bool]:
    stop_reason = "no_valve" if not mixing_valve.is_throttling(params.mixing_valve_mode) else ("no_outlet" if not has_outlet else None)
    mixed = (served.dhw > 0.0 and params.one_store) or (served.space > 0.0 and served.dhw > 0.0)
    return stop_reason, bool(immersion or defrost or params.second_source or mixed or wood or fire or cooling or store_frozen)


def build_cycle_sample(
    params: ThermalParameters, state: Any, cfg: Any, reader: Any,
    meter: CycleMeter, *, watch: Any = None, separable: tuple[bool, ...] = (True,),
    flags: CycleFlags = CycleFlags(),
) -> Sample:
    """Assemble one coordinator cycle's :class:`Sample` outside ``ThermalLearning``."""
    tank_c = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value
    outlet, has_outlet = _read_outlet(reader)
    wood = (wood_surplus_k(reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value, reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value, tank_c) or 0.0) > 0.0
    stop_reason, refused = _cycle_stop_and_refused(
        params, has_outlet, meter.served, flags.immersion, flags.defrost, wood, flags.fire, flags.cooling, flags.store_frozen,
    )
    rooms_c, calls, water_moves = _read_zone_vectors(params, state, reader, cfg, watch)
    return make_sample(
        params, meter.hour, tank_c=tank_c, outlet_c=outlet.ok_value, rooms_c=rooms_c, outdoor_c=state.outdoor_temperature,
        pump_heat_kw=store_heat_kw(meter.heat_kw, meter.served), pump_on=meter.pump_on, has_heat_meter=meter.has_meter, has_outlet=has_outlet,
        water_moves=water_moves, thermostat_open=calls, separable=separable,
        refused=refused, room_frozen=flags.room_frozen,
        reading_valid=tank_c is not None and outlet.ok_value is not None,
        unmetered_heat=flags.immersion or wood or flags.fire, store_stopped_reason=stop_reason,
    )


def _starts(specs: tuple[ZoneSpec, ...]) -> np.ndarray:
    return np.array([s.start for s in specs], dtype=float)


def _prior_mats(prior_scales: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    inv_var = 1.0 / (PRIOR_REL_SD * prior_scales) ** 2
    return np.diag(inv_var), inv_var * prior_scales


def _unsure_kwh(measured_kwh: float, expected_kwh: float) -> float:
    """What the draw model's own error comes to where it expected more than was measured: it is a part of either."""
    return STORE_ERR_DRAW_FRAC * max(0.0, expected_kwh - measured_kwh)


def _old_law(specs: tuple[ZoneSpec, ...], groups: bool, excess_k: float) -> np.ndarray:
    """What a store from before #5067 read each zone's strength 1 as, over what it is read as now, at its samples' mean ``excess_k``.

    Zone groups were read by their kind's bent law, and the plan runs them on a straight line; every other zone's law stands.
    Day samples alone left no excess, 0: they are read at :data:`NOMINAL_EXCESS_K`."""
    if not groups:
        return np.ones(len(specs))
    return np.array([steepening(excess_k or NOMINAL_EXCESS_K, LAWS[s.first_values[0][0]].bend) for s in specs], dtype=float)


def _moved_start(
    a_mat: np.ndarray, b_vec: np.ndarray, seed: np.ndarray | None, count: int, specs: tuple[ZoneSpec, ...], law: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A store from before #5067 as if learned from today's start, which is returned third: samples and prior apart, then joined again.

    Its prior stood at 1, or at ``seed``, with the uncertainty 0.7. The samples are put in today's unit by ``law`` (:func:`_old_law`). Of ``count`` samples the first
    is weighed down as :func:`_unsure_kwh` does where the start expects more heat than it read; the
    later ones had the learned figure to expect from. A seed stays the start, and so does every sample's weight."""
    start = _starts(specs) if seed is None else seed
    a_mat = (a_mat - np.eye(len(start)) / PRIOR_REL_SD ** 2) / np.outer(law, law)
    b_vec = (b_vec - (1.0 if seed is None else seed) / PRIOR_REL_SD ** 2) / law
    kept = 1.0
    if seed is None:
        values, vectors = np.linalg.eigh(a_mat)
        along = np.abs(vectors[:, -1])
        expected, measured = float(along @ start) * float(values[-1]), float(along @ b_vec)
        first = min(1.0, max(0.0, measured) / expected) ** 2 if expected > 0.0 else 1.0
        kept = (max(count, 1) - 1 + first) / max(count, 1)
    a0, b0 = _prior_mats(start)
    return a0 + kept * a_mat, b0 + kept * b_vec, start


def _open_parts(specs: tuple[ZoneSpec, ...], s: Sample) -> list[float]:
    return [
        0.0 if not s.water_moves[k] else (CLOSED_THERMOSTAT_PART if (to := s.thermostat_open[k]) is not None and to <= CLOSED_THERMOSTAT_PART else 1.0)
        for k in range(len(specs))
    ]


def _carry_slabs(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, open_parts: list[float]) -> list[float]:
    """Advance each slab by the last measured draw times its modelled share, never the learned value; while none is measured by the zone's loss, at most what the water gives at the strength held."""
    assert s.outlet_c is not None and s.tank_c is not None
    rooms = [r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C for k in range(len(specs))]
    nodes = [lr._slabs_c.get(k, rooms[k] + 1.5) for k in range(len(specs))]
    draws = [
        _zone_unit_draw(sp, s.tank_c if sp.direct_to_tank else s.outlet_c, rooms[k], nodes[k] if sp.has_slab else None, open_parts[k])
        for k, sp in enumerate(specs)
    ]
    tot_kw = sum(float(lr.scales[k]) * draws[k][0] for k in range(len(specs)))
    for k, sp in enumerate(specs):
        if not sp.has_slab:
            continue
        if dt_h > 0.0:
            q_in = (lr._draw_kw * (float(lr.scales[k]) * draws[k][1] / tot_kw if tot_kw > 1e-6 else 0.0)
                    if lr._draw_kw is not None else min(sp.configured_loss_kw_per_k * s.house_loss_scale * max(0.0, rooms[k] - s.outdoor_c), float(lr.scales[k]) * draws[k][1]))
            settled = rooms[k] + q_in / sp.slab_transfer_kw_per_k
            nodes[k] = float(settled + (nodes[k] - settled) * math.exp(-sp.slab_transfer_kw_per_k * dt_h / sp.slab_mass_kwh_per_k))
        lr._slabs_c[k] = nodes[k]
    return nodes


def _step_units(specs: tuple[ZoneSpec, ...], s: Sample, nodes: list[float], open_parts: list[float]) -> tuple[np.ndarray, float, float]:
    assert s.tank_c is not None and s.outlet_c is not None
    unit = np.zeros(len(specs), dtype=float)
    rad_xw = rad_kw = 0.0
    for k, sp in enumerate(specs):
        room = r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C
        q1, _, rk, xw = _zone_unit_draw(sp, s.tank_c if sp.direct_to_tank else s.outlet_c, room, nodes[k] if sp.has_slab else None, open_parts[k])
        unit[k] = q1
        rad_kw += rk
        rad_xw += xw
    return unit, rad_xw, rad_kw


def _skip_unmetered_store(lr: EmitterLearner, s: Sample) -> bool:
    """Drop the open store window, and the draw last measured, when pump heat is unmetered, its duty unknown, or pump-off unconfirmed."""
    if s.pump_heat_kw is not None and (s.has_heat_meter or not s.pump_on):
        return False
    lr._store_win = lr._draw_kw = None
    if not s.pump_on:
        lr.reason = "no_pump_heat"
    elif lr.count == 0 and not any(lr.zone_counts) and not lr.states_disagree and lr.reason != "no_pump_heat":
        lr.reason = "collecting"
    return True


def _void_learner(lr: EmitterLearner, why: str) -> bool:
    lr._store_win = lr._day_win = None
    lr.reason = "states_disagree" if lr.states_disagree else why
    return False


def _waiting_settle(lr: EmitterLearner, hour: float) -> bool:
    return lr._resume_h is not None and hour < lr._resume_h


def _gate_reason(lr: EmitterLearner, s: Sample, dt_h: float, prev_tank: float | None, prev_pump: bool) -> tuple[bool, str | None]:
    if not s.has_outlet:
        return True, "no_outlet"
    if s.store_stopped_reason is not None:
        return True, s.store_stopped_reason
    if not s.reading_valid or s.tank_c is None or s.outlet_c is None or not 0.0 <= dt_h <= MAX_GAP_H:
        lr._resume_h = s.hour + SETTLE_H
        return True, "collecting"
    unmetered = s.unmetered_heat or (not prev_pump and not s.pump_on and prev_tank is not None and s.tank_c > prev_tank + UNMETERED_RISE_K)
    if s.refused or not any(s.water_moves) or unmetered or _waiting_settle(lr, s.hour):
        return True, "collecting"
    return False, None


def _new_day_win(specs: tuple[ZoneSpec, ...], s: Sample, nodes: list[float]) -> _DayWindow:
    n = len(specs)
    return _DayWindow(
        s.hour, list(s.rooms_c), [nodes[k] if specs[k].has_slab else None for k in range(n)],
        np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n),
    )


def _learner_as_dict(lr: EmitterLearner) -> dict[str, Any]:
    if not lr.zone_ids:
        return {}
    zones = {
        zid: {
            "value": round(float(lr.scales[k]), 6),
            "first_value": round(float(lr._specs[k].first_total), 6),
            "count": int(lr.zone_counts[k]),
            "excess_max": round(float(lr.excess_max), 3),
            "fingerprint": list(lr._fingerprints.get(zid, ())),
        }
        for k, zid in enumerate(lr.zone_ids)
    }
    return {
        "zones": zones, "count": int(lr.count),
        "prior_scales": [float(x) for x in lr._prior_scales],
        "precision": [[float(v) for v in row] for row in lr.A],
        "rhs": [float(v) for v in lr.B],
        "excess_sum": round(float(lr.excess_sum), 4),
        "excess_weight": round(float(lr.excess_weight), 4),
        "excess_max": round(float(lr.excess_max), 3),
        "states_disagree": bool(lr.states_disagree),
        "on_residuals": [round(float(x), 4) for x in lr.on_residuals[-50:]],
        "off_residuals": [round(float(x), 4) for x in lr.off_residuals[-50:]],
        "seeded_from_evidence": bool(lr.seeded_from_evidence), "seed_position": round(float(lr.seed_position), 6), "pump_off_confirmed": True,
    }


def _finite_real(val: Any) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError("real")
    out = float(val)
    if not math.isfinite(out):
        raise ValueError("non-finite")
    return out


def _parse_matrices(raw: dict[str, Any], n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a_mat = np.array(raw["precision"], dtype=float)
    b_vec = np.array(raw["rhs"], dtype=float)
    prior = np.array(raw["prior_scales"], dtype=float)
    if a_mat.shape != (n, n) or b_vec.shape != (n,) or prior.shape != (n,):
        raise ValueError("shape mismatch")
    if not (np.isfinite(a_mat).all() and np.isfinite(b_vec).all() and np.isfinite(prior).all()):
        raise ValueError("non-finite")
    if not ((prior >= START_MIN).all() and (prior <= START_MAX).all()):
        raise ValueError("prior bounds")
    return a_mat, b_vec, prior


def _parse_zone_payload(zones: dict[str, Any], ids: tuple[str, ...]) -> tuple[dict[str, tuple[float, ...]], list[int]]:
    fps: dict[str, tuple[float, ...]] = {}
    counts: list[int] = []
    for zid in ids:
        z = zones[zid]
        if not isinstance(z, dict):
            raise ValueError("zone")
        fp = tuple(_finite_real(x) for x in z.get("fingerprint", ()))
        if any(x < 0.0 for x in fp):
            raise ValueError("fingerprint")
        fps[zid] = fp
        c = z.get("count", 0)
        if isinstance(c, bool) or not isinstance(c, int):
            raise ValueError("zone count")
        counts.append(max(0, c))
    return fps, counts


def _parse_header(raw: dict[str, Any]) -> tuple[int, bool, bool]:
    count, disagree, seeded = raw.get("count", 0), raw.get("states_disagree", False), raw.get("seeded_from_evidence", False)
    if type(count) is not int or not isinstance(disagree, bool) or not isinstance(seeded, bool):
        raise ValueError("header")
    return count, disagree, seeded


def _trusted_record(raw: dict[str, Any], ids: tuple[str, ...], metered: bool, duty_unseen: bool) -> bool:
    """Whether the record is this house's zones, and none of its windows was closed on a reading nobody could tell.

    Two kinds were: a pump-off window of an unmetered pump before ``pump_off_confirmed``, and, where a heat meter
    runs with no entity naming the pump's duty, planned hot water read as no heat before ``seed_position`` (#5067)."""
    zones, confirmed = raw.get("zones"), raw.get("pump_off_confirmed", False)
    if not (isinstance(zones, dict) and set(zones) == set(ids) and isinstance(confirmed, bool)):
        return False
    return (confirmed or metered) and ("seed_position" in raw or not duty_unseen)


def _load_learner(
    lr: EmitterLearner, raw: Any, p: ThermalParameters, raw_evidence: Any = None, *, metered: bool = False, duty_unseen: bool = False,
) -> None:
    specs = zone_specs(p)
    if not isinstance(raw, dict) or not raw.get("zones"):
        lr._sync_specs(specs)
        lr.seed_from_evidence(raw_evidence, p)
        return
    ids = tuple(s.zone_id for s in specs)
    if not _trusted_record(raw, ids, metered, duty_unseen):
        lr._sync_specs(specs)
        return
    try:
        a_mat, b_vec, prior = _parse_matrices(raw, len(ids))
        fps, z_counts = _parse_zone_payload(raw["zones"], ids)
        cnt, sd_flag, seed_flag = _parse_header(raw)
        esum, ewt, emax = _finite_real(raw.get("excess_sum", 0.0)), _finite_real(raw.get("excess_weight", 0.0)), _finite_real(raw.get("excess_max", 0.0))
        on_r = [_finite_real(x) for x in raw.get("on_residuals", ())][-50:]
        off_r = [_finite_real(x) for x in raw.get("off_residuals", ())][-50:]
        if "seed_position" not in raw:
            law = _old_law(specs, p.nzone_active, esum / ewt if ewt > 0.0 else 0.0)
            a_mat, b_vec, prior = _moved_start(a_mat, b_vec, prior if seed_flag else None, max(0, cnt) + max(z_counts), specs, law)
        seed_position = _finite_real(raw.get("seed_position", float(seed_flag)))
        lr.zone_ids, lr._specs, lr._fingerprints = ids, specs, fps
        lr._prior_scales, lr.A, lr.B = prior.copy(), a_mat, b_vec
        lr.scales, lr.seed_position = lr._solved(), min(1.0, max(0.0, seed_position))
        lr.count, lr.zone_counts = max(0, cnt), z_counts
        lr.excess_sum, lr.excess_weight, lr.excess_max = max(0.0, esum), max(0.0, ewt), max(0.0, emax)
        lr.states_disagree, lr.seeded_from_evidence = sd_flag, seed_flag
        lr.on_residuals, lr.off_residuals = on_r, off_r
        lr._sync_specs(specs)
        lr._update_reason()
    except (KeyError, TypeError, ValueError, OverflowError):
        lr._sync_specs(specs)


def _plan_stay_reason(p: ThermalParameters) -> str | None:
    """Why the plan keeps the nameplate conductance instead of learned emitter strength, or None."""
    stay = evidence_stay(p)
    if stay != "zone_groups":
        return stay
    if p.one_store:
        return "combi"
    return "second_source" if p.second_source else None


def _stay_diag_row(
    lr: EmitterLearner, k: int, spec: ZoneSpec, sd: float, stay: str, plan_ua: float | None,
) -> dict[str, Any]:
    val = spec.first_total if plan_ua is None else plan_ua
    return {
        "zone_id": spec.zone_id, "scale": 1.0, "value": round(float(val), 4),
        "first_value": round(float(spec.first_total), 4), "uncertainty": round(float(sd), 4),
        "source": "nameplate", "count": int(lr.count), "zone_count": int(lr.zone_counts[k]),
        "reason": stay, "help": None,
        "learned_up_to_c": round(PUBLISH_ROOM_C + lr.excess_max, 1) if lr.excess_max > 0.0 else None,
    }


def _zone_diag_row(
    lr: EmitterLearner, k: int, spec: ZoneSpec, sd: float,
    stay: str | None = None, plan_ua: float | None = None,
) -> dict[str, Any]:
    if stay is not None:
        return _stay_diag_row(lr, k, spec, sd, stay, plan_ua)
    has_learned = lr.count > 0 or lr.zone_counts[k] > 0
    help_hint: str | None = None
    if lr.states_disagree:
        why: str | None = "states_disagree"
    elif lr.reason in ("no_outlet", "no_pump_heat"):
        why = lr.reason
    elif sd > TOTAL_ONLY_SD and has_learned:
        why = "total_only"
        help_hint = (
            "no_sensor" if k < len(lr._last_rooms_read) and not lr._last_rooms_read[k]
            else ("calling_unknown" if k < len(lr._last_calling_known) and not lr._last_calling_known[k] else None)
        )
    else:
        why = None if has_learned else lr.reason
    return {
        "zone_id": spec.zone_id, "scale": round(float(lr.scales[k]), 4),
        "value": round(float(lr.scales[k]) * spec.first_total, 4),
        "first_value": round(float(spec.first_total), 4), "uncertainty": round(float(sd), 4),
        "source": "learned" if has_learned else "nameplate",
        "count": int(lr.count), "zone_count": int(lr.zone_counts[k]), "reason": why, "help": help_hint,
        "learned_up_to_c": round(PUBLISH_ROOM_C + lr.excess_max, 1) if lr.excess_max > 0.0 else None,
    }


def _diagnostics_view(lr: EmitterLearner, p: ThermalParameters) -> dict[str, Any]:
    lr.ensure_specs(p)
    stay = _plan_stay_reason(p)
    plan_uas = zone_conductances(p) if stay is not None else ()
    rows = [
        _zone_diag_row(lr, k, sp, sd, stay, plan_uas[k] if k < len(plan_uas) else None)
        for k, (sp, sd) in enumerate(zip(lr._specs, lr.rel_uncertainties()))
    ]
    stay_sc = np.array([u / sp.first_total for u, sp in zip(plan_uas, lr._specs)], dtype=float) if stay is not None else None
    outputs = {f"{int(w)}c": {"kw": round(kw, 4), "rel_sd": round(sd, 4)} for w in PUBLISH_WATER_C for kw, sd in (lr.output_at(w, scales=stay_sc),)}
    disagree = (
        {"on_mean": round(sum(lr.on_residuals) / len(lr.on_residuals), 4), "off_mean": round(sum(lr.off_residuals) / len(lr.off_residuals), 4)}
        if lr.states_disagree and lr.on_residuals and lr.off_residuals else None
    )
    return {
        "zones": rows, "stands_still": stay or lr.reason, "windows": int(lr.count),
        "excess_avg_k": round(lr.excess_avg_k, 2), "excess_max_k": round(lr.excess_max, 2),
        "learned_up_to_c": round(PUBLISH_ROOM_C + lr.excess_max, 1) if lr.excess_max > 0.0 else None,
        "outputs_at_c": outputs, "states_disagree": disagree,
    }


class EmitterLearner:
    """Per-zone Bayesian least-squares learner on top of each zone's first values."""

    def __init__(self) -> None:
        self.zone_ids: tuple[str, ...] = ()
        self._specs: tuple[ZoneSpec, ...] = ()
        self._fingerprints: dict[str, tuple[float, ...]] = {}
        self._prior_scales: np.ndarray = np.zeros(0)
        self.scales: np.ndarray = np.zeros(0)
        self.A: np.ndarray = np.zeros((0, 0))
        self.B: np.ndarray = np.zeros(0)
        self.count: int = 0
        self.zone_counts: list[int] = []
        self.excess_sum: float = 0.0
        self.excess_weight: float = 0.0
        self.excess_max: float = 0.0
        self.on_residuals: list[float] = []
        self.off_residuals: list[float] = []
        self.states_disagree: bool = False
        self.reason: str | None = "collecting"
        self.seeded_from_evidence: bool = False
        self.seed_position: float = 0.0
        self._last_h: float | None = None
        self._last_obs_h: float | None = None
        self._last_tank_c: float | None = None
        self._last_pump_on: bool = False
        self._resume_h: float | None = None
        self._slabs_c: dict[int, float] = {}
        self._draw_kw: float | None = None
        self._store_win: _StoreWindow | None = None
        self._day_win: _DayWindow | None = None
        self._last_separable: tuple[bool, ...] = ()
        self._last_rooms_read: tuple[bool, ...] = ()
        self._last_calling_known: tuple[bool, ...] = ()

    def _fade(self, now_h: float) -> None:
        if self._last_h is not None and now_h > self._last_h:
            w = 0.5 ** ((now_h - self._last_h) / HALF_LIFE_H)
            a0, b0 = _prior_mats(self._prior_scales)
            self.A = a0 + w * (self.A - a0)
            self.B = b0 + w * (self.B - b0)
        self._last_h = now_h

    def _reset_changed_zones(self, specs: tuple[ZoneSpec, ...], changed: list[int]) -> None:
        for i in changed:
            self._fingerprints[specs[i].zone_id] = specs[i].ua_fingerprint
            self._prior_scales[i] = specs[i].start
            self.A[i, :] = self.A[:, i] = 0.0
        a0, b0 = _prior_mats(self._prior_scales)
        for i in changed:
            self.A[i, i], self.B[i], self.zone_counts[i] = a0[i, i], b0[i], 0
            self._slabs_c.pop(i, None)
        self.scales = self._solved()
        self._store_win = self._day_win = None

    def _solved(self) -> np.ndarray:
        return solve_bounded(self.A, self.B, SCALE_MIN * np.minimum(1.0, self._prior_scales), SCALE_MAX * np.maximum(1.0, self._prior_scales))

    def _follow_start(self, start: np.ndarray) -> None:
        """Learn on from ``start``, the nameplate's strengths as configured now, with every sample kept."""
        (a0, b0), (a1, b1) = _prior_mats(self._prior_scales), _prior_mats(start)
        self.A, self.B, self._prior_scales = self.A - a0 + a1, self.B - b0 + b1, start
        self.scales = self._solved()

    def _sync_specs(self, specs: tuple[ZoneSpec, ...], prior_override: dict[str, float] | None = None) -> None:
        ids = tuple(s.zone_id for s in specs)
        if ids != self.zone_ids:
            self.zone_ids, self._specs = ids, specs
            self._fingerprints = {s.zone_id: s.ua_fingerprint for s in specs}
            self._prior_scales = np.array([
                float(np.clip(prior_override[s.zone_id], SCALE_MIN, SCALE_MAX)) if prior_override and s.zone_id in prior_override else s.start
                for s in specs
            ], dtype=float)
            self.A, self.B = _prior_mats(self._prior_scales)
            self.scales = self._solved()
            self.count, self.zone_counts = 0, [0] * len(ids)
            self.excess_sum = self.excess_weight = self.excess_max = 0.0
            self.on_residuals.clear()
            self.off_residuals.clear()
            self.states_disagree = False
            self._slabs_c.clear()
            self._store_win = self._day_win = self._last_h = self._draw_kw = None
            return
        self._specs = specs
        changed = [i for i, s in enumerate(specs) if self._fingerprints.get(s.zone_id) != s.ua_fingerprint]
        if changed:
            self._reset_changed_zones(specs, changed)
        start = _starts(specs)
        if not self.seeded_from_evidence and not np.allclose(self._prior_scales, start, rtol=1e-9, atol=0.0):
            self._follow_start(start)

    def _record_state_residual(self, w: _StoreWindow, drawn: float) -> None:
        if drawn <= 0.0:
            return
        rel = (drawn - float(w.unit_kwh @ self.scales)) / drawn
        if w.on_kwh > 0.25 * drawn and not w.off_seen:
            self.on_residuals = (self.on_residuals + [rel])[-50:]
        elif w.on_kwh <= 1e-6 and w.off_seen:
            self.off_residuals = (self.off_residuals + [rel])[-50:]
        if len(self.on_residuals) >= DISAGREE_MIN_WINDOWS and len(self.off_residuals) >= DISAGREE_MIN_WINDOWS:
            self.states_disagree = abs(sum(self.on_residuals) / len(self.on_residuals) - sum(self.off_residuals) / len(self.off_residuals)) > DISAGREE_MAX_GAP

    def _commit_store_window(self, s: Sample, w: _StoreWindow, el: float, drawn: float) -> bool:
        assert s.tank_c is not None
        self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(w.unit_kwh), dtype=float))
        if self.states_disagree:
            self._record_state_residual(w, drawn)
            return False
        prev_scales, h_vec = self.scales.copy(), w.unit_kwh
        self._fade(s.hour)
        slab_kwh = drawn * SLAB_ERR_K * el * sum(sp.first_total for sp in self._specs if sp.has_slab) / max(float(h_vec.sum()), 0.01)
        var = STORE_CORR_FACTOR * ((STORE_ERR_BASE_KWH + STORE_ERR_DRAW_FRAC * drawn + _unsure_kwh(drawn, float(h_vec @ self.scales))) ** 2 + slab_kwh ** 2)
        self.A = self.A + np.outer(h_vec, h_vec) / var
        self.B = self.B + h_vec * drawn / var
        self.scales = self._solved()
        if np.any(np.abs(self.scales - prev_scales) > 0.15 * prev_scales):
            self.on_residuals.clear()
            self.off_residuals.clear()
        self._record_state_residual(w, drawn)
        self.count += 1
        self._draw_kw = drawn / el
        self.excess_sum += w.rad_excess_num
        self.excess_weight += w.rad_excess_den
        self.excess_max = max(self.excess_max, w.excess_max)
        return True

    def _step_store(self, s: Sample, dt_h: float, unit_kw: np.ndarray, rad_xw: float, rad_kw: float) -> bool:
        assert s.tank_c is not None
        w = self._store_win
        if w is None:
            self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
            return False
        w.accumulate(self._specs, s, dt_h, unit_kw, rad_xw, rad_kw)
        el = s.hour - w.start_h
        drawn = w.heat_kwh - w.loss_kwh - s.tank_capacity_kwh_per_k * (s.tank_c - w.start_tank_c)
        if el < WINDOW_MIN_H or drawn <= max(s.tank_capacity_kwh_per_k, WINDOW_MIN_KWH):
            if el >= WINDOW_MAX_H:
                self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
            return False
        return self._commit_store_window(s, w, el, drawn)

    def _commit_day(self, specs: tuple[ZoneSpec, ...], s: Sample, w: _DayWindow, nodes: list[float]) -> bool:
        if self.states_disagree:
            return False
        updated = False
        self._fade(s.hour)
        for k, sp in enumerate(specs):
            t_start, t_end = w.start_rooms[k], s.rooms_c[k]
            if t_start is None or t_end is None or not s.separable[k] or w.unit_kwh[k] <= 0.0:
                continue
            slab_delta = sp.slab_mass_kwh_per_k * (nodes[k] - ss) if sp.has_slab and (ss := w.start_slabs[k]) is not None else 0.0
            used = w.loss_kwh[k] + w.ex_kwh[k] - w.gains_kwh[k] + sp.air_mass_kwh_per_k * (t_end - t_start) + slab_delta
            if used <= 0.0:
                continue
            h_k = float(w.unit_kwh[k])
            step_kwh = HALF_STEP_K * math.sqrt(2.0) * sp.air_mass_kwh_per_k
            var = ((LOSS_ERR_FRAC * w.loss_kwh[k]) ** 2 + (EXCHANGE_ERR_FRAC * w.ex_kwh[k]) ** 2 + step_kwh ** 2
                   + _unsure_kwh(used, h_k * float(self.scales[k])) ** 2) * DAY_CORR_FACTOR
            self.A[k, k] += (h_k * h_k) / var
            self.B[k] += (h_k * used) / var
            self.zone_counts[k] += 1
            updated = True
        if updated:
            self.scales = self._solved()
        return updated

    def _step_day(self, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, unit_kw: np.ndarray, nodes: list[float]) -> bool:
        if self._day_win is None:
            self._day_win = _new_day_win(specs, s, nodes)
            return False
        w = self._day_win
        w.accumulate(specs, s, dt_h, unit_kw)
        if s.hour - w.start_h < DAY_WINDOW_H - 1e-6:
            return False
        self._day_win = _new_day_win(specs, s, nodes)
        return self._commit_day(specs, s, w, nodes)

    def ensure_specs(self, p: ThermalParameters) -> None:
        self._sync_specs(zone_specs(p))

    def seed_from_evidence(self, raw_evidence: Any, p: ThermalParameters) -> bool:
        """Read Part 1's stored position once when ``emitter_output`` is not yet stored."""
        if self.seeded_from_evidence or self.count > 0 or any(self.zone_counts):
            return False
        seeded = seed_scales_from_evidence(raw_evidence, p)
        if not seeded:
            return False
        self.zone_ids = ()
        self._sync_specs(zone_specs(p), prior_override=seeded)
        self.seeded_from_evidence, self.seed_position = True, min(1.0, float(raw_evidence["position"]))
        return True

    @property
    def evidence(self) -> float:
        """How much of the strengths is the house's own evidence, 0 to 1: of what is known along the best
        measured mix of the zones, the part the samples gave, on top of the position a seed began at.

        A sample is read by the emitters' bent law and this is how far the plan's bend has come, so one
        that agrees with the plan leaves the output at its own excess where it was."""
        sd = PRIOR_REL_SD * self._prior_scales
        known = float(np.linalg.eigvalsh(self.A * np.outer(sd, sd))[-1]) if len(sd) else 1.0
        return 1.0 - (1.0 - self.seed_position) / max(known, 1.0)

    def in_use(self, p: ThermalParameters) -> tuple[tuple[tuple[str, float], ...], float]:
        """The strengths and the evidence the plan spends: none of either before the first sample or seed."""
        strengths = self.strengths(p)
        informed = self.count > 0 or any(self.zone_counts) or self.seeded_from_evidence
        return (strengths, self.evidence) if informed else ((), 0.0)

    def strengths(self, p: ThermalParameters) -> tuple[tuple[str, float], ...]:
        self.ensure_specs(p)
        return tuple((zid, float(sc)) for zid, sc in zip(self.zone_ids, self.scales))

    def observe(self, p: ThermalParameters, s: Sample) -> bool:
        specs = zone_specs(p)
        self._sync_specs(specs)
        self._last_separable, self._last_rooms_read = s.separable, tuple(r is not None for r in s.rooms_c)
        self._last_calling_known = tuple(t is not None for t in s.thermostat_open)
        dt_h = 0.0 if self._last_obs_h is None else s.hour - self._last_obs_h
        prev_tank, prev_pump = self._last_tank_c, self._last_pump_on
        self._last_obs_h, self._last_tank_c, self._last_pump_on = s.hour, s.tank_c, s.pump_on
        blocked, why = _gate_reason(self, s, dt_h, prev_tank, prev_pump)
        if blocked:
            return _void_learner(self, why or "collecting")
        open_parts = _open_parts(specs, s)
        nodes = _carry_slabs(self, specs, s, dt_h, open_parts)
        unit_kw, rad_xw, rad_kw = _step_units(specs, s, nodes, open_parts)
        closed = self._step_day(specs, s, dt_h, unit_kw, nodes) if not s.room_frozen else self._drop_day()
        if _skip_unmetered_store(self, s):
            return closed
        closed |= self._step_store(s, dt_h, unit_kw, rad_xw, rad_kw)
        self._update_reason()
        return closed

    def _drop_day(self) -> bool:
        self._day_win = None
        return False

    def _update_reason(self) -> None:
        if self.states_disagree:
            self.reason = "states_disagree"
        elif self.count == 0 and not any(self.zone_counts):
            self.reason = "collecting"
        else:
            self.reason = "total_only" if any(sd > TOTAL_ONLY_SD for sd in self.rel_uncertainties()) else None

    def covariance(self) -> np.ndarray:
        if len(self.A) == 0:
            return np.zeros((0, 0))
        try:
            return np.asarray(np.linalg.inv(self.A), dtype=float)
        except np.linalg.LinAlgError:
            return np.diag(1.0 / np.maximum(np.diag(self.A), 1e-12))

    def rel_uncertainties(self) -> list[float]:
        cov = self.covariance()
        return [float(math.sqrt(max(0.0, cov[k, k])) / max(float(self.scales[k]), 1e-6)) for k in range(len(self.scales))]

    @property
    def excess_avg_k(self) -> float:
        return self.excess_sum / self.excess_weight if self.excess_weight > 0.0 else 0.0

    def output_at(self, water_c: float, room_c: float = PUBLISH_ROOM_C, scales: np.ndarray | None = None) -> tuple[float, float]:
        if not self._specs:
            return 0.0, 0.0
        sc = self.scales if scales is None else scales
        draws = [_zone_unit_draw(sp, water_c, room_c, room_c + 2.0 if sp.has_slab else None, 1.0, self.evidence) for sp in self._specs]
        h_vec = np.array([d[0] for d in draws], dtype=float)
        q_rad = sum(float(sc[k]) * draws[k][2] for k in range(len(self._specs)))
        total = float(h_vec @ sc)
        if total <= 1e-9:
            return 0.0, 0.0
        var = max(0.0, float(h_vec @ self.covariance() @ h_vec))
        if self.excess_weight > 0.0 and q_rad > 0.0:
            exp_term = q_rad * EXPONENT_SD * abs(math.log(max(water_c - room_c, 1e-3) / max(self.excess_avg_k, 1.0)))
            var += exp_term * exp_term
        return total, float(math.sqrt(var) / total)

    def as_dict(self) -> dict[str, Any]:
        return _learner_as_dict(self)

    def load(self, raw: Any, p: ThermalParameters, raw_evidence: Any = None, *, metered: bool = False, duty_unseen: bool = False) -> None:
        _load_learner(self, raw, p, raw_evidence, metered=metered, duty_unseen=duty_unseen)

    def diagnostics_view(self, p: ThermalParameters) -> dict[str, Any]:
        return _diagnostics_view(self, p)
