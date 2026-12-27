#!/usr/bin/env python3
"""R10-DEMAND-OVERBOOK (#2499): closed-loop replay of the real coordinator on synthetic installs.

Each arm runs the coordinator's own ``_update_current_state`` (every learner)
and the real optimizer every 30 min against a SYNTHETIC true house -- a
``ThermalModel`` whose parameters the arm sets -- with no heat sensor. The
pump may deliver less than commanded (``deliver``: a setpoint-driven or
capped pump), and draws ``idle`` kW of standby while off. Prices are flat
unless the arm says ``spread``: with no price to chase, any excess the plan
books is demand, not arbitrage (the flat-price null).

Per arm it prints one ``RESULT`` line:

  scale        the learned ``house_heat_loss_scale`` after the run; ``true``
               is the synthetic house's own.
  plan/deliv   the plan's 12-hour energy at 00:00 and 12:00, summed per day,
               over the electric energy the house actually received that
               day, days 2..end (day 1 is the learner's warm-up).
  samples      the house learner's accepted samples.

Arms whose name ends ``_oracle`` replace the slab seed with the TRUE house's
slab: the upper bound a perfect slab estimate reaches, and the control that
attributes the learner's bias to the slab seed rather than to the learner.

``--dp`` adds the DP reference: after the ``owner_i01`` arm it solves the
same 12-hour window by dynamic programming over a (room, slab) grid on the
coordinator's own learned model, and prints the optimizer's plan and the DP
optimum on one objective (``_dp_reference`` says which), then again on the
TRUE house from its true slab: ``dp_true.dp_kwh`` is the energy the house
actually needed, the reference the plan's ``plan_kwh`` is booked against.

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/r10_demand_overbook.py [--dp] [ARM ...]
"""
from __future__ import annotations

import asyncio
import copy
import json
import subprocess
import sys
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import numpy as np

DT_MIN = 30.0
MIN_TEMP = 20.0


class _LearnersBefore:
    """The learners' members on a tree where the coordinator holds them itself."""

    def __init__(self, coord):
        object.__setattr__(self, "_coord", coord)

    def __getattr__(self, name):
        return getattr(self._coord, "_" + name)

    def __setattr__(self, name, value):
        setattr(self._coord, "_" + name, value)


def learners_of(coord):
    """``coord._learned``, or ``coord``'s own members on a tree without ``thermal_learning``."""
    return getattr(coord, "_learned", None) or _LearnersBefore(coord)


def _deliver_owner(c):
    return min(3.0, 0.4 * c) if c > 0.05 else 0.0


OWNER = {"clamp": True, "pmin": 1.5, "pmax": 5.0, "true_scale": 0.6, "days": 10}
ARMS = {
    "null": {},
    "true0.5": {"true_scale": 0.5},
    "slab3x": {"true": {"slab_thermal_mass": 15.0}},
    "meter_half": {"deliver": "half"},
    "meter_half_oracle": {"deliver": "half", "slab_oracle": True},
    "meter_sat3": {"deliver": "sat3"},
    "nometer_half": {"meter": False, "deliver": "half"},
    "owner_ideal": {**OWNER},
    "owner_i01": {**OWNER, "idle": 0.1, "deliver": "owner"},
    "owner_i01_oracle": {**OWNER, "idle": 0.1, "deliver": "owner", "slab_oracle": True},
    "owner_i01_spread": {**OWNER, "idle": 0.1, "deliver": "owner", "spread": True},
    "owner_i03": {**OWNER, "idle": 0.3, "deliver": "owner"},
}
DELIVER = {
    None: lambda c: c,
    "half": lambda c: 0.5 * c,
    "sat3": lambda c: min(c, 3.0),
    "owner": _deliver_owner,
}


def _weather(day, h):
    return float(8.0 + 2.0 * np.sin(day * 0.9) + 4.0 * np.sin((h - 14.0) / 24.0 * 2 * np.pi))


