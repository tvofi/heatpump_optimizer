"""Four rooms, one pump and their thermostats, in a model of its own: the house ``room_alloc.choose`` is tried in.

The plant of the approved design (``design/r13-nzone-room-law``, ``spike.py``), for houses without a valve, by the
hour. It shares no line with the product's physics, so the judge meets a house it does not know from itself.
:class:`PlantDay` stands in for a ``room_alloc.Day``. Its pump search and costs are the plant's; the choice of ceilings
and the judge are the product's.

``lived`` runs a house for several days, planned anew every ``every`` hours from where it really stands: by a plan that knows no
thermostat (``law=None``, today's code), or by the product's ``choose``. Heat left at a day's end is counted once, at the last.

``stopped`` is another house, for the one failure of a valve without a thermostat: nobody steers it any more.

Shared plumbing: ``tests/features_plan.py`` asks the questions. ``python3 tests/room_plant.py`` prints every house and weather.
"""
from __future__ import annotations

import pathlib
import sys
from collections.abc import Callable
from typing import Any, NamedTuple

import numpy as np
from scipy.optimize import minimize

ROOT = pathlib.Path(__file__).resolve().parent.parent
for _path in (ROOT / "tests" / "hastub", ROOT / "custom_components"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from heatpump_optimizer import room_alloc  # noqa: E402

#: Hours a day, walks an hour, rooms, kW at full power, the hottest water, kW/K from a slab to its room.
HOURS, SUB, ROOMS, FULL_KW, HOTTEST, SLAB_KW_K = 24, 4, 4, 6.0, 45.0, 0.25
CLOCK = np.arange(HOURS) + 0.5
OPEN = np.inf


class Weather(NamedTuple):
    """One day by the hour: degC outside, the sun's part of a room's most, the price."""

    out: np.ndarray
    sun: np.ndarray
    price: np.ndarray


def weather(colder: float = 0.0, sun: float = 1.0, swing: float = 1.0) -> Weather:
    """The design's day, ``colder`` kelvin down, with ``sun`` times its sun and ``swing`` times its price swing."""
    price = np.where((CLOCK > 7) & (CLOCK < 10) | (CLOCK > 17) & (CLOCK < 21), 3.0, 1.0) - np.where((CLOCK > 1) & (CLOCK < 5), 0.4, 0.0)
    shine = np.clip(np.sin((CLOCK - 8) * np.pi / 8), 0.0, None) * ((CLOCK > 8) & (CLOCK < 16))
    return Weather(-2.0 - colder + 4.0 * np.sin((CLOCK - 9) * 2 * np.pi / 24), shine * sun, 1.0 + (price - 1.0) * swing)


WEATHERS = {"as designed": weather(), "cold": weather(8, 0.6), "spring": weather(-6, 1.3), "flat price": weather(swing=0),
            "frost, flat price": weather(5, swing=0), "thaw": weather(-3, 0.4)}


class Rooms(NamedTuple):
    """A house by room: loss and emitter kW/K, the sun's most kW, the wanted degC, air and slab kWh/K (0: a radiator)."""

    ua: np.ndarray
    emitter: np.ndarray
    sun: np.ndarray
    want: np.ndarray
    air: np.ndarray
    slab: np.ndarray

    @property
    def slabs(self) -> np.ndarray:
        return np.flatnonzero(self.slab > 0)


def rooms(ua=0.06, emitter=0.10, sun=0.0, want=21.0, air=1.5, slab=0.0) -> Rooms:
    return Rooms(*(np.broadcast_to(np.array(v, dtype=float), (ROOMS,)).copy() for v in (ua, emitter, sun, want, air, slab)))


_SUNNY = (1.5, 0.0, 0.0, 0.0)
HOUSES = {
    "equal rooms": rooms(),
    "sun in one room": rooms(sun=_SUNNY),
    "one room wanted at 17": rooms(want=(17.0, 21.0, 21.0, 21.0)),
    "one small emitter": rooms(emitter=(0.05, 0.10, 0.10, 0.10)),
    "one leaky room": rooms(ua=(0.10, 0.06, 0.06, 0.06)),
    "two slabs, sun": rooms(sun=_SUNNY, slab=(4.0, 4.0, 0.0, 0.0)),
    "thick slab, sun": rooms(sun=_SUNNY, slab=(8.0, 0.0, 0.0, 0.0)),
    "all slabs, sun": rooms(sun=_SUNNY, slab=4.0),
    "two sunny rooms": rooms(sun=(1.0, 1.0, 0.0, 0.0)),
}


class Walk(NamedTuple):
    """A batch's day: bill and discomfort, ``[B]``; the air after each hour, ``[B, hours, K]``; air and slab at the end; the mean COP."""

    bill: np.ndarray
    comfort: np.ndarray
    air: np.ndarray
    end: tuple[np.ndarray, np.ndarray]
    cop: np.ndarray


State = tuple[np.ndarray, np.ndarray]  # air and slab, ``[K]``


def walk(house: Rooms, day: Weather, heat: np.ndarray, setpoints: np.ndarray, state: State) -> Walk:
    """``heat``, ``[B, hours]`` kW, through thermostats at ``setpoints``, ``[B or 1, hours, K]``. The water follows the heat and the open emitters."""
    batch, dt, slab = len(heat), 1.0 / SUB, house.slab > 0
    air, floor = (np.broadcast_to(part, (batch, ROOMS)).astype(float) for part in state)
    bill, comfort, used, made = (np.zeros(batch) for _ in range(4))
    airs, heavy = np.empty((batch, heat.shape[1], ROOMS)), np.where(slab, house.slab, 1.0)
    for hour in range(heat.shape[1]):
        out, asked = day.out[hour], setpoints[:, hour]
        for _ in range(SUB):
            node = np.where(slab, floor, air)
            passing = np.clip(asked - air + 0.5, 0.0, 1.0) * house.emitter
            total, held = passing.sum(1), (passing * node).sum(1)
            kw = np.minimum(heat[:, hour], np.maximum(total * HOTTEST - held, 0.0))
            water = np.where(total > 1e-6, (kw + held) / np.maximum(total, 1e-6), HOTTEST)
            given = passing * (water[:, None] - node)
            cop = np.clip(0.45 * (water + 276.0) / np.maximum(water + 8.0 - out, 12.0), 1.0, 7.0)
            up = SLAB_KW_K * (floor - air)
            floor = np.where(slab, floor + dt * (given - up) / heavy, floor)
            gain = np.where(slab, up, given) - house.ua * (air - out) + house.sun * day.sun[hour]
            air = air + dt * (gain + 0.03 * (air.mean(1, keepdims=True) - air)) / house.air
            bill, used, made = bill + dt * day.price[hour] * kw / cop, used + dt * kw / cop, made + dt * kw
            off = np.maximum(house.want - air, 0.0) ** 2 + np.maximum(air - house.want - 2.0, 0.0) ** 2
            comfort = comfort + 5.0 * dt * off.sum(1) / ROOMS
        airs[:, hour] = air
    return Walk(bill, comfort, airs, (air, floor), made / np.maximum(used, 1e-9))


def at_rest(house: Rooms, out: float) -> State:
    """Every room at its wanted temperature, each slab as warm as holds it there."""
    return house.want.copy(), house.want + np.where(house.slab > 0, house.ua * (house.want - out) / SLAB_KW_K, 0.0)


def left_kwh(house: Rooms, day: Weather, end: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """The heat a house still holds, up to what its rooms want, kWh ``[B]``."""
    full = at_rest(house, float(day.out.mean()))
    return np.asarray((np.minimum(end[0], full[0]) * house.air + np.minimum(end[1], full[1]) * house.slab).sum(-1))


class PlantDay:
    """One day of the plant as ``room_alloc.choose`` asks about it, from ``state``; ``cop`` prices the heat left at its end."""

    def __init__(self, house: Rooms, day: Weather, state: State, cop: float, found: float = OPEN) -> None:
        self.house, self.day, self.state, self.cop = house, day, state, cop
        self.block = np.arange(HOURS) // room_alloc.BLOCK_HOURS
        blocks = (int(self.block[-1]) + 1, ROOMS)
        self.ceilings = room_alloc.Ceilings(
            np.full(blocks, found), np.broadcast_to(house.want + 0.5, blocks), np.broadcast_to(house.want + 2.0, blocks), np.ones(ROOMS, dtype=bool))

    def _walk(self, heat: np.ndarray, setpoints: np.ndarray, state: State | None = None) -> Walk:
        by_hour = setpoints[..., self.block, :]
        return walk(self.house, self.day, heat, by_hour if by_hour.ndim == 3 else by_hour[None], state or self.state)

    def _costs(self, heat: np.ndarray, setpoints: np.ndarray) -> np.ndarray:
        ran = self._walk(heat, setpoints)
        return ran.bill + ran.comfort - left_kwh(self.house, self.day, ran.end) * self.day.price.mean() / self.cop

    def pump(self, start: np.ndarray, setpoints: np.ndarray, whole: bool) -> tuple[np.ndarray, float]:
        probes = np.vstack([np.zeros(HOURS), 1e-3 * np.eye(HOURS)])

        def slope(heat: np.ndarray) -> tuple[float, np.ndarray]:
            costs = self._costs(heat + probes, setpoints)
            return float(costs[0]), (costs[1:] - costs[0]) / 1e-3

        ends = [minimize(slope, x, jac=True, method="L-BFGS-B", bounds=[(0.0, FULL_KW)] * HOURS, options={"maxiter": 60})
                for x in (start, *([np.full(HOURS, 1.6)] if whole else []))]
        best = min(ends, key=lambda end: end.fun)
        return best.x, float(best.fun)

    def scores(self, heat: np.ndarray, setpoints: np.ndarray) -> np.ndarray:
        return self._costs(np.broadcast_to(heat, (len(setpoints), HOURS)), setpoints)

    def warmest(self, heat: np.ndarray) -> np.ndarray:
        air = self._walk(heat[None], self.ceilings.found).air[0]
        return np.array([air[self.block == b].max(0) for b in range(len(self.ceilings.found))])

    def played(self, heat: np.ndarray, setpoints: np.ndarray, moved: tuple[int, float] | None = None) -> tuple[float, np.ndarray]:
        state, slabs = tuple(part.copy() for part in self.state), self.house.slabs
        if moved is not None:
            node, kelvin = moved
            state[node >= ROOMS][node if node < ROOMS else slabs[node - ROOMS]] += kelvin
        ran = self._walk(heat[None], setpoints, state)
        return float(ran.bill[0] + ran.comfort[0]), np.concatenate([ran.end[0][0], ran.end[1][0][slabs]])


class Lived(NamedTuple):
    """What several days cost, the heat missing at their end included; and on how many of the plans ceilings were taken."""

    cost: float
    taken: int


Judge = Callable[[PlantDay, np.ndarray, "np.ndarray | None", bool], room_alloc.Choice]


def lived(house: Rooms, days: list[Weather], law: Judge | None, every: int = 6, found: float = OPEN) -> Lived:
    """``days`` in ``house``, planned every ``every`` hours from its real state; each plan takes the weather it sees now to come back a day later."""
    state, heat, last = at_rest(house, float(days[0].out[0])), np.full(HOURS, 1.6), None
    cop, cost, taken = 0.0, 0.0, 0
    begun = left_kwh(house, days[-1], tuple(part[None] for part in state))[0]
    for hour in range(0, HOURS * len(days), every):
        today, at = divmod(hour, HOURS)
        ahead = days[min(today + 1, len(days) - 1)]
        seen = Weather(*(np.concatenate([now[at:], then[:at]]) for now, then in zip(days[today], ahead)))
        day = PlantDay(house, seen, state, cop or 3.0, found)
        if not cop:
            cop = day.cop = float(day._walk(day.pump(heat, day.ceilings.found, True)[0][None], day.ceilings.found).cop[0])
        if law is None:
            free = PlantDay(house, seen, state, cop)
            heat, ceilings = free.pump(heat, free.ceilings.found, at == 0)[0], None
        else:
            heat, ceilings, _ = law(day, heat, last, at == 0)
            taken += ceilings is not None
        setpoints = day.ceilings.found if ceilings is None else ceilings
        ran = walk(house, seen, heat[None, :every], setpoints[day.block][None, :every], state)
        cost, state = cost + float(ran.bill[0] + ran.comfort[0]), (ran.end[0][0], ran.end[1][0])
        heat, last = np.roll(heat, -every), None if ceilings is None else np.roll(ceilings, -(every // room_alloc.BLOCK_HOURS), axis=0)
    missing = begun - left_kwh(house, days[-1], tuple(part[None] for part in state))[0]
    return Lived(cost + missing * days[-1].price.mean() / cop, taken)


#: Two sunny days, then frost without sun: the plan takes tomorrow to be like today, so it has taken heat out of a thick slab that the
#: next day wants back. ``features_plan.py`` lists what that loses; it may only fall.
TURNING = [weather(-3, 1.5), weather(-3, 1.5), weather(3, 0.0), weather(6, 0.0, 1.5), weather()]


#: Design water to and from an emitter, degC, and its exponent: the kinds of the review's house (``design/r13-nzone-bare-valves-3``, ``reviewhouse.py``).
EMITTERS = ((45.0, 35.0, 1.3), (55.0, 45.0, 1.3), (55.0, 35.0, 1.3), (35.0, 30.0, 1.1))
#: The flow through a valve at a position, percent, by its curve; a switch is either.
CURVES = {"equal percentage": lambda pct: 50.0 ** (pct / 100.0 - 1.0) if pct > 0.0 else 0.0, "linear": lambda pct: pct / 100.0}


def _emitted(supply: np.ndarray, air: np.ndarray, kind: tuple[float, float, float], size: np.ndarray, flow: np.ndarray) -> np.ndarray:
    """An emitter's heat over its design heat: the water cools on its way by the excess to the power of the exponent."""
    hot, cold, power = kind[0] - 21.0, kind[1] - 21.0, kind[2]
    length, excess = cold ** (1 - power) - hot ** (1 - power), np.maximum(supply - air, 1e-6)
    left = (excess ** (1 - power) + length * size / np.maximum(flow, 1e-9)) ** (1 / (1 - power))
    return np.where((flow > 1e-6) & (supply > air), flow * (excess - left) / (hot - cold), 0.0)


def stopped(opening_pct, outdoors, curve: str = "equal percentage", step: float = 0.5) -> np.ndarray:
    """Home Assistant has stopped: four rooms with their doors shut and the valves where they stood, ``[4]`` percent, no sun, the pump left 6 K low.

    ``outdoors``, degC by the hour. The coldest any room gets up to each hour, in the worst of four kinds of emitter and two sizes of the first room's."""
    outdoors, lowest = np.asarray(outdoors, dtype=float), []
    flow = np.array([CURVES[curve](pct) for pct in opening_pct])
    for kind, small in ((kind, small) for kind in EMITTERS for small in (1.0, 0.7)):
        size, air, wall = np.array([small, 1.0, 1.0, 1.0]), np.full(ROOMS, 21.0), np.full(ROOMS, 21.0 - 0.35 * (21.0 - outdoors[0]))
        design, track = 41.0, []  # sized to hold 21 degC at 20 degC of frost
        for out in np.repeat(outdoors, round(1.0 / step)):
            water = 21.0 + (kind[0] - 21.0) * (max(21.0 - out, 0.0) / design) ** (1.0 / kind[2]) - 6.0
            inward, outward = 2.0 / 3.0 / 0.35 * (air - wall), 2.0 / 3.0 / 0.65 * (wall - out)
            others = 0.2 * ((air.sum() - air) / (ROOMS - 1) - air)
            air = air + step / 8.0 * (_emitted(water, air, kind, size, flow) * design - (air - out) / 3.0 - inward + others)
            wall = wall + step / 40.0 * (inward - outward)
            track.append(air.min())
        lowest.append(np.minimum.accumulate(track)[round(1.0 / step) - 1::round(1.0 / step)])
    return np.min(lowest, axis=0)


def chosen(wants=(21.0, 17.5), *, sun=(1.0, 1.0), slabs=(), share=1.0, emitter=(1.0, 1.0), mode="climate", hours=12.0, minutes=30.0, hot_water=False, **params) -> tuple:
    """The product's own house with a thermostat in each room, every one chosen for control: its optimizer and the inputs of a winter solve, half-hourly if not told otherwise.

    With ``mode`` "valve" each room has a sensor and a valve instead."""
    from datetime import datetime

    from harness import UTC
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from heatpump_optimizer.zone_groups import ZoneActuationSlot, ZoneGroupSpec, with_zone_temperatures
    from profiles import solve_inputs

    count, valves = len(wants), mode == "valve"
    groups = tuple(ZoneGroupSpec(
        f"g{k}", f"R{k}", rooms=(f"{'sensor' if valves else 'climate'}.r{k}",), thermal_mass_kwh_per_k=6.0 / count, emitter_share=emitter[k % len(emitter)], solar_share=sun[k % len(sun)],
        emitter_kind="slab" if k in slabs else "direct", slab_mass_kwh_per_k=2.0 if k in slabs else 0.0, slab_transfer_kw_per_k=0.5 if k in slabs else 0.0,
        comfort_day_c=want, comfort_night_c=want - 1.0, comfort_min_c=want - 2.0, comfort_max_c=want + 2.0,
        adjacency=((f"g{k + 1}", 0.08),) if k + 1 < count else (), actuation_slot=ZoneActuationSlot(() if valves else (f"climate.r{k}",), (f"valve.r{k}",) if valves else (), mode, share),
    ) for k, want in enumerate(wants))
    p = ThermalParameters(zone_groups=groups, mixing_valve_mode=params.pop("mixing_valve_mode", "none"), dhw_enabled=hot_water, **params)
    optimizer = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=hours, time_step_minutes=minutes))
    clock = np.arange(round(hours * 60.0 / minutes)) * minutes / 60.0
    air = np.array(wants) + np.where(np.array(wants) < 20.0, 1.0, 0.0)
    return optimizer, solve_inputs(
        initial_state=with_zone_temperatures(p, ThermalState(outdoor_temperature=-4.0), air, air + 3.0), prices=1.0 + np.sin(clock / 24 * 4 * np.pi),
        outdoor_temps=np.full(len(clock), -4.0), solar_radiation=np.clip(np.sin((clock - 2) * np.pi / 8), 0.0, None) * 200.0,
        start_time=datetime(2026, 1, 12, 6, tzinfo=UTC))


def main() -> None:
    from multiprocessing import Pool

    cells = [(h, w, f) for h in HOUSES for w in WEATHERS for f in (0.0, OPEN)]
    with Pool() as pool:
        for (name, sky, found), (today, ours) in zip(cells, pool.imap(_cell, cells)):
            print(f"{name:24s}{sky:20s}{'open' if found else 'as wanted':10s}{today.cost:9.2f}{ours.cost - today.cost:+9.2f} taken {ours.taken}", flush=True)


def _cell(cell: tuple[str, str, float]) -> tuple[Lived, Lived]:
    house, days = HOUSES[cell[0]], [WEATHERS[cell[1]]] * 2
    return lived(house, days, None), lived(house, days, room_alloc.choose)


if __name__ == "__main__":
    main()
