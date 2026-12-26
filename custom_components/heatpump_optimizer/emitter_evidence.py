"""How far the house's own tank says its emitters are from the nameplate figure.

One number for the house, its position: 0 is the nameplate conductance, 1 the
one sized on the configured loss (``emitters.emitter_ends``). Each position
predicts what the emitters draw from the tank; the tank's own fall and the
pump's heat say what they drew (R12-OWNER-EMITTER-CONDUCTANCE).

The position moves only where a truer figure warms somebody: a floor is cold,
and the store is what holds the heat back. Pure: the coordinator hands each
cycle's readings in and publishes ``position`` to ``ThermalParameters``.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, NamedTuple
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY, CONF_WOOD_TANK_TOP_ENTITY,
)
from .emitters import SERIES_CAP, Slab, configured_loss, emitter_ends, evidence_stay, floor_kinds, heat_shares, slabs
from .external_heat import wood_surplus_k
from .valve_store import buffer_capacity, buffer_loss_kw

if TYPE_CHECKING:
    from .heat_energy import Attribution
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

#: The positions scored, 0 to 1.
GRID = np.linspace(0.0, 1.0, 11)
#: A window closes after an hour (less a cycle's jitter) and is dropped after six,
#: over which the house has been in several states.
WINDOW_H, WINDOW_MAX_H = 0.99, 6.0
#: The least draw a tank thermometer and a meter can tell from their own error:
#: this many kWh, and as much as a kelvin of the tank holds.
WINDOW_MIN_KWH = 0.5
#: The error allowed a window's draw: a tenth of a kWh of reading, 30 % of the draw, 25 % of the pump's heat.
ERROR_KWH, DRAW_ERROR, HEAT_ERROR = 0.1, 0.3, 0.25
#: A move takes three windows and 3 in log likelihood, about 20 to 1.
MIN_WINDOWS, MIN_GAIN = 3, 3.0
#: After a lost reading the store and the slab have moved unseen for this long.
SETTLE_H = 2.0
#: Readings further apart than an hour's cycle and its lateness are a lost reading.
MAX_GAP_H = 1.25
#: The outlet is compared with the tank over the last day, on no fewer hours of pairs than a move has windows.
DAY_H, MIN_PAIR_H = 24.0, 3.0


class Reading(NamedTuple):
    """One cycle's readings. None: not read."""

    hour: float  # a running clock, hours
    tank_c: float | None
    outlet_c: float | None
    heat_kw: float | None  # the pump's, into the tank
    upper_c: float
    slab_room_c: float  # the lower floor's air, or the one room's
    outdoor_c: float
    coldest_c: float | None  # of the floors with a thermometer of their own
    minimum_c: float  # the user's setting, which no absence or economy lowers
    curve_c: float  # the flow the plan takes the valve to hold
    refused: bool = False  # defrost, cooling, water standing: a sample no learner takes

    @property
    def cold_floor_c(self) -> float | None:
        """The coldest floor, where it reads under the minimum."""
        return self.coldest_c if self.coldest_c is not None and self.coldest_c < self.minimum_c else None

    @property
    def missing(self) -> str | None:
        """The first reading the draw needs and has not."""
        needs = (("no_tank", self.tank_c), ("no_outlet", self.outlet_c), ("no_pump_heat", self.heat_kw))
        return next((why for why, value in needs if value is None), None)


def outlet_follows(tank_change: np.ndarray, outlet_change: np.ndarray) -> tuple[bool, float]:
    """Whether the store is what holds the heat back, and how far the outlet follows it (1: alike).

    "The outlet changed as the tank did" must miss by no more, in sum of squares,
    than "the outlet did not change" and than "the tank did not change". Multiplied
    out: the sum of the products is at least half of the larger sum of squares.
    Where neither moved nothing was shown."""
    product, larger = float(tank_change @ outlet_change), float(max(tank_change @ tank_change, outlet_change @ outlet_change))
    return larger > 0.0 and product >= 0.5 * larger, product / larger if larger > 0.0 else 0.0