def _day(day, spread):
    h = np.arange(48) * 0.5
    prices = 1.3 + 0.9 * np.sin(2 * np.pi * (h - 7.5) / 24.0) if spread else np.full(48, 1.3)
    return prices, np.array([_weather(day, x) for x in h])


def run(name, dp=False):
    import homeassistant.util.dt as dt_mod
    from harness import FakeEntry, FakeHass, FakeState
    from profiles import solve_inputs

    import heatpump_optimizer.coordinator as C
    import solve_state  # noqa: F401  (setters for the pipeline's read-only names)
    from heatpump_optimizer import boost
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState

    arm = ARMS[name]
    meter = arm.get("meter", True)
    deliver = DELIVER[arm.get("deliver")]
    cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "optimization_interval": DT_MIN,
        "heat_pump_min_power": arm.get("pmin", 1.0), "heat_pump_max_power": arm.get("pmax", 5.0),
    }
    if meter:
        cfg["heat_pump_power_entity"] = "sensor.hp_power"
    coord = C.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    coord._snapshots_loaded = True
    getattr(coord, "_ctx", coord)._thermal_params.dhw_enabled = False
    true_params = copy.deepcopy(getattr(coord, "_ctx", coord)._thermal_params)
    true_params.house_heat_loss_scale = arm.get("true_scale", 1.0)
    for key, value in arm.get("true", {}).items():
        setattr(true_params, key, value)
    house = ThermalModel(true_params)
    held = {}
    if arm.get("slab_oracle"):
        plan_value = C._open_loop_plan_value
        C._open_loop_plan_value = lambda r, attr, now: (
            held["house"].slab_temperature if attr == "slab_temp_trajectory" else plan_value(r, attr, now))

        async def true_slab(*_args):
            return held["house"].slab_temperature
        moved = getattr(C, "thermal_learning", None)
        setattr(moved.ThermalLearning if moved else C, "_propagated_slab", true_slab)
    opt = HeatPumpOptimizer(coord._thermal_model, OptimizationConfig(
        horizon_hours=12.0, time_step_minutes=DT_MIN, target_temp=21.0, min_temp=MIN_TEMP,
        max_temp=23.0, clamp_planned_levels=arm.get("clamp", False)))
    hs = ThermalState(room_temperature=21.0, outdoor_temperature=8.0, slab_temperature=22.0)
    start = dt_mod.parse_datetime("2026-10-05T00:00:00+00:00")
    draw, day = 0.0, -1
    delivered, planned = {}, {}
    for i in range(int(arm.get("days", 6) * 48)):
        t = start + timedelta(minutes=i * DT_MIN)
        day += t.hour == 0 and t.minute == 0
        dt_mod.freeze(t)
        held["house"] = hs
        h = t.hour + t.minute / 60.0
        out = _weather(day, h)
        coord.hass.states.set("sensor.indoor", FakeState(f"{hs.room_temperature:.3f}", last_updated=t, unit="°C"))
        coord.hass.states.set("sensor.outdoor", FakeState(f"{out:.3f}", last_updated=t, unit="°C"))
        if meter:
            coord.hass.states.set("sensor.hp_power", FakeState(f"{draw:.3f}", last_updated=t, unit="kW"))
        asyncio.run(coord._update_current_state())
        state = getattr(coord, "_ctx", coord)._current_state
        p1, o1 = _day(day, arm.get("spread", False))
        p2, o2 = _day(day + 1, arm.get("spread", False))
        k = int(round(h * 2))
        window = (np.concatenate([p1, p2])[k:k + 24], np.concatenate([o1, o2])[k:k + 24])
        res = opt.optimize(inputs=solve_inputs(
            initial_state=state, prices=window[0], outdoor_temps=window[1], start_time=t))
        coord._optimization_result = res
        commanded = float(res.power_schedule[0])
        if t.minute == 0 and t.hour in (0, 12):
            planned[day] = planned.get(day, 0.0) + float(np.sum(res.power_schedule)) * DT_MIN / 60.0
        boost.adopt_plan(coord, {
            "power": commanded, "setpoint": 23.0, "mode": "auto", "power_normalized": commanded / 5.0,
            "heat_pump_on": commanded > 0.05, "displace_value": 0.0, "space_reason": "plan"})
        heat_e = deliver(commanded)
        draw = heat_e + (arm.get("idle", 0.0) if heat_e <= 0.05 else 0.0)
        delivered[day] = delivered.get(day, 0.0) + heat_e * DT_MIN / 60.0
        hs = house.simulate_step(hs, heat_e, out, dt_hours=DT_MIN / 60.0, hour_of_day=h)
        hs.outdoor_temperature = out
    days = sorted(delivered)[1:]
    row = {
        "arm": name,
        "scale": round(learners_of(coord).house_heat_loss_scale, 3),
        "true": arm.get("true_scale", 1.0),
        "plan/deliv": round(sum(planned[d] for d in days) / max(sum(delivered[d] for d in days), 1e-9), 3),
        "plan_kwh": [round(planned[d], 1) for d in days],
        "deliv_kwh": [round(delivered[d], 1) for d in days],
        "samples": learners_of(coord).house_heat_loss_samples,
        "room": round(hs.room_temperature, 2),
    }
    if dp:
        row["dp_learned"] = _dp_reference(opt, state, window, res, t)
        row["dp_learned"]["prod_cost"] = _production_cost(opt, state, window, t, res.power_schedule)
        true_opt = HeatPumpOptimizer(house, opt.config)
        row["dp_true"] = _dp_reference(
            true_opt, replace(state, slab_temperature=held["house"].slab_temperature), window, res, t)
    return row


