"""Per-zone emitter strength learner driven by the store's heat balance and daily zone use.

One dimensionless strength factor per zone (0.1 to 5.0 times its first value),
for any number of zones and any mix of emitter kinds within a zone. Inside a
mixed zone the entered proportions between kinds stay as configured.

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
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from .emitters import (
    EMITTER_FAN_CONVECTORS, EMITTER_FLOOR, LAWS, buffer_capacity, configured_loss,
    emitter_ends, floor_slabs, heat_shares, house_emitters, steepening, zone_entries, zone_ids,
)
from .valve_store import buffer_loss_kw

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

#: Multiplier bounds relative to each zone's first value.
SCALE_MIN, SCALE_MAX = 0.1, 5.0
#: Prior relative uncertainty on the starting value (Part 1's position or 1.0).
PRIOR_REL_SD = 0.7
#: Store-balance window bounds (hours) and minimum draw (kWh).
WINDOW_MIN_H, WINDOW_MAX_H, WINDOW_MIN_KWH = 0.99, 6.0, 0.5
#: Daily per-zone balance window (hours).
DAY_WINDOW_H = 24.0
#: Rest after a missing reading or gap (hours), and maximum step gap (hours).
SETTLE_H, MAX_GAP_H = 2.0, 1.25
#: Store-balance observation error: base kWh, draw fraction, and correlation factor.
STORE_ERR_BASE_KWH, STORE_ERR_DRAW_FRAC, STORE_CORR_FACTOR = 0.1, 0.15, 9.0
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
    sized: bool = False

    @property
    def has_slab(self) -> bool:
        return self.slab_mass_kwh_per_k > 0.0 and self.slab_transfer_kw_per_k > 0.0

    @property
    def first_total(self) -> float:
        return sum(ua for _, ua, _ in self.first_values)

    @property
    def fingerprint(self) -> tuple[float, ...]:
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


@dataclass
class _DayWindow:
    start_h: float
    start_rooms: list[float | None]
    start_slabs: list[float | None]
    unit_kwh: np.ndarray
    loss_kwh: np.ndarray
    ex_kwh: np.ndarray
    gains_kwh: np.ndarray


def solve_bounded(
    a_mat: np.ndarray, b_vec: np.ndarray, lo: float = SCALE_MIN, hi: float = SCALE_MAX,
) -> np.ndarray:
    """Minimize ``0.5 * x' A x - b' x`` subject to ``lo <= x <= hi``."""
    n = len(b_vec)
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
            x[i] = float(np.clip((float(b_vec[i]) - off) / diag, lo, hi))
    return np.asarray(x, dtype=float)


def zone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    """Build per-zone static specs in zone order from ``ThermalParameters``."""
    if p.nzone_active:
        return _nzone_specs(p)
    ids = zone_ids(p.two_zone_enabled)
    floors = floor_slabs(p)
    shares = heat_shares(p)
    entries = zone_entries(p)
    _, first_all = emitter_ends(p)
    first_tail = list(first_all[-sum(len(e) for e in entries):])
    air_masses = (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass) if p.two_zone_enabled else (p.room_thermal_mass,)
    losses = (p.upper_floor_heat_loss, p.lower_floor_heat_loss) if p.two_zone_enabled else (p.heat_loss_coefficient,)
    idx = 0
    out: list[ZoneSpec] = []
    for k, (zid, z_entries, share, slab) in enumerate(zip(ids, entries, shares, floors)):
        circuits: list[tuple[str, float, float]] = []
        sized = any(one.size is not None for one in z_entries)
        for one in z_entries:
            circuits.append((one.kind, float(first_tail[idx]), LAWS[one.kind].bend))
            idx += 1
        out.append(ZoneSpec(
            zone_id=zid,
            first_values=tuple(circuits),
            air_mass_kwh_per_k=float(air_masses[k]),
            configured_loss_kw_per_k=float(losses[k]),
            internal_gain_kw=float(p.internal_gains * share),
            slab_mass_kwh_per_k=float(slab.mass) if slab is not None else 0.0,
            slab_transfer_kw_per_k=float(slab.transfer) if slab is not None else 0.0,
            direct_to_tank=bool(p.slab_fed_direct and slab is not None),
            sized=sized,
        ))
    return tuple(out)


def _nzone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    """Per-zone specs for zone-group installs, sized on configured loss shares."""
    from .emitters import DESIGN_LIFT_K, SERIES_CAP
    groups = p.zone_groups
    total_loss = sum(g.ua_share for g in groups) or 1.0
    total_area = sum(g.area_share for g in groups) or float(len(groups) or 1)
    out: list[ZoneSpec] = []
    for g in groups:
        is_slab = g.emitter_kind == "slab"
        law = LAWS[EMITTER_FLOOR if is_slab else "radiators"]
        want = g.ua_share * DESIGN_LIFT_K / law.design_k / float(steepening(law.design_k, law.bend))
        if is_slab and g.slab_transfer_kw_per_k > 0.0:
            ua1 = min(want * g.slab_transfer_kw_per_k / (g.slab_transfer_kw_per_k - want) if g.slab_transfer_kw_per_k > want else math.inf, SERIES_CAP * want)
        else:
            ua1 = want
        out.append(ZoneSpec(
            zone_id=g.group_id,
            first_values=((EMITTER_FLOOR if is_slab else "radiators", float(ua1), law.bend),),
            air_mass_kwh_per_k=float(g.thermal_mass_kwh_per_k),
            configured_loss_kw_per_k=float(p.heat_loss_coefficient * g.ua_share / total_loss) if total_loss > 0.0 else float(g.ua_share),
            internal_gain_kw=float(p.internal_gains * g.area_share / total_area),
            slab_mass_kwh_per_k=float(g.slab_mass_kwh_per_k) if is_slab else 0.0,
            slab_transfer_kw_per_k=float(g.slab_transfer_kw_per_k) if is_slab else 0.0,
            direct_to_tank=bool(g.bypasses_valve),
            sized=False,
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
    specs = zone_specs(p)
    today_all, first_all = emitter_ends(p)
    entries = zone_entries(p)
    n_tot = sum(len(e) for e in entries)
    if len(today_all) < n_tot or len(first_all) < n_tot:
        return None
    today_tail = today_all[-n_tot:]
    first_tail = first_all[-n_tot:]
    out: dict[str, float] = {}
    idx = 0
    for spec, z_entries in zip(specs, entries):
        num = den = 0.0
        for _ in z_entries:
            t_ua, f_ua = max(float(today_tail[idx]), 1e-9), max(float(first_tail[idx]), 1e-9)
            num += (t_ua ** (1.0 - pos)) * (f_ua ** pos)
            den += f_ua
            idx += 1
        if den > 0.0:
            out[spec.zone_id] = float(np.clip(num / den, SCALE_MIN, SCALE_MAX))
    return out or None


def _zone_unit_draw(
    spec: ZoneSpec, water_c: float, air_c: float, slab_c: float | None, open_part: float,
) -> tuple[float, float, float, float]:
    """Return ``(total_kw, slab_kw, rad_kw, rad_excess_weighted)`` at scale 1.0."""
    if open_part <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    total = slab_kw = rad_kw = rad_xw = 0.0
    for kind, ua1, bend in spec.first_values:
        node_c = slab_c if (kind == EMITTER_FLOOR and slab_c is not None) else air_c
        excess = max(0.0, water_c - node_c)
        kw = ua1 * excess * float(steepening(excess, bend)) * open_part
        total += kw
        if kind == EMITTER_FLOOR:
            slab_kw += kw
        elif bend > 0.0:
            rad_kw += kw
            rad_xw += kw * excess
    return total, slab_kw, rad_kw, rad_xw


def _exchange_matrix(p: ThermalParameters) -> tuple[tuple[float, ...], ...]:
    """Configured inter-zone exchange matrix, kW/K."""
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
    if p.two_zone_enabled:
        ex = float(p.inter_zone_transfer)
        return ((0.0, ex), (ex, 0.0))
    return ((0.0,),)


def make_sample(
    p: ThermalParameters,
    hour: float,
    *,
    tank_c: float | None,
    outlet_c: float | None,
    rooms_c: tuple[float | None, ...],
    outdoor_c: float,
    pump_heat_kw: float | None,
    pump_on: bool,
    has_heat_meter: bool,
    has_outlet: bool,
    water_moves: tuple[bool, ...] | None = None,
    thermostat_open: tuple[float | None, ...] | None = None,
    separable: tuple[bool, ...] | None = None,
    refused: bool = False,
    room_frozen: bool = False,
    reading_valid: bool = True,
    unmetered_heat: bool = False,
    store_stopped_reason: str | None = None,
) -> Sample:
    """Build a :class:`Sample` using ``p``'s tank capacity, standing loss, and exchange."""
    k = len(zone_specs(p))
    return Sample(
        hour=hour,
        tank_c=tank_c,
        outlet_c=outlet_c,
        rooms_c=rooms_c,
        outdoor_c=outdoor_c,
        pump_heat_kw=pump_heat_kw,
        pump_on=pump_on,
        has_heat_meter=has_heat_meter,
        has_outlet=has_outlet,
        tank_capacity_kwh_per_k=buffer_capacity(p),
        tank_loss_kw=float(buffer_loss_kw(p, tank_c)) if tank_c is not None else 0.0,
        house_loss_scale=float(p.house_heat_loss_scale),
        exchange_kw_per_k=_exchange_matrix(p),
        water_moves=(True,) * k if water_moves is None else water_moves,
        thermostat_open=(None,) * k if thermostat_open is None else thermostat_open,
        separable=(True,) * k if separable is None else separable,
        refused=refused,
        room_frozen=room_frozen,
        reading_valid=reading_valid,
        unmetered_heat=unmetered_heat,
        store_stopped_reason=store_stopped_reason,
    )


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
        self._last_h: float | None = None
        self._last_obs_h: float | None = None
        self._last_tank_c: float | None = None
        self._last_pump_on: bool = False
        self._resume_h: float = -math.inf
        self._slabs_c: dict[int, float] = {}
        self._draw_kw: float | None = None
        self._store_win: _StoreWindow | None = None
        self._day_win: _DayWindow | None = None
        self._last_separable: tuple[bool, ...] = ()
        self._last_rooms_read: tuple[bool, ...] = ()
        self._last_calling_known: tuple[bool, ...] = ()

    def _prior_mats(self) -> tuple[np.ndarray, np.ndarray]:
        inv_var = np.full(len(self._prior_scales), 1.0 / (PRIOR_REL_SD ** 2), dtype=float)
        return np.diag(inv_var), inv_var * self._prior_scales

    def _sync_specs(self, specs: tuple[ZoneSpec, ...], prior_override: dict[str, float] | None = None) -> None:
        ids = tuple(s.zone_id for s in specs)
        if ids != self.zone_ids:
            self.zone_ids = ids
            self._specs = specs
            self._fingerprints = {s.zone_id: s.fingerprint for s in specs}
            self._prior_scales = np.array([
                float(np.clip(prior_override[z], SCALE_MIN, SCALE_MAX)) if prior_override and z in prior_override else 1.0
                for z in ids
            ], dtype=float)
            self.scales = self._prior_scales.copy()
            self.A, self.B = self._prior_mats()
            self.count = 0
            self.zone_counts = [0] * len(ids)
            self.excess_sum = self.excess_weight = self.excess_max = 0.0
            self.on_residuals.clear()
            self.off_residuals.clear()
            self.states_disagree = False
            self._slabs_c.clear()
            self._store_win = None
            self._day_win = None
            self._last_h = None
            self._draw_kw = None
            return
        self._specs = specs
        changed = [i for i, s in enumerate(specs) if self._fingerprints.get(s.zone_id) != s.fingerprint]
        if changed:
            for i in changed:
                self._fingerprints[specs[i].zone_id] = specs[i].fingerprint
                self._prior_scales[i] = 1.0
                self.A[i, :] = 0.0
                self.A[:, i] = 0.0
                self.A[i, i] = 1.0 / (PRIOR_REL_SD ** 2)
                self.B[i] = self.A[i, i] * self._prior_scales[i]
                self.zone_counts[i] = 0
                self._slabs_c.pop(i, None)
            self.scales = solve_bounded(self.A, self.B)
            self._store_win = None
            self._day_win = None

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
        self.seeded_from_evidence = True
        return True

    def strengths(self, p: ThermalParameters) -> tuple[tuple[str, float], ...]:
        """Current learned strength multipliers in ``p``'s zone order."""
        self.ensure_specs(p)
        return tuple((zid, float(sc)) for zid, sc in zip(self.zone_ids, self.scales))

    def _fade(self, now_h: float) -> None:
        if self._last_h is not None and now_h > self._last_h:
            w = 0.5 ** ((now_h - self._last_h) / HALF_LIFE_H)
            a0, b0 = self._prior_mats()
            self.A = a0 + w * (self.A - a0)
            self.B = b0 + w * (self.B - b0)
        self._last_h = now_h

    def _carry_slabs(
        self, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, open_parts: list[float],
    ) -> list[float]:
        """Advance each slab using the measured draw times its modelled share, never the learned value."""
        assert s.outlet_c is not None and s.tank_c is not None
        rooms = [s.rooms_c[k] if s.rooms_c[k] is not None else 21.0 for k in range(len(specs))]
        nodes: list[float] = [self._slabs_c.get(k, rooms[k] + 1.5) for k in range(len(specs))]
        slab_kws: list[float] = []
        tot_kw = 0.0
        for k, spec in enumerate(specs):
            water = s.tank_c if spec.direct_to_tank else s.outlet_c
            q1, sq1, _, _ = _zone_unit_draw(spec, water, rooms[k], nodes[k] if spec.has_slab else None, open_parts[k])
            sc = float(self.scales[k])
            tot_kw += sc * q1
            slab_kws.append(sc * sq1)
        for k, spec in enumerate(specs):
            if not spec.has_slab:
                continue
            if k not in self._slabs_c:
                # Open at room + 1.5 K (or equilibrium from configured loss if draw known).
                nodes[k] = rooms[k] + 1.5
            if dt_h > 0.0:
                if self._draw_kw is not None:
                    q_in = self._draw_kw * (slab_kws[k] / tot_kw if tot_kw > 1e-6 else 0.0)
                else:
                    q_in = spec.configured_loss_kw_per_k * s.house_loss_scale * max(0.0, rooms[k] - s.outdoor_c)
                settled = rooms[k] + q_in / spec.slab_transfer_kw_per_k
                nodes[k] = float(settled + (nodes[k] - settled) * math.exp(-spec.slab_transfer_kw_per_k * dt_h / spec.slab_mass_kwh_per_k))
            self._slabs_c[k] = nodes[k]
        return nodes

    def observe(self, p: ThermalParameters, s: Sample) -> bool:
        """Process one cycle's readings; True when a store or daily window closed and persisted state changed."""
        specs = zone_specs(p)
        self._sync_specs(specs)
        self._last_separable = s.separable
        self._last_rooms_read = tuple(r is not None for r in s.rooms_c)
        self._last_calling_known = tuple(t is not None for t in s.thermostat_open)

        prev_h = self._last_obs_h
        dt_h = 0.0 if prev_h is None else s.hour - prev_h
        prev_tank, prev_pump = self._last_tank_c, self._last_pump_on
        self._last_obs_h, self._last_tank_c, self._last_pump_on = s.hour, s.tank_c, s.pump_on

        if not s.has_outlet:
            return self._void("no_outlet")
        if s.store_stopped_reason is not None:
            return self._void(s.store_stopped_reason)
        if not s.reading_valid or s.tank_c is None or s.outlet_c is None or not 0.0 <= dt_h <= MAX_GAP_H:
            self._resume_h = s.hour + SETTLE_H
            return self._void("collecting")
        if s.pump_on and not s.has_heat_meter:
            self._store_win = None
            self.reason = "collecting"
        unmetered = s.unmetered_heat or (
            not prev_pump and not s.pump_on and prev_tank is not None and s.tank_c > prev_tank + UNMETERED_RISE_K
        )
        if s.refused or not any(s.water_moves) or unmetered or s.hour < self._resume_h:
            return self._void("collecting")

        open_parts = [
            0.0 if not s.water_moves[k] else (CLOSED_THERMOSTAT_PART if s.thermostat_open[k] is not None and s.thermostat_open[k] <= CLOSED_THERMOSTAT_PART else 1.0)
            for k in range(len(specs))
        ]
        nodes = self._carry_slabs(specs, s, dt_h, open_parts)
        unit_kw, rad_xw, rad_kw = self._step_units(specs, s, nodes, open_parts)

        closed = False
        if not s.room_frozen:
            closed |= self._step_day(specs, s, dt_h, unit_kw, nodes)
        else:
            self._day_win = None
        if s.pump_on and not s.has_heat_meter:
            self._store_win = None
            return closed
        if s.pump_heat_kw is None and s.pump_on:
            self._store_win = None
            return closed
        closed |= self._step_store(s, dt_h, unit_kw, rad_xw, rad_kw)
        self._update_reason()
        return closed

    def _step_units(
        self, specs: tuple[ZoneSpec, ...], s: Sample, nodes: list[float], open_parts: list[float],
    ) -> tuple[np.ndarray, float, float]:
        assert s.tank_c is not None and s.outlet_c is not None
        unit = np.zeros(len(specs), dtype=float)
        rad_xw = rad_kw = 0.0
        for k, spec in enumerate(specs):
            room = s.rooms_c[k] if s.rooms_c[k] is not None else 21.0
            water = s.tank_c if spec.direct_to_tank else s.outlet_c
            q1, _, rk, xw = _zone_unit_draw(spec, water, room, nodes[k] if spec.has_slab else None, open_parts[k])
            unit[k] = q1
            rad_kw += rk
            rad_xw += xw
        return unit, rad_xw, rad_kw

    def _void(self, why: str) -> bool:
        self._store_win = None
        self._day_win = None
        self.reason = "states_disagree" if self.states_disagree else why
        return False

    def _step_store(
        self, s: Sample, dt_h: float, unit_kw: np.ndarray, rad_xw: float, rad_kw: float,
    ) -> bool:
        assert s.tank_c is not None
        w = self._store_win
        if w is None:
            self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
            return False
        heat = float(s.pump_heat_kw or 0.0)
        w.unit_kwh += unit_kw * dt_h
        w.heat_kwh += heat * dt_h
        w.loss_kwh += s.tank_loss_kw * dt_h
        w.rad_excess_num += rad_xw * dt_h
        w.rad_excess_den += rad_kw * dt_h
        if s.pump_on:
            w.on_kwh += heat * dt_h
        else:
            w.off_seen = True
        if s.outlet_c is not None:
            for k, spec in enumerate(self._specs):
                if any(b > 0.0 for _, _, b in spec.first_values):
                    room = s.rooms_c[k] if s.rooms_c[k] is not None else 21.0
                    w.excess_max = max(w.excess_max, max(0.0, (s.tank_c if spec.direct_to_tank else s.outlet_c) - room))
        el = s.hour - w.start_h
        drawn = w.heat_kwh - w.loss_kwh - s.tank_capacity_kwh_per_k * (s.tank_c - w.start_tank_c)
        if el < WINDOW_MIN_H or drawn <= max(s.tank_capacity_kwh_per_k, WINDOW_MIN_KWH):
            if el >= WINDOW_MAX_H:
                self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
            return False
        self._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
        self._record_state_residual(w, drawn)
        if self.states_disagree:
            return False
        self._fade(s.hour)
        h_vec = w.unit_kwh
        var = STORE_CORR_FACTOR * ((STORE_ERR_BASE_KWH + STORE_ERR_DRAW_FRAC * drawn) ** 2)
        self.A = self.A + np.outer(h_vec, h_vec) / var
        self.B = self.B + h_vec * drawn / var
        self.scales = solve_bounded(self.A, self.B)
        self.count += 1
        self._draw_kw = drawn / el
        self.excess_sum += w.rad_excess_num
        self.excess_weight += w.rad_excess_den
        self.excess_max = max(self.excess_max, w.excess_max)
        return True

    def _record_state_residual(self, w: _StoreWindow, drawn: float) -> None:
        if drawn <= 0.0:
            return
        pred = float(w.unit_kwh @ self.scales)
        rel = (drawn - pred) / drawn
        if w.on_kwh > 0.25 * drawn and not w.off_seen:
            self.on_residuals = (self.on_residuals + [rel])[-50:]
        elif w.on_kwh <= 1e-6 and w.off_seen:
            self.off_residuals = (self.off_residuals + [rel])[-50:]
        if len(self.on_residuals) >= DISAGREE_MIN_WINDOWS and len(self.off_residuals) >= DISAGREE_MIN_WINDOWS:
            on_m = sum(self.on_residuals) / len(self.on_residuals)
            off_m = sum(self.off_residuals) / len(self.off_residuals)
            self.states_disagree = abs(on_m - off_m) > DISAGREE_MAX_GAP

    def _step_day(
        self, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, unit_kw: np.ndarray, nodes: list[float],
    ) -> bool:
        n = len(specs)
        w = self._day_win
        if w is None:
            self._day_win = _DayWindow(
                s.hour,
                list(s.rooms_c),
                [nodes[k] if specs[k].has_slab else None for k in range(n)],
                np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n),
            )
            return False
        w.unit_kwh += unit_kw * dt_h
        for k, spec in enumerate(specs):
            tk = s.rooms_c[k]
            if tk is None:
                w.start_rooms[k] = None
                continue
            w.loss_kwh[k] += spec.configured_loss_kw_per_k * s.house_loss_scale * (tk - s.outdoor_c) * dt_h
            ex_net = 0.0
            for j, cond in enumerate(s.exchange_kw_per_k[k]):
                if cond and s.rooms_c[j] is not None:
                    ex_net += cond * (tk - s.rooms_c[j])
            w.ex_kwh[k] += ex_net * dt_h
            w.gains_kwh[k] += spec.internal_gain_kw * dt_h
        if s.hour - w.start_h < DAY_WINDOW_H - 1e-6:
            return False
        self._day_win = _DayWindow(
            s.hour,
            list(s.rooms_c),
            [nodes[k] if specs[k].has_slab else None for k in range(n)],
            np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n),
        )
        if self.states_disagree:
            return False
        updated = False
        self._fade(s.hour)
        for k, spec in enumerate(specs):
            t_start, t_end = w.start_rooms[k], s.rooms_c[k]
            if t_start is None or t_end is None or not s.separable[k] or w.unit_kwh[k] <= 0.0:
                continue
            slab_delta = 0.0
            if spec.has_slab and w.start_slabs[k] is not None:
                slab_delta = spec.slab_mass_kwh_per_k * (nodes[k] - w.start_slabs[k])
            used = w.loss_kwh[k] + w.ex_kwh[k] - w.gains_kwh[k] + spec.air_mass_kwh_per_k * (t_end - t_start) + slab_delta
            if used <= 0.0:
                continue
            step_kwh = HALF_STEP_K * math.sqrt(2.0) * spec.air_mass_kwh_per_k
            var = ((LOSS_ERR_FRAC * w.loss_kwh[k]) ** 2 + (EXCHANGE_ERR_FRAC * w.ex_kwh[k]) ** 2 + step_kwh ** 2) * DAY_CORR_FACTOR
            h_k = float(w.unit_kwh[k])
            self.A[k, k] += (h_k * h_k) / var
            self.B[k] += (h_k * used) / var
            self.zone_counts[k] += 1
            updated = True
        if updated:
            self.scales = solve_bounded(self.A, self.B)
        return updated

    def covariance(self) -> np.ndarray:
        """Inverse precision matrix for current learned zone factors."""
        if len(self.A) == 0:
            return np.zeros((0, 0))
        try:
            return np.asarray(np.linalg.inv(self.A), dtype=float)
        except np.linalg.LinAlgError:
            return np.diag(1.0 / np.maximum(np.diag(self.A), 1e-12))

    def rel_uncertainties(self) -> list[float]:
        cov = self.covariance()
        return [
            float(math.sqrt(max(0.0, cov[k, k])) / max(float(self.scales[k]), 1e-6))
            for k in range(len(self.scales))
        ]

    @property
    def excess_avg_k(self) -> float:
        return self.excess_sum / self.excess_weight if self.excess_weight > 0.0 else 0.0

    def output_at(self, water_c: float, room_c: float = PUBLISH_ROOM_C) -> tuple[float, float]:
        """Expected total emitter output (kW) and relative uncertainty at ``water_c``."""
        if not self._specs:
            return 0.0, 0.0
        h_vec = np.zeros(len(self._specs), dtype=float)
        q_rad = 0.0
        for k, spec in enumerate(self._specs):
            slab_c = room_c + 2.0 if spec.has_slab else None
            q1, _, rk, _ = _zone_unit_draw(spec, water_c, room_c, slab_c, 1.0)
            h_vec[k] = q1
            q_rad += float(self.scales[k]) * rk
        total = float(h_vec @ self.scales)
        if total <= 1e-9:
            return 0.0, 0.0
        cov = self.covariance()
        var = max(0.0, float(h_vec @ cov @ h_vec))
        if self.excess_weight > 0.0 and q_rad > 0.0:
            excess = max(water_c - room_c, 1e-3)
            exp_term = q_rad * EXPONENT_SD * abs(math.log(excess / max(self.excess_avg_k, 1.0)))
            var += exp_term * exp_term
        return total, float(math.sqrt(var) / total)

    def _update_reason(self) -> None:
        if self.states_disagree:
            self.reason = "states_disagree"
            return
        if self.count == 0 and not any(self.zone_counts):
            self.reason = "collecting"
            return
        sds = self.rel_uncertainties()
        if any(sd > TOTAL_ONLY_SD for sd in sds):
            self.reason = "total_only"
        else:
            self.reason = None

    def as_dict(self) -> dict[str, Any]:
        """Serialized payload under ``emitter_output``."""
        if not self.zone_ids:
            return {}
        zones = {
            zid: {
                "value": round(float(self.scales[k]), 6),
                "first_value": round(float(self._specs[k].first_total), 6),
                "count": int(self.zone_counts[k]),
                "excess_max": round(float(self.excess_max), 3),
                "fingerprint": list(self._fingerprints.get(zid, ())),
            }
            for k, zid in enumerate(self.zone_ids)
        }
        return {
            "zones": zones,
            "count": int(self.count),
            "prior_scales": [round(float(x), 6) for x in self._prior_scales],
            "precision": [[round(float(v), 6) for v in row] for row in self.A],
            "rhs": [round(float(v), 6) for v in self.B],
            "excess_sum": round(float(self.excess_sum), 4),
            "excess_weight": round(float(self.excess_weight), 4),
            "excess_max": round(float(self.excess_max), 3),
            "states_disagree": bool(self.states_disagree),
            "on_residuals": [round(float(x), 4) for x in self.on_residuals[-50:]],
            "off_residuals": [round(float(x), 4) for x in self.off_residuals[-50:]],
            "seeded_from_evidence": bool(self.seeded_from_evidence),
        }

    def load(self, raw: Any, p: ThermalParameters, raw_evidence: Any = None) -> None:
        """Load persisted ``emitter_output`` or seed once from Part 1's ``emitter_evidence``."""
        specs = zone_specs(p)
        if not isinstance(raw, dict) or not raw.get("zones"):
            self._sync_specs(specs)
            self.seed_from_evidence(raw_evidence, p)
            return
        ids = tuple(s.zone_id for s in specs)
        zones = raw.get("zones")
        if not isinstance(zones, dict) or set(zones) != set(ids):
            self._sync_specs(specs)
            return
        try:
            n = len(ids)
            a_mat = np.array(raw["precision"], dtype=float)
            b_vec = np.array(raw["rhs"], dtype=float)
            prior = np.array(raw["prior_scales"], dtype=float)
            if a_mat.shape != (n, n) or b_vec.shape != (n,) or prior.shape != (n,):
                raise ValueError("shape mismatch")
            if not (np.isfinite(a_mat).all() and np.isfinite(b_vec).all() and np.isfinite(prior).all()):
                raise ValueError("non-finite")
            self.zone_ids = ids
            self._specs = specs
            self._fingerprints = {
                zid: tuple(float(x) for x in zones[zid].get("fingerprint", ())) for zid in ids
            }
            self._prior_scales = np.clip(prior, SCALE_MIN, SCALE_MAX)
            self.A, self.B = a_mat, b_vec
            self.scales = solve_bounded(self.A, self.B)
            self.count = max(0, int(raw.get("count", 0)))
            self.zone_counts = [max(0, int(zones[zid].get("count", 0))) for zid in ids]
            self.excess_sum = max(0.0, float(raw.get("excess_sum", 0.0)))
            self.excess_weight = max(0.0, float(raw.get("excess_weight", 0.0)))
            self.excess_max = max(0.0, float(raw.get("excess_max", 0.0)))
            self.states_disagree = bool(raw.get("states_disagree", False))
            self.on_residuals = [float(x) for x in raw.get("on_residuals", ()) if math.isfinite(float(x))][-50:]
            self.off_residuals = [float(x) for x in raw.get("off_residuals", ()) if math.isfinite(float(x))][-50:]
            self.seeded_from_evidence = bool(raw.get("seeded_from_evidence", False))
            self._sync_specs(specs)
            self._update_reason()
        except (KeyError, TypeError, ValueError, OverflowError):
            self._sync_specs(specs)

    def diagnostics_view(self, p: ThermalParameters) -> dict[str, Any]:
        """Published diagnostics view: per-zone value, uncertainty, source, water temps, and reason."""
        self.ensure_specs(p)
        sds = self.rel_uncertainties()
        rows: list[dict[str, Any]] = []
        for k, spec in enumerate(self._specs):
            has_learned = self.count > 0 or self.zone_counts[k] > 0
            source = "learned" if has_learned else ("size" if spec.sized else "first_value")
            why: str | None = None
            if self.states_disagree:
                why = "states_disagree"
            elif self.reason == "no_outlet":
                why = "no_outlet"
            elif sds[k] > TOTAL_ONLY_SD and has_learned:
                why = "total_only"
                if k < len(self._last_rooms_read) and not self._last_rooms_read[k]:
                    why = "no_sensor"
                elif k < len(self._last_calling_known) and not self._last_calling_known[k]:
                    why = "calling_unknown"
            elif not has_learned:
                why = self.reason
            rows.append({
                "zone_id": spec.zone_id,
                "scale": round(float(self.scales[k]), 4),
                "value": round(float(self.scales[k]) * spec.first_total, 4),
                "first_value": round(float(spec.first_total), 4),
                "uncertainty": round(float(sds[k]), 4),
                "source": source,
                "count": int(self.count),
                "zone_count": int(self.zone_counts[k]),
                "reason": why,
                "learned_up_to_c": round(PUBLISH_ROOM_C + self.excess_max, 1) if self.excess_max > 0.0 else None,
            })
        outputs = {
            f"{int(w)}c": {"kw": round(kw, 4), "rel_sd": round(sd, 4)}
            for w in PUBLISH_WATER_C
            for kw, sd in (self.output_at(w),)
        }
        disagree = None
        if self.states_disagree and self.on_residuals and self.off_residuals:
            disagree = {
                "on_mean": round(sum(self.on_residuals) / len(self.on_residuals), 4),
                "off_mean": round(sum(self.off_residuals) / len(self.off_residuals), 4),
            }
        return {
            "zones": rows,
            "stands_still": self.reason,
            "windows": int(self.count),
            "excess_avg_k": round(self.excess_avg_k, 2),
            "excess_max_k": round(self.excess_max, 2),
            "learned_up_to_c": round(PUBLISH_ROOM_C + self.excess_max, 1) if self.excess_max > 0.0 else None,
            "outputs_at_c": outputs,
            "states_disagree": disagree,
        }