def hourly_changes(day: list[tuple[float, float, float]]) -> tuple[np.ndarray, np.ndarray, float]:
    """The tank's and the outlet's change over the hour before each of ``day``'s
    (hour, tank, outlet) readings, and the hours those pairs span. The reading an
    hour earlier lies between two no further apart than :data:`MAX_GAP_H`."""
    if len(day) < 2:
        return np.zeros(0), np.zeros(0), 0.0
    hour, tank, outlet = np.array(day).T
    gaps = np.diff(hour)
    before = np.searchsorted(hour, hour - 1.0 + 1e-6, side="right") - 1
    paired = (before >= 0) & (gaps[np.clip(before, 0, len(gaps) - 1)] <= MAX_GAP_H)
    covered = float(np.minimum(np.diff(hour[paired], prepend=-math.inf), 1.0).sum())
    return (*((x - np.interp(hour - 1.0, hour, x))[paired] for x in (tank, outlet)), covered)


def _keep_day(rows: list[Any], row: tuple[float, ...]) -> None:
    """``row``, hour first, onto the last day's ``rows``."""
    rows[:] = [kept for kept in rows if kept[0] > row[0] - DAY_H] + [row]


@dataclass
class _Window:
    """One draw being measured: from when, the tank then, and since: what each position predicts and the pump gave, kWh."""

    hour: float
    tank_c: float
    predicted: np.ndarray = field(default_factory=lambda: np.zeros(len(GRID)))
    heat_kwh: float = 0.0


def read(
    reader: Any, model: ThermalModel, state: ThermalState, minimum_c: float, hour: float,
    pump_heat_kw: Callable[[float | None], float | None], served: Attribution,
) -> Reading:
    """This cycle's readings. The outlet is the valve's own thermometer, else the house flow meter's
    supply. ``served`` splits the pump's heat between space heating and hot water: an interval that
    served hot water alone put nothing into the tank, and one that served both cannot be told. A wood tank the valve draws from heats the emitters outside the balance;
    a fire burning or fading is the store freeze's."""
    p = model.params
    tank_c, outlet = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value, reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
    if outlet.problem == "not_configured":
        outlet = reader.read(CONF_HOUSE_SUPPLY_TEMP_ENTITY)
    heat_kw = pump_heat_kw(tank_c)
    wood = wood_surplus_k(reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value, reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value, tank_c)
    floors = [state.upper_floor_temperature] if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else []
    if p.two_zone_enabled and reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY).ok:
        floors.append(state.lower_floor_temperature)
    return Reading(
        hour, tank_c, outlet.ok_value, 0.0 if heat_kw is not None and served.space <= 0.0 < served.dhw else heat_kw,
        state.upper_floor_temperature, state.lower_floor_temperature if p.two_zone_enabled else state.room_temperature,
        state.outdoor_temperature, min(floors, default=None), minimum_c,
        model.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling, state.outdoor_temperature),
        refused=(served.space > 0.0 and served.dhw > 0.0) or (wood or 0.0) > 0.0)


