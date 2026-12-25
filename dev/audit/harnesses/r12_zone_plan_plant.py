#!/usr/bin/env python3
"""The plan with zone groups beside the plan without them, one install per row, in a plant of its own.

WHAT IT ANSWERS. One household with three rooms (a kitchen, a bedroom and a cellar) is
planned twice: as an entry that stores no zones, and as the same entry after its zones
were saved through ``zone_answers.build_groups``. Both plans drive the SAME house, the
plant below, and each row is judged by one number.

THE PLANT is written here and calls nothing of the product's model: explicit Euler at
20 s over each room's air, each slab, the buffer tank, the wood tank and the hot-water
tank. The pump's COP is a Carnot fraction at the tank's temperature, not the product's
curve. The valve is an outdoor-reset curve with feedback from the kitchen thermometer,
held at the entry's own valve target, or at the top of the comfort band without one. A
boiler in series lifts a flow short of that curve by itself; the plan does not steer it.
Only the house's sizes (masses, losses, conductances) are read from the entry.
Each arm runs two like days. The first settles the house on the plan's own rhythm and
is not judged, so a plan is not paid for draining the state the run began with.

THE NUMBER, in the bill's currency: electricity and the second source's fuel, plus the
comfort terms with the product's own weights, each room against its own target and
bounds, less what the heat left in every store costs to make again. Missed hot water is
a column of its own: money never buys it back.

Heat is made again in the cheapest hours after the day ends, as many as it takes.

THE NULL CONTROL is the same arm again with nothing of meaning changed: planned at
other hours, one hour later per repeat, from a start 0.05 K warmer. Repeats 0 and 2 run
by default; ``--nulls N`` runs 0 to N-1, for a row whose two agree by chance. A row is worse when the zoned
plan's mean number is above the other's by more than both arms' spread.

Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r12_zone_plan_plant.py
     [--rows TEXT] [--jobs 4] [--step 30] [--nulls N] [--cellar 12] [--same] [--low-ceiling]
     --same plans both arms without zones: every row must read a change of 0.
     --low-ceiling gives the cellar the ceiling a save wrote before the repair: the
     plan with zones then lets the heated rooms go cold to cool it.
Expected: one line per row and ``RESULT``; exit 1 when a row is worse.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402

from heatpump_optimizer import const as c, zone_answers as za  # noqa: E402
from heatpump_optimizer import optimizer as opt  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from heatpump_optimizer.valve_store import SecondSource  # noqa: E402
from plants import solve_inputs  # noqa: E402

START = datetime(2026, 1, 13, 0, 0, tzinfo=timezone.utc)
#: Read at import, so that a worker process plans at the step ``--step`` names.
STEP_MIN = int(os.environ.get("ZONE_PLAN_STEP_MIN", "30"))
STEP_H = STEP_MIN / 60.0
PLAN_STEPS = DAY_STEPS = round(24.0 / STEP_H)
REPLAN = round(4.0 / STEP_H)
#: The zoned plan told that the unheated cellar may not pass 14 °C, 2 K over its target.
LOW_CEILING = os.environ.get("ZONE_PLAN_LOW_CEILING") == "1"
WARM_REPLAN = round(6.0 / STEP_H)
SUB = STEP_MIN * 3  # 20 s
ROOMS = ["sensor.kitchen", "sensor.bedroom", "sensor.cellar"]
FUEL_PRICE, BOILER_KW = 0.9, 6.0
CELLAR_C = float(os.environ.get("ZONE_PLAN_CELLAR_C", "12"))

HOUSES = {
    "one zone": {},
    "two floors": {c.CONF_TWO_ZONE_MODE: "on"},
}
_VALVE = {c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_BUFFER_TANK_VOLUME: 100.0}
PLANTS = {
    "no valve": {},
    "valve": _VALVE,
    "slab fed direct": {**_VALVE, c.CONF_TOPOLOGY_LAYOUT: c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB},
    "valve, smallest tank": {**_VALVE, c.CONF_BUFFER_TANK_VOLUME: float(c.DEFAULT_BUFFER_TANK_VOLUME)},
    "500 l store": {**_VALVE, c.CONF_BUFFER_TANK_VOLUME: 500.0},
    "wood tank": {**_VALVE, c.CONF_BUFFER_TANK_VOLUME: 300.0, c.CONF_WOOD_FURNACE_ENABLED: True,
                  c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", c.CONF_WOOD_TANK_VOLUME: 500.0},
}
#: What heats the kitchen, the bedroom and the cellar.
KINDS = {
    "floor+radiators+none": ("slab", "direct", "none"),
    "radiators": ("direct", "direct", "direct"),
    "floors": ("slab", "slab", "slab"),
}


def rows() -> dict[str, tuple[dict, tuple[str, str, str], str]]:
    """Each row: its settings, its rooms' emitters, and the heat source beside the pump."""
    mixed = KINDS["floor+radiators+none"]
    out = {
        f"{house} / {plant} / {'hot water' if dhw else 'no hot water'}":
            ({**h, **p, c.CONF_DHW_ENABLED: dhw}, mixed, "")
        for house, h in HOUSES.items() for plant, p in PLANTS.items() for dhw in (False, True)}
    for house, h in HOUSES.items():
        for plant in ("no valve", "valve", "slab fed direct"):
            for name in ("radiators", "floors"):
                out[f"{house} / {plant} / {name}"] = (
                    {**h, **PLANTS[plant], c.CONF_DHW_ENABLED: False}, KINDS[name], "")
        out[f"{house} / valve / hybrid source"] = (
            {**h, **_VALVE, c.CONF_MIXING_VALVE_TARGET: 21.0, c.CONF_DHW_ENABLED: False}, mixed, "hybrid")
        for plant in ("no valve", "valve"):
            out[f"{house} / {plant} / stove in the bedroom"] = (
                {**h, **PLANTS[plant], c.CONF_DHW_ENABLED: False}, mixed, "stove")
    return out


