#!/usr/bin/env python3
"""A cold tank in its evening window, re-planned by solves that take minutes (#5065).

The coordinator's own cycle on a simulated clock: it reads the sensors, solves for
real, and the answer lands ``--solve`` minutes later. Until then the plan in force
runs, a step at a time, as the arbiter's minute tick runs it. The house and the tank
are a copy of the package's own thermal model taken at the start, so the plan and the plant agree
but for what the coordinator learns on the way, and what is lost is lost to the clock alone. The next cycle starts one interval after the last
ended, as Home Assistant schedules it.

Each row is one solve time and one phase (minutes past the quarter of the cycle that
first sees the cold tank): the tank an hour into the window and at its end, °C, the
minutes of the window it spent under ``WARM_C``, and the degree minutes it was short, then over the evening the kWh of hot
water and of heating a plan booked in steps that were over when it landed and that the
plan before it did not run, and how often hot water started in the window.
``--fuse-a`` caps the pump under the main fuse. Null control: ``--solve 0.3`` loses nothing and reads the same at the base.

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/late_plan_closed_loop.py [--solve 0.3 4 8 14 21] [--phase 0 5 10]

``--shortest 0 10 15 --solve 0.017 0.3 5 --phase 2 5 8 13`` serves the plan by the pump control instead (#5079): the
minutes from the cold reading to the first hot water, and those in which the control refuses the planned duty in the hour.

From the root of the tree to measure; run this file by its path for another tree.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import dataclasses
import inspect
import itertools
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from functools import partial
from types import SimpleNamespace
from unittest import mock

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import numpy as np

from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW, _r9f13_inline, _r9f13_make
from heatpump_optimizer import coordinator as cm, duty_switch, pump_arbiter, pump_mode, solve_gate
from heatpump_optimizer.plan_step import plan_step_index
from heatpump_optimizer.thermal_model import WeatherSeries, planned_draw_runs

INTERVAL_MIN = 15.0
COLD_C, WARM_C = 44.0, 45.0
WINDOW = (17, 21)
OPTIONS = {
    "dhw_enabled": True, "dhw_tank_volume": 200, "dhw_temp_entity": "sensor.dhw", "dhw_schedule_enabled": True,
    "dhw_windows": "17:00-21:00", "dhw_legionella_enabled": False, "optimization_interval": 15,
}


class Loop:
    """One house: its clock, its plant, and the coordinator that plans for it."""

    def __init__(self, name: str, start_min: float, cold_at_min: float, **options: object) -> None:
        """``start_min`` and ``cold_at_min`` count from 17:00."""
        self.five = _R9F13_NOW.replace(hour=WINDOW[0])
        self.at, self.cold_at = start_min, cold_at_min
        self._freeze()
        self.hass, _entry, self.coord = _r9f13_make(name, {**OPTIONS, **options})
        self.tank, self.room, self.state = 50.0, 21.0, None
        self.house: object = None
        self.track: list[tuple[float, float]] = []
        self.lost = np.zeros(2)
        self.starts, self._charging = 0, False  # hot-water charges begun in the window
        self.plans: list[tuple[float, float, object]] = []  # (asked at, landed at, plan)

    def _freeze(self) -> None:
        self.now = self.five + timedelta(minutes=self.at)
        dt_util.freeze(self.now)

    @property
    def plan(self) -> object:
        return self.coord._pipeline.hub.result

    def legs(self, plan: object, at: object) -> np.ndarray:
        """What ``plan`` runs at ``at``, kW: heating and hot water."""
        i = None if plan is None else plan_step_index(plan, at)
        return np.zeros(2) if i is None else np.array([plan.power_schedule[i], (plan.dhw_power_schedule or [0.0] * (i + 1))[i]])

    def advance(self, minutes: float) -> None:
        """The plant under the plan in force, in steps of at most a minute."""
        end = self.at + minutes
        while self.at < end - 1e-9:
            dt_min = min(1.0, end - self.at)
            # One house for the whole run: the coordinator may learn the cold reading as a tap, the plant must not draw it.
            self.house = model = self.house or copy.deepcopy(self.coord._thermal_model)
            if self.state is None:
                self.state = self.coord._current_state
            self.state = dataclasses.replace(self.state, dhw_temperature=self.tank)
            space, dhw = self.legs(self.plan, self.now)
            charging = planned_draw_runs(float(dhw))
            self.starts += charging and not self._charging and self.at >= 0.0
            self._charging = charging
            one = np.ones(1)
            room, slab, upper, lower, tank, buffer = (float(track[-1]) for track in model.simulate_trajectory_with_dhw(
                self.state, one * space, one * dhw, WeatherSeries(
                    outdoor_temps=one * -5.0, wind_speeds=one * 3.0, precipitation=one * 0.0, solar_radiation=one * 0.0),
                step_hours=one * self.now.hour, dt_hours=dt_min / 60.0)[:6])
            self.tank, self.state = tank, dataclasses.replace(
                self.state, room_temperature=room, slab_temperature=slab, upper_floor_temperature=upper,
                lower_floor_temperature=lower, buffer_tank_temperature=buffer)
            if self.at < self.cold_at <= self.at + dt_min:
                self.tank = COLD_C
            self.at += dt_min
            self._freeze()
            self.track.append((self.at, self.tank))

    async def cycle(self, minutes: float, fails: bool = False) -> None:
        """Read, solve for ``minutes``, land; then the wait for the next cycle."""
        asked = self.at
        for name, value in (("sensor.dhw", self.tank), ("sensor.indoor", self.room if self.state is None else self.state.room_temperature)):
            self.hass.states.set(name, FakeState(f"{value:.2f}", unit="°C"))
        await self.coord._update_current_state()

        async def solve(hass: object, optimizer: object, inputs: object) -> object:
            result = await _r9f13_inline(hass, optimizer, inputs)
            ran = {}
            for i, start in enumerate(result.timestamps[:4]):
                ran[i] = self.legs(self.plan, start)
            self.advance(minutes)
            if fails:
                raise RuntimeError("no plan")
            for i, was in ran.items():
                if self.at >= self.cold_at and result.timestamps[i] + timedelta(minutes=15) <= self.now:
                    booked = np.array([result.power_schedule[i], result.dhw_power_schedule[i]])
                    self.lost += np.maximum(booked - was, 0.0) * 0.25
            self.plans.append((asked, self.at, result))
            return result

        clock = SimpleNamespace(monotonic=lambda: self.at * 60.0)
        with mock.patch.object(cm, "_await_optimize", solve), mock.patch.object(solve_gate, "time", clock):
            await self.coord.async_run_optimization()

    async def run(self, until_min: float, times: list[float], fail_every: int = 0, wait: float = INTERVAL_MIN) -> None:
        """Cycles until ``until_min``, the solve times taken in turn; every ``fail_every``-th solve fails at its end."""
        n = 0
        while self.at < until_min:
            await self.cycle(times[n % len(times)], fails=fail_every > 0 and n % fail_every == fail_every - 1)
            self.advance(wait)
            n += 1


class Controlled(Loop):
    """The same house with its plan served by the pump control's own leg rule, a pass a minute (#5079).

    The pump runs one duty at a time at the step's whole draw, and in a step kept for the other duty at the last one's."""

    def __init__(self, *args: object, **options: object) -> None:
        super().__init__(*args, **options)
        self.served: list[tuple[float, str | None, str | None]] = []  # (at, planned duty, served duty)
        self.ran: list[tuple[float, str | None, float]] = []  # (at, served duty, kW)
        self.last_kw = 2.0

    def legs(self, plan: object, at: object) -> np.ndarray:
        if at == self.now and hasattr(duty_switch, "carried"):  # as the control's inputs carry it
            plan = duty_switch.carried(duty_switch.record_for(self.coord), plan, at, self.coord._config)
        legs, i = super().legs(plan, at), None if plan is None else plan_step_index(plan, at)
        if i is None or at != self.now:
            return legs
        rec, asked = duty_switch.record_for(self.coord), pump_arbiter.step_duty(plan, at)
        # The tree before #5079 is told a pass may land a tick late.
        late = {"late_min": 1.0} if "late_min" in inspect.signature(duty_switch.served_leg).parameters else {}
        duty = duty_switch.served_leg(rec, plan, i, asked, at, self.coord._config, INTERVAL_MIN, None, **late)
        mode = {"space": pump_mode.MODE_HEAT, "dhw": pump_mode.MODE_DHW}.get(duty)
        if mode is not None and (rec.leg is None or rec.leg[0] != mode):
            rec.leg = (mode, at, None if rec.leg is None else rec.leg[0])
        self.served.append((self.at, asked, duty))
        # Idle keeps the pump's mode and its leg, and runs nothing; a level under the plan's floor the control reads as idle.
        asked_kw = float(legs.sum()) if duty != "idle" else 0.0
        kept = duty != asked and asked in ("space", "dhw")
        self.last_kw = asked_kw or self.last_kw
        kw = self.last_kw if kept and duty in ("space", "dhw") else asked_kw
        self.ran.append((self.at, duty, kw))
        return kw * np.array([duty == "space", duty == "dhw"], dtype=float)


def control_row(shortest: float, solve: float, cold: float, options: dict[str, object]) -> str:
    """One tank read cold ``cold`` minutes into a quarter, a plan every five minutes after the last, as a printed row."""
    logging.disable(logging.CRITICAL)
    house = Controlled(f"control_{shortest}_{solve}_{cold}", cold - 0.01 - 3 * (5.0 + solve), cold,
                       mode_leg_dhw_min_minutes=shortest, **options)
    try:
        asyncio.run(house.run(cold + 60.0, [solve], wait=5.0))
    finally:
        dt_util.freeze(None)
    passes = [(at - cold, asked, duty) for at, asked, duty in house.served if at >= cold]
    first = next((at for at, _asked, duty in passes if duty == "dhw"), float("inf"))
    track = [(m, t) for m, t in house.track if cold <= m <= cold + 60.0]
    under = sum(b[0] - a[0] for a, b in zip(track, track[1:]) if b[1] < WARM_C)
    refused = [sum(asked == leg != duty for _at, asked, duty in passes) for leg in ("dhw", "space")]
    return f"{shortest:8g} | {solve:5.2g} | {cold:4g} | {first:15.0f} | {under:12.0f} | {refused[0]:17d} | {refused[1]:15d}"


GRID = ("solve", "landing", "floor", "fuse", "legs", "shortest")


def grid_row(solve: float, landing: float, floor: float, fuse: float, kind: str, shortest: float) -> str:
    """One house through an hour and a quarter of the pump control, levels held to the pump's ``floor``, as a printed row.

    The tank is read at 44 °C, or the house at its planned temperature alone, by the plan that lands ``landing``
    minutes into a quarter; the next cycle starts a quarter after each landing."""
    logging.disable(logging.CRITICAL)
    options = {"heat_pump_min_power": floor, "heat_pump_switch_entity": "switch.pump", "dhw_enabled": kind != "heating",
               "mode_leg_dhw_min_minutes": shortest, "mode_leg_heat_min_minutes": shortest, **fuse_options(fuse)}
    asked = landing - solve
    house = Controlled(f"grid_{solve}_{landing}_{floor}_{fuse}_{kind}_{shortest}", asked - 2 * (solve + INTERVAL_MIN), asked - 0.01, **options)
    if kind == "hot water":  # a house warm enough to ask for none
        house.room = 25.0
        house.hass.states.set("sensor.indoor", FakeState("25.0", unit="°C"))
    try:
        asyncio.run(house.run(landing + 75.0, [solve]))
    finally:
        dt_util.freeze(None)
    seen = [passed for passed in house.ran if passed[0] >= asked]
    on = [kw > 0.1 for _at, _duty, kw in seen]
    starts = sum(now and not before for before, now in zip(on, on[1:]))
    low = sum(0.1 < kw < floor - 1e-6 for _at, _duty, kw in seen)
    legs = [(duty, sum(1 for _ in group)) for duty, group in itertools.groupby(duty for _at, duty, kw in seen if kw > 0.1)]
    short = min((minutes for duty, minutes in legs[1:-1] if duty == "dhw"), default=0)
    first = next((at - asked for at, duty, kw in seen if duty == "dhw" and kw > 0.1), -1.0)
    kwh = [sum(kw for _at, duty, kw in seen if duty == leg) / 60.0 for leg in ("dhw", "space")]
    return (f"{solve:g} | {landing:g} | {floor:g} | {fuse:g} | {kind} | {shortest:g} | {starts} | {low} | {short} | "
            f"{first:.0f} | {kwh[0]:.2f} | {kwh[1]:.2f} | {house.tank:.1f}")


def fuse_options(amperes: float) -> dict[str, object]:
    return {"fuse_guard_enabled": True, "main_fuse_amperes": amperes, "main_fuse_phases": 1} if amperes else {}


def row(times: list[float], phase: float, warm_cycles: int = 2, fail_every: int = 0, wait: float = INTERVAL_MIN, options: dict[str, object] | None = None) -> str:
    """One house's evening, as a printed row."""
    logging.disable(logging.CRITICAL)  # a planned failure is logged by the pipeline with its traceback
    # With two cycles before it, a plan is in force and a solve has been timed when the tank is first read cold.
    lead = sum(times[i % len(times)] + wait for i in range(warm_cycles))
    house = Loop(f"late_{times}_{phase}", phase - lead, phase - 0.5, **(options or {}))
    if not warm_cycles:
        house.tank, house.cold_at = COLD_C, phase
    try:
        asyncio.run(house.run(240.0, times, fail_every, wait))
    finally:
        dt_util.freeze(None)
    window = [(m, t) for m, t in house.track if 0.0 <= m <= 240.0]
    hour = min(window, key=lambda point: abs(point[0] - 60.0))[1]
    under = sum(b[0] - a[0] for a, b in zip(window, window[1:]) if b[1] < WARM_C)
    short = sum((b[0] - a[0]) * max(WARM_C - b[1], 0.0) for a, b in zip(window, window[1:]))
    return (f"{'/'.join(f'{t:g}' for t in times):>9} | {phase:5g} | {hour:10.1f} | {window[-1][1]:10.1f} | {under:13.0f} | {short:12.1f} | "
            f"{house.lost[1]:18.2f} | {house.lost[0]:16.2f} | {len(house.plans):6d} | {house.starts}")