class EmitterEvidence:
    """The learner: scores, windows counted and the position are kept across a restart, the last day's readings are not."""

    def __init__(self) -> None:
        self.ends: tuple[float, ...] = ()
        self.scores = np.zeros(len(GRID))
        self.windows = 0
        self.index = 0
        self.reason: str | None = "collecting"
        self.follows = 0.0
        self.coldest_c: float | None = None
        self._window: _Window | None = None
        self._day: list[tuple[float, float, float]] = []
        self._over: list[tuple[float, float]] = []
        self._hour: float | None = None
        self._resume = -math.inf
        self._slab_c: float | None = None
        self._drawn_kw: float | None = None

    @property
    def position(self) -> float:
        """0: the nameplate figure; 1: the first value."""
        return float(GRID[self.index])

    @property
    def outlet_over_curve(self) -> float:
        """The most the outlet has been over the plan's valve curve in the last day, K."""
        return max((over for _, over in self._over), default=0.0)

    def observe(self, p: ThermalParameters, r: Reading) -> bool:
        """Take one cycle's readings; True where a window closed, so there is something to keep."""
        self.coldest_c = r.cold_floor_c
        step_h, self._hour = 0.0 if self._hour is None else r.hour - self._hour, r.hour
        stay = evidence_stay(p)
        if stay is not None:
            return self._stand(stay)
        self._hold_ends(p)
        if r.missing is not None or not 0.0 <= step_h <= MAX_GAP_H:
            self._resume = r.hour + SETTLE_H
            return self._stand(r.missing or "collecting")
        assert r.tank_c is not None and r.outlet_c is not None and r.heat_kw is not None
        _keep_day(self._over, (r.hour, max(0.0, r.outlet_c - r.curve_c)))
        predicted = self._predict(p, r, r.outlet_c, step_h)
        if r.refused or r.hour < self._resume:
            return self._stand("collecting")
        if self.coldest_c is None:
            return self._stand("no_cold_floor")
        _keep_day(self._day, (r.hour, r.tank_c, r.outlet_c))
        return self._weigh(p, r.hour, r.tank_c, r.heat_kw * step_h, predicted * step_h)

    def _weigh(self, p: ThermalParameters, hour: float, tank_c: float, heat_kwh: float, predicted_kwh: np.ndarray) -> bool:
        """A cycle's heat and predicted draws into the open window; True where that closes it on a draw worth reading."""
        w = self._window
        if w is None:
            self._window = _Window(hour, tank_c)
            return False
        w.predicted += predicted_kwh
        w.heat_kwh += heat_kwh
        open_h, capacity = hour - w.hour, buffer_capacity(p)
        drawn = capacity * (w.tank_c - tank_c) - buffer_loss_kw(p, tank_c) * open_h + w.heat_kwh
        if open_h < WINDOW_H or drawn <= max(capacity, WINDOW_MIN_KWH):
            self._window = None if open_h >= WINDOW_MAX_H else w
            return False
        error = (ERROR_KWH + DRAW_ERROR * drawn) ** 2 + (HEAT_ERROR * w.heat_kwh) ** 2
        self.scores = self.scores - 0.5 * (drawn - w.predicted) ** 2 / error
        self.windows, self._drawn_kw, self._window = self.windows + 1, drawn / open_h, None
        self._judge(p)
        return True

    def _stand(self, reason: str) -> bool:
        """No window over this cycle, and why."""
        self._window, self.reason = None, reason
        return False

    def _hold_ends(self, p: ThermalParameters) -> None:
        """Start again at the nameplate figure where the scores were taken between other end points."""
        ends = tuple(x for end in emitter_ends(p) for x in end)
        if self.ends and not np.allclose(self.ends, ends, rtol=1e-6, atol=0.0):
            self.scores, self.windows, self.index = np.zeros(len(GRID)), 0, 0
        self.ends = ends

    def _predict(self, p: ThermalParameters, r: Reading, outlet_c: float, step_h: float) -> np.ndarray:
        """What each position draws now, kW."""
        today, first = np.array(self.ends).reshape(2, 2)
        ua = today ** (1.0 - GRID[:, None]) * first ** GRID[:, None]
        # Each circuit's drive, K: the upper floor's and the lower's, or one zone's as the lower. No house
        # with evidence has two slabs (``one_kind_two_floors``); the one there is is followed here.
        room_c = (r.upper_c, r.slab_room_c)
        drive = [max(0.0, outlet_c - c) for c in room_c]
        for slab in slabs(p):
            at = slab.zone - len(floor_kinds(p))  # from the end, where one zone's circuit is
            drive[at] = 1.0
            slab_c = self._slab_c = self._carried_slab(p, r, slab, room_c[at], ua[self.index] * drive, outlet_c, step_h)
            drive[at] = max(0.0, outlet_c - slab_c)
        return np.asarray(ua @ drive)

    def _carried_slab(
        self, p: ThermalParameters, r: Reading, slab: Slab, room_c: float, circuits: np.ndarray, outlet_c: float, step_h: float,
    ) -> float:
        """``slab``, under a room at ``room_c``, after ``step_h``, warmed by its part of the measured draw,
        and until there is one by the configured loss. ``circuits``: its own kW/K, and the other circuit's kW."""
        drawn = self._drawn_kw
        if drawn is None:
            drawn = configured_loss(p) * max(0.0, room_c - r.outdoor_c)
        if self._slab_c is None:
            return room_c + heat_shares(p)[slab.zone] * drawn / slab.transfer
        at = slab.zone - len(floor_kinds(p))
        floor_kw = circuits[at] * max(0.0, outlet_c - self._slab_c)
        part = floor_kw / (circuits[-3 - at] + floor_kw) if floor_kw > 0.0 else 0.0
        settled = room_c + part * drawn / slab.transfer
        return float(settled + (self._slab_c - settled) * math.exp(-slab.transfer * step_h / slab.mass))

    def _judge(self, p: ThermalParameters) -> None:
        """Move to the best position where it is clear and, for a rise, where the store is the limit.

        Where the plan writes the valve's flow it is the plan that holds the heat back, and a truer figure raises that."""
        best = int(self.scores.argmax())
        if self.windows < MIN_WINDOWS or self.scores[best] - self.scores[self.index] <= MIN_GAIN:
            self.reason = None if self.index else "collecting"
            return
        tank, outlet, covered_h = hourly_changes(self._day)
        limited, self.follows = outlet_follows(tank, outlet)
        if best > self.index and not p.valve_flow_written and not (limited and covered_h >= MIN_PAIR_H):
            self.reason = "store_not_the_limit" if covered_h >= MIN_PAIR_H else "collecting"
            return
        self.index, self.reason = best, None

    def as_dict(self) -> dict[str, Any]:
        """The stored shape."""
        return {"position": self.position, "windows": self.windows, "scores": [round(float(s), 4) for s in self.scores],
                "ends": list(self.ends)}

    def load(self, raw: Any, p: ThermalParameters) -> None:
        """Take ``raw``'s stored fields: none where it is not whole or was taken between end points other than ``p``'s."""
        self.ends, self.scores, self.windows, self.index = (), np.zeros(len(GRID)), 0, 0
        try:
            scores, ends, windows, position = (
                np.array(raw["scores"], dtype=float), tuple(float(x) for x in raw["ends"]), int(raw["windows"]), float(raw["position"]))
        except (KeyError, TypeError, ValueError, OverflowError):
            return
        if scores.shape != GRID.shape or len(ends) != 4 or not np.isfinite([*scores, *ends, position]).all() or windows < 0:
            return
        self.scores, self.ends, self.windows, self.index = scores, ends, windows, int(np.abs(GRID - position).argmin())
        self._hold_ends(p)