def _production_cost(opt, state, window, t, schedule):
    """The optimizer's own full objective on ``schedule``, for the same inputs.

    The DP's objective is a reconstruction; this is the cross-check that it
    prices what the solve prices: ``plan_cost`` must equal ``prod_cost`` up to
    the grid's rounding, or the reference measures a different problem (#2499:
    a flat comfort band read the night setback as a breach and a 26 % gap).
    """
    from profiles import solve_inputs

    from heatpump_optimizer.optimizer import HeatPumpOptimizer

    got = {}
    solve = HeatPumpOptimizer._solve_objectives

    def capture(self, h):
        built = solve(self, h)
        got["objective"] = built[1]
        return built
    opt._solve_objectives = capture.__get__(opt)
    try:
        opt.optimize(inputs=solve_inputs(
            initial_state=state, prices=window[0], outdoor_temps=window[1], start_time=t))
    finally:
        del opt._solve_objectives
    return round(float(got["objective"](np.asarray(schedule, dtype=float))), 3)


def comfort_schedule(opt, t, n):
    """The solve's own per-step (target, floor, ceiling) over ``n`` steps from ``t``.

    Read from ``_build_comfort_bounds``, the one site that builds them, with
    no margins and no mold floor; its fourth element (the pre-mold comfort
    floor and the padded mold floor) is not the DP's. tests/features.py
    drives this function, so a caller left on another return shape is red.
    """
    dt_h = DT_MIN / 60.0
    hours = [(t.hour + t.minute / 60.0 + i * dt_h) % 24.0 for i in range(n)]
    targets, floors, ceilings, _ = opt._build_comfort_bounds(
        np.array(hours), n, None, None, [t + timedelta(minutes=DT_MIN * i) for i in range(n)])
    return targets, floors, ceilings