def main() -> int:
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--solve", type=float, nargs="+", default=[0.3, 4.0, 8.0, 14.0, 21.0])
    ask.add_argument("--phase", type=float, nargs="+", default=[0.0, 5.0, 10.0])
    ask.add_argument("--mixed", action="store_true", help="one house whose solves take the --solve times in turn")
    ask.add_argument("--warm-cycles", type=int, default=2, help="cycles before the tank is cold; 0 is a start with a cold tank")
    ask.add_argument("--fail-every", type=int, default=0, help="every n-th solve fails at its end")
    ask.add_argument("--fuse-a", type=float, default=0.0, help="a one-phase main fuse of this many amperes, its guard on, no other house load")
    ask.add_argument("--wait", type=float, default=INTERVAL_MIN, help="minutes from a landing to the next cycle; 7 with --solve 8 asks at every quarter's start")
    ask.add_argument("--grid", action="store_true", help="the pump control over solve time, landing minute, pump floor, fuse and legs: starts, levels under the floor, runs")
    ask.add_argument("--shortest", type=float, nargs="+", help="serve the plan by the pump control's leg rule at these shortest hot-water runs, min; "
                                                               "--phase is then the minute of the quarter the tank is read cold at")
    ask.add_argument("--jobs", type=int, default=4)
    args = ask.parse_args()
    cases = [(times, phase) for times in ([args.solve] if args.mixed else [[t] for t in args.solve]) for phase in args.phase]
    options = fuse_options(args.fuse_a)
    if args.grid:
        print(" | ".join((*GRID, "starts", "min under floor", "shortest hot water", "first hot water", "hot water kWh", "heating kWh", "tank")))
        # A shortest run can matter only where two legs compete; 1 s and 18 s differ only there too.
        where = tuple(itertools.product((1.0, 4.0, 8.0, 12.0, 14.0), (0.5, 1.0, 2.0), (0.0, 9.13)))
        rows = [(solve, *cell, kind, shortest) for cell in where for kind, solves, runs in (
            ("both", (1 / 60, 0.3, 5.0), (0.0, 10.0, 15.0)), ("heating", (0.3, 5.0), (10.0,)), ("hot water", (0.3, 5.0), (10.0,)))
            for solve in solves for shortest in runs]
        with ProcessPoolExecutor(args.jobs) as pool:
            for line in pool.map(grid_row, *zip(*rows), chunksize=4):
                print(line, flush=True)
        return 0
    if args.shortest is not None:
        print("shortest | solve | cold | first hot water | min under 45 | hot water refused | heating refused")
        rows = [(shortest, solve, cold, options) for shortest in args.shortest for solve in args.solve for cold in args.phase]
        with ProcessPoolExecutor(args.jobs) as pool:
            for line in pool.map(control_row, *zip(*rows)):
                print(line, flush=True)
        return 0
    print("solve min | phase | tank 18:00 | tank 21:00 | min under 45 | K min short | hot water lost kWh | heating lost kWh | cycles | hot water starts")
    with ProcessPoolExecutor(args.jobs) as pool:
        for line in pool.map(partial(row, warm_cycles=args.warm_cycles, fail_every=args.fail_every, wait=args.wait, options=options), *zip(*cases)):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