_RECORDS: WeakKeyDictionary[Any, EmitterEvidence] = WeakKeyDictionary()


def record_of(owner: Any) -> EmitterEvidence:
    """``owner``'s (a coordinator's) evidence, made on first use."""
    return _RECORDS.setdefault(owner, EmitterEvidence())


def step(owner: Any, p: ThermalParameters, r: Reading) -> tuple[float, bool]:
    """:meth:`EmitterEvidence.observe` on ``owner``'s record; the position to publish, and whether to save."""
    record = record_of(owner)
    closed = record.observe(p, r)
    return record.position, closed


def restore(owner: Any, stored: Mapping[str, Any], p: ThermalParameters) -> float:
    """Take ``stored``'s evidence for ``owner``, inert where it has none; the position to publish."""
    record = record_of(owner)  # kept: a cycle may have run while the store was read
    record.load(stored.get("emitter_evidence"), p)
    return record.position


def diagnostics_view(record: EmitterEvidence, p: ThermalParameters) -> dict[str, Any]:
    """Where the emitters stand between their two values, and why they stand still."""
    today, first = emitter_ends(p)
    stay = evidence_stay(p)
    return {
        "position": 0.0 if stay else record.position,
        "stands_still": stay or record.reason,
        "windows": record.windows,
        "nameplate_kw_per_k": [round(x, 4) for x in today],
        "first_value_kw_per_k": [round(x, 4) for x in first],
        # A slab cannot pass the design output, so its circuit's first value stopped at its cap.
        "loop_too_weak": any(first[slab.zone - len(floor_kinds(p))] > (SERIES_CAP - 1.0) * slab.transfer for slab in slabs(p)),
        "outlet_follows_tank": round(record.follows, 2),
        "cold_floor_c": record.coldest_c,
        "outlet_over_curve": round(record.outlet_over_curve, 2),
    }