def _dp_reference(opt, state, window, res, t):
    """The optimizer's plan against a DP optimum, both on ``model`` and one objective.

    The objective is the optimizer's own, on ``opt.model``, less the terms
    that couple steps: energy cost, the comfort-floor and ceiling penalties
    and the pull to target per step (its constants, on the solve's own
    day/night comfort schedule), and its terminal cost
    (``opt._terminal_cost``) on the end state. Cycling and capacity are left
    out, so the DP is the optimum of a relaxation and ``gap`` >= 0 up to the
    grid's interpolation error.
    """
    from scipy.interpolate import RegularGridInterpolator

    from heatpump_optimizer import optimizer as O

    prices, outdoor = window
    model = opt.model
    terminal = opt._terminal_cost(prices, outdoor)[0]
    n, dt_h = len(prices), DT_MIN / 60.0
    hours = [(t.hour + t.minute / 60.0 + i * dt_h) % 24.0 for i in range(n)]
    levels = [0.0, *np.arange(1.5, 5.01, 0.25)]
    rooms, slabs = np.arange(17.0, 25.01, 0.1), np.arange(17.0, 35.01, 0.25)

    def step(room, slab, p, i):
        s = model.simulate_step(replace(state, room_temperature=room, slab_temperature=slab),
                                p, outdoor[i], dt_hours=dt_h, hour_of_day=hours[i])
        return s.room_temperature, s.slab_temperature

    cfg = opt.config
    # The solve's own per-step comfort schedule (day/night target and band),
    # from the one site that builds it, never the flat config target: a flat
    # 21/20 band priced the night setback the solve is allowed as a breach.
    targets, floors, ceilings = comfort_schedule(opt, t, n)
    bands = np.maximum(targets - floors, 1.0)

    def stage(room, p, i):
        under = np.maximum(0.0, floors[i] - room)
        over = np.maximum(0.0, room - ceilings[i])
        return (prices[i] * p * dt_h * cfg.price_weight
                + cfg.comfort_weight * (10.0 * under ** 2 + 5.0 * over ** 2 + O._COMFORT_FLOOR_L1 * under)
                + O._COMFORT_PULL_SINGLE_ZONE * cfg.comfort_weight * ((room - targets[i]) / bands[i]) ** 2)

    grid = [(room, slab) for room in rooms for slab in slabs]
    to_go = [None] * (n + 1)
    ends = np.array([terminal(np.array([room]), np.array([slab]), np.array([room]), np.array([room]))
                     for room, slab in grid])
    to_go[n] = RegularGridInterpolator((rooms, slabs), ends.reshape(len(rooms), len(slabs)),
                                       bounds_error=False, fill_value=None)
    for i in reversed(range(n)):
        best = np.full(len(grid), np.inf)
        for p in levels:
            after = np.array([step(room, slab, p, i) for room, slab in grid])
            best = np.minimum(best, stage(after[:, 0], p, i) + to_go[i + 1](after))
        to_go[i] = RegularGridInterpolator((rooms, slabs), best.reshape(len(rooms), len(slabs)),
                                           bounds_error=False, fill_value=None)

    def rollout(policy):
        room, slab, cost, energy = state.room_temperature, state.slab_temperature, 0.0, 0.0
        for i in range(n):
            p = policy(room, slab, i)
            room, slab = step(room, slab, p, i)
            cost += float(stage(room, p, i))
            energy += p * dt_h
        return round(cost + terminal(np.array([room]), np.array([slab]), np.array([room]), np.array([room])), 3), round(energy, 2)

    def greedy(room, slab, i):
        return min(levels, key=lambda p: float(stage(step(room, slab, p, i)[0], p, i))
                   + float(to_go[i + 1]([step(room, slab, p, i)])[0]))

    dp_cost, dp_kwh = rollout(greedy)
    plan_cost, plan_kwh = rollout(lambda room, slab, i: float(res.power_schedule[i]))
    return {"dp_cost": dp_cost, "dp_kwh": dp_kwh, "plan_cost": plan_cost, "plan_kwh": plan_kwh,
            "gap": round((plan_cost - dp_cost) / max(dp_cost, 1e-9), 4)}


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--one":
        print(json.dumps(run(args[1], dp=len(args) > 2)), flush=True)
        sys.exit(0)
    dp = "--dp" in args
    names = [a for a in args if a != "--dp"] or list(ARMS)
    procs = [
        (name, subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--one", name, *(["dp"] if dp and name == "owner_i01" else [])],
            stdout=subprocess.PIPE, text=True))
        for name in names
    ]
    for name, proc in procs:
        out, _ = proc.communicate()
        print("RESULT", out.strip() if proc.returncode == 0 else json.dumps({"arm": name, "rc": proc.returncode}))