def weather(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Outdoor °C, sun W/m² and price per kWh from midnight on, a cold clear day with two price peaks."""
    hour = np.arange(n) * STEP_H % 24.0
    out = -4.0 + 4.0 * np.cos((hour - 15.0) * math.pi / 12.0)
    sun = np.maximum(0.0, 220.0 * np.cos((hour - 12.5) * math.pi / 8.0)) * (abs(hour - 12.5) < 4.0)
    price = 1.0 + 1.4 * np.exp(-((hour - 8.0) / 1.5) ** 2) + 1.8 * np.exp(-((hour - 18.5) / 2.0) ** 2) - 0.45 * (hour < 5.0)
    return out, sun, price


class Plant:
    """The true house. Temperatures °C, masses kWh/K, conductances kW/K, powers kW."""

    def __init__(self, zoned: ThermalParameters, warmer: float) -> None:
        p, groups = zoned, zoned.zone_groups
        k = len(groups)
        self.p = p
        self.c_air = np.array([g.thermal_mass_kwh_per_k for g in groups])
        self.c_slab = np.array([g.slab_mass_kwh_per_k for g in groups])
        self.h_slab = np.array([g.slab_transfer_kw_per_k for g in groups])
        self.slab_fed = self.c_slab > 0.0
        share = np.array([g.ua_share for g in groups])
        self.loss = p.house_heat_loss_base * share / share.sum()
        emit = np.array([g.emitter_share for g in groups])
        self.emit = p.max_electrical_power * p.cop_nominal / p.emitter_design_delta_t * emit / emit.sum()
        area = np.array([g.area_share for g in groups])
        self.part = area / area.sum()
        self.between = np.zeros((k, k))
        index = {g.group_id: i for i, g in enumerate(groups)}
        for i, g in enumerate(groups):
            for peer, conductance in g.adjacency:
                self.between[i, index[peer]] = self.between[index[peer], i] = conductance
        self.direct = np.array([g.bypasses_valve for g in groups])
        self.valve = p.mixing_valve_mode != "none"
        self.wood = p.wood_tank_configured
        self.c_tank = max(p.buffer_tank_volume * 0.001163, 0.04)
        self.c_wood = max(p.wood_tank_volume * 0.001163, 0.04)
        self.c_dhw = max(p.dhw_tank_volume * 0.001163, 0.04)
        self.air = np.array([20.5, 19.5, 14.0])[:k] + warmer
        self.slab = np.where(self.slab_fed, self.air + 2.0, 0.0)
        self.tank, self.hot, self.fire = 35.0, 52.0, 58.0
        self.bill = self.fuel = self.missed_h = 0.0
        self.starts, self.was_on = 0, False

    def cop(self, outdoor: float, water: float) -> float:
        """A Carnot fraction that gives the nameplate COP at 7 °C out and 35 °C water."""
        def ideal(out: float, flow: float) -> float:
            return (flow + 273.15 + 3.0) / max(flow - out + 10.0, 12.0)
        return min(7.0, self.p.cop_nominal * ideal(outdoor, max(water, 25.0)) / ideal(7.0, 35.0))

    def curve(self, outdoor: float, target: float) -> float:
        """The valve's flow: what holds the rooms at ``target`` outdoors, corrected by the kitchen."""
        need = self.loss.sum() * (target - outdoor)
        return target + need / self.emit.sum() + 1.5 * self.slab_fed.any() + 4.0 * (target - self.air[0])

    def step(self, space_kw: float, dhw_kw: float, boiler_kw: float, valve_c: float, stove_kw: float,
             outdoor: float, sun: float, price: float, hour: float) -> None:
        """One step of the plan's powers. A boiler of ``boiler_kw`` in series lifts a flow short of the curve to it."""
        p, dt = self.p, STEP_H / SUB
        gains = sun * p.window_area * p.solar_orientation_factor * p.solar_heat_gain_coefficient / 1000.0 + p.internal_gains
        draw = 1.1 if 6.5 <= hour < 7.5 or 19.0 <= hour < 20.0 else 0.05
        on = space_kw + dhw_kw > 0.05
        self.starts += on and not self.was_on
        self.was_on = on
        for _ in range(SUB):
            room = max(0.0, p.buffer_max_temp - self.tank) * self.c_tank / dt
            made = min(space_kw * self.cop(outdoor, self.tank), room) if space_kw > 0.0 else 0.0
            node = np.where(self.slab_fed, self.slab, self.air)
            inlet = np.full(len(node), self.tank)
            from_wood = self.wood and self.fire > self.tank
            if self.valve:
                supply = self.fire if from_wood else self.tank
                mixed = min(supply, self.curve(outdoor, valve_c))
                inlet = np.where(self.direct, self.tank, mixed)
            heat = np.maximum(0.0, self.emit * (inlet - node))
            lift = np.maximum(0.0, self.emit * (self.curve(outdoor, valve_c) - node)) - heat if boiler_kw > 0.0 else 0.0 * heat
            lift *= min(1.0, boiler_kw / max(float(lift.sum()), 1e-9))
            self.fuel += FUEL_PRICE * float(lift.sum()) * dt
            loss = p.buffer_tank_heat_loss_coefficient * (self.tank - p.buffer_room_temp)
            drawn = heat.sum()
            if from_wood:
                self.fire -= dt * drawn / self.c_wood
                drawn = 0.0
            self.tank += dt * (made - drawn - loss) / self.c_tank
            self.fire -= dt * 0.002 * (self.fire - 15.0) / self.c_wood
            given = heat + lift
            rise = self.h_slab * (self.slab - self.air)
            air_in = (np.where(self.slab_fed, rise, given) + self.part * gains - self.loss * (self.air - outdoor)
                      + self.between @ self.air - self.between.sum(axis=1) * self.air)
            air_in[1] += stove_kw
            self.slab = np.where(self.slab_fed, self.slab + dt * (given - rise) / np.maximum(self.c_slab, 1e-9), 0.0)
            self.air = self.air + dt * air_in / self.c_air
            if p.dhw_enabled:
                self.hot += dt * (dhw_kw * self.cop(outdoor, self.hot) - draw - 0.002 * (self.hot - 20.0)) / self.c_dhw
        self.bill += price * (space_kw + dhw_kw) * STEP_H
        if p.dhw_enabled and draw > 1.0 and self.hot < p.dhw_min_temp:
            self.missed_h += STEP_H

    def seen(self, zones: bool, two_floors: bool, outdoor: float) -> ThermalState:
        """What the entry's sensors read: every room with zones, else the kitchen, and the bedroom upstairs."""
        slab = float(self.slab[self.slab_fed].mean()) if self.slab_fed.any() else float(self.air[0])
        upper = float(self.air[1]) if two_floors else float(self.air[0])
        more = {} if not zones else {
            "zone_temperatures": tuple(map(float, self.air)),
            "zone_slab_temperatures": tuple(float(s) if fed else float(a) for s, a, fed in zip(self.slab, self.air, self.slab_fed))}
        return ThermalState(
            room_temperature=float(self.air[0]) if not two_floors else 0.5 * (upper + float(self.air[0])),
            slab_temperature=slab, outdoor_temperature=outdoor, upper_floor_temperature=upper,
            lower_floor_temperature=float(self.air[0]), buffer_tank_temperature=float(self.tank),
            dhw_temperature=float(self.hot), wood_tank_temperature=float(self.fire) if self.wood else None, **more)


def judge(plant: Plant, air: np.ndarray, targets: np.ndarray, low: np.ndarray, high: np.ndarray, outdoor: float,
          ahead: tuple[np.ndarray, np.ndarray], weight: float, first: tuple[np.ndarray, ...]) -> dict[str, float]:
    """The one number and its parts. ``air`` is ``[rooms, steps]``."""
    under, over = np.maximum(0.0, low - air), np.maximum(0.0, air - high)
    band = np.maximum(targets - low, 1.0)  # as the solver's objective has it
    part = plant.part[:, None]
    # A room without an emitter owes nothing for being warmer than its target, in either arm.
    off = np.where((plant.emit > 0.0)[:, None], air - targets, np.minimum(air - targets, 0.0))
    comfort = weight * float(
        (10.0 * part * (under ** 2 + over ** 2)).sum() + opt._COMFORT_FLOOR_L1 * (under + over).sum()
        + opt._COMFORT_PULL * (part * (off / band) ** 2).sum())
    outside, prices = ahead
    air0, slab0, tank0, fire0, hot0 = first
    end = targets[:, -1]
    slab_cap = end + plant.loss * (end - outdoor) / np.maximum(plant.h_slab, 1e-9)
    kept = plant.c_air * (np.minimum(plant.air, end) - np.minimum(air0, end))
    kept = kept + np.where(plant.slab_fed, plant.c_slab * (np.minimum(plant.slab, slab_cap) - np.minimum(slab0, slab_cap)), 0.0)
    cheapest = np.argsort(prices)
    night = float(outside[cheapest[0]])
    power = kept.sum() / plant.cop(night, 35.0)
    for mass, now, was in ((plant.c_tank, plant.tank, tank0), (plant.c_wood * plant.wood, plant.fire, fire0),
                           (plant.c_dhw * plant.p.dhw_enabled, plant.hot, hot0)):
        power += mass * (now - was) / plant.cop(night, 0.5 * (now + was))
    hours = np.minimum(np.cumsum(np.full(len(prices), plant.p.max_electrical_power * STEP_H)), abs(power))
    left = math.copysign(float((np.diff(hours, prepend=0.0) * prices[cheapest]).sum()), power)
    return {
        "number": plant.bill + plant.fuel + comfort - left, "bill": plant.bill + plant.fuel, "comfort": comfort,
        "left": left,
        "kitchen_k": float((air[0] - targets[0]).mean()), "bedroom_k": float((air[1] - targets[1]).mean()),
        "cellar_c": float(air[2].mean()), "cold_h": float((under > 0.1).sum() * STEP_H), "over_kh": float(over.sum() * STEP_H),
        "starts": plant.starts, "missed_h": plant.missed_h}


def run(config: dict, kinds: tuple[str, str, str], source: str, zones: bool, null: int) -> dict[str, float]:
    """One arm over a day, planned anew every ``REPLAN`` steps from what its sensors read."""
    bare = {c.CONF_ROOM_TEMPERATURE_ENTITIES: ROOMS, **config}
    house = ThermalParameters.from_config(bare)
    answers = [
        za.ZoneAnswer("Kitchen", (ROOMS[0],), kinds[0], 40.0), za.ZoneAnswer("Bedroom", (ROOMS[1],), kinds[1], 30.0),
        za.ZoneAnswer("Cellar", (ROOMS[2],), kinds[2], 20.0, 0.8, CELLAR_C if kinds[2] == "none" else None)]
    stored = {**bare, c.CONF_ZONE_GROUPS: za.build_groups(answers, bare, house)}
    truth = ThermalParameters.from_config(stored)
    if LOW_CEILING:
        planned_from = {**stored, c.CONF_ZONE_GROUPS: [
            {**g, "comfort_min_c": CELLAR_C + c.DEFAULT_MIN_TEMP - c.DEFAULT_COMFORT_TEMP_NIGHT, "comfort_max_c": 14.0}
            if g["emitter_share"] == 0.0 else g for g in stored[c.CONF_ZONE_GROUPS]]}
    else:
        planned_from = stored
    plant = Plant(truth, 0.05 * null)
    params = ThermalParameters.from_config(planned_from) if zones else house
    solver = opt.HeatPumpOptimizer(ThermalModel(params), opt.OptimizationConfig(time_step_minutes=float(STEP_MIN)))
    judged = opt.HeatPumpOptimizer(ThermalModel(truth), opt.OptimizationConfig(time_step_minutes=float(STEP_MIN)))
    out, sun, price = weather(2 * DAY_STEPS + PLAN_STEPS)
    clock = np.arange(DAY_STEPS) * STEP_H % 24.0
    targets, low, high, _ = judged._build_comfort_bounds(clock, DAY_STEPS, None, None)
    stove = np.where((np.arange(len(out)) * STEP_H % 24.0 >= 17.0) & (np.arange(len(out)) * STEP_H % 24.0 < 21.0), 1.5, 0.0)
    stove = stove if source == "stove" else 0.0 * stove
    air, plan, at, first = [], None, 0, ()
    for i in range(2 * DAY_STEPS):
        if i % DAY_STEPS == 0:
            plant.fire = 58.0  # a fire at midnight, the same in both arms
        if i == DAY_STEPS:
            first = (plant.air.copy(), plant.slab.copy(), plant.tank, plant.fire, plant.hot)
            plant.bill = plant.fuel = plant.missed_h = 0.0
            plant.starts, air = 0, []
        if i == 0 or (i - null * round(1.0 / STEP_H)) % (WARM_REPLAN if i < DAY_STEPS else REPLAN) == 0:
            ahead = slice(i, i + PLAN_STEPS)
            more = {}
            if source == "stove":
                width = 3 if zones else 2
                more["room_heat_kw"] = np.zeros((PLAN_STEPS, width))
                more["room_heat_kw"][:, 1 if zones else 0] = stove[ahead]
            inputs = solve_inputs(
                initial_state=plant.seen(zones, house.two_zone_enabled, float(out[i])), prices=price[ahead],
                outdoor_temps=out[ahead], solar_radiation=sun[ahead], start_time=START + timedelta(hours=i * STEP_H), **more)
            if source == "hybrid":
                forecast = opt.replace(
                    inputs.forecast, source_cost=np.full(PLAN_STEPS, FUEL_PRICE),
                    second_source=SecondSource(capacity_kw=np.full(PLAN_STEPS, BOILER_KW), design_spread_k=5.0))
                inputs = opt.replace(inputs, forecast=forecast)
            plan, at = solver.optimize(inputs=inputs), i

        def planned(name: str, default: float = 0.0) -> float:
            series = getattr(plan, name)
            return default if series is None or len(series) <= i - at or series[i - at] is None else float(series[i - at])

        plant.step(
            planned("power_schedule"), planned("dhw_power_schedule"), BOILER_KW if source == "hybrid" else 0.0,
            planned("valve_target_schedule", house.mixing_valve_target or house.comfort_ceiling), float(stove[i]), float(out[i]), float(sun[i]), float(price[i]), float(clock[i % DAY_STEPS]))
        air.append(plant.air.copy())
    return judge(plant, np.array(air).T, targets, low, high, float(out[:DAY_STEPS].mean()),
                 (out[:DAY_STEPS], price[:DAY_STEPS]),
                 solver.config.comfort_weight, first)


def _job(job: tuple) -> dict[str, float]:
    return run(*job)


def main() -> int:
    ask = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ask.add_argument("--rows", default="")
    ask.add_argument("--jobs", type=int, default=4)
    ask.add_argument("--same", action="store_true")
    ask.add_argument("--step", type=int, default=30, help="minutes per plan step; the product's own is 15")
    ask.add_argument("--nulls", type=int, default=0, help="repeats per arm, up to 4")
    ask.add_argument("--cellar", type=float, default=12.0, help="the unheated cellar's target, degC")
    ask.add_argument("--low-ceiling", action="store_true")
    args = ask.parse_args()
    os.environ["ZONE_PLAN_CELLAR_C"] = str(args.cellar)
    os.environ["ZONE_PLAN_LOW_CEILING"] = str(int(args.low_ceiling))
    os.environ["ZONE_PLAN_STEP_MIN"] = str(args.step)
    nulls = tuple(range(args.nulls)) or (0, 2)
    chosen = {name: row for name, row in rows().items() if args.rows in name}
    jobs = [(*row, zones and not args.same, null) for row in chosen.values() for zones in (False, True) for null in nulls]
    worse = []
    print("row | number without -> with zones (change, noise) | bill | comfort | cold h | over K h | starts | missed hot water h | kitchen and bedroom K from target | cellar C")
    with ProcessPoolExecutor(args.jobs) as pool:
        got = pool.map(_job, jobs)
        for name in chosen:
            arms = [[next(got) for _ in nulls] for _ in (False, True)]
            mean = [{key: sum(one[key] for one in arm) / len(arm) for key in arm[0]} for arm in arms]
            noise = sum(max(one["number"] for one in arm) - min(one["number"] for one in arm) for arm in arms)
            change = mean[1]["number"] - mean[0]["number"]
            bad = change > noise or mean[1]["missed_h"] > mean[0]["missed_h"]
            if bad:
                worse.append(name)
            print(f"{name} | {mean[0]['number']:.2f} -> {mean[1]['number']:.2f} ({change:+.2f}, {noise:.2f}){' WORSE' if bad else ''} | "
                  + " | ".join(f"{mean[0][k]:.2f} -> {mean[1][k]:.2f}" for k in ("bill", "comfort", "cold_h", "over_kh", "starts", "missed_h", "kitchen_k", "bedroom_k", "cellar_c")),
                  flush=True)
    print(f"RESULT {len(chosen)} rows, {len(worse)} worse")
    return 1 if worse else 0


if __name__ == "__main__":
    sys.exit(main())
