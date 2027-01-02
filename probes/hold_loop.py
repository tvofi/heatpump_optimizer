#!/usr/bin/env python3
"""What the house gets from `hold_to_the_hour` asking the start condition of the missed hour alone: a day in the house, planned every half hour, as the
tree stands and with every charge of the new plan asked (the rule `settle` has in `_Yardstick.may_replace`).

  PYTHONPATH=tests:tests/hastub python3 hold_loop.py [CASE ...]      CASE 0, 1 of hold_case.py; from the root of a tree with the group's harness

`short` is K h under the warmth a tap needs, inside 06-08:30 and 17-22; the pump starts a charge only on a tank under its start temperature.
"""
import os
import sys
import time
from dataclasses import replace
from datetime import timedelta
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import hold_case  # noqa: E402
import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, dhw_start as ds  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402
from heatpump_optimizer.zone_physics import WalkTrail  # noqa: E402
from profiles import solve_inputs  # noqa: E402

DT, DAY, EVERY = 0.25, 96, 2
HOLD, SHIP = dc.hold_to_the_hour, dp.ship_charges


def day(job, strict):
    h, seed, hyst, running, tank, cost = job
    opt, state, price, outdoor = hs.built(h, seed)
    if cost:
        opt.config = replace(opt.config, cycling_cost=cost, clamp_planned_levels=h["limited"])
    state = replace(state, dhw_start_hysteresis_k=hyst, dhw_charge_under_way=running, dhw_temperature=tank)
    money = np.concatenate([price, price, price])
    seen = {"below": None, "stopped": 0}

    def ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
        seen["below"] = start_below

        def hold(p0, walk, need, ceiling, lowest, least, may_charge, clamp, highest, off=None):
            idle = lambda p, t: (p > 0.0) & ~ds.startable_steps(p, t, start_below, charge_running)  # noqa: E731
            was = idle(p0, walk(p0))

            def asked(trial, temps, hour):
                whole = not np.any(idle(trial, temps) & ~was)
                seen["stopped"] += bool(may_charge(trial, temps, hour)) and not whole
                return may_charge(trial, temps, hour) and (whole or not strict)
            return HOLD(p0, walk, need, ceiling, lowest, least, asked, clamp, highest, off)
        with mock.patch.object(dc, "hold_to_the_hour", hold):
            return SHIP(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    p = opt.model.params
    warm, tanks, paid, hot, starts, skipped = p.dhw_store.store_temp_for_tap(p.dhw_min_temp), [], 0.0, 0.0, 0, 0
    with mock.patch.object(dp, "ship_charges", ship):
        for k in range(0, DAY, EVERY):
            out = np.roll(outdoor, -k)
            state = replace(state, outdoor_temperature=float(out[0]))
            res = opt.optimize(inputs=solve_inputs(initial_state=state, prices=money[k:k + DAY], outdoor_temps=out, start_time=hs.START + timedelta(hours=k * DT)))
            space, dhw = np.asarray(res.power_schedule, dtype=float), np.asarray(res.dhw_power_schedule, dtype=float)
            clock = (k + np.arange(EVERY)) * DT % 24
            draws = opt.model.dhw_draw_rates(clock)
            for i in range(EVERY):
                plan = dhw[i:i + 1].copy()
                if seen["below"] is not None and plan[0] > 0 and not state.dhw_charge_under_way and not state.dhw_temperature < np.broadcast_to(seen["below"], (DAY,))[i]:
                    plan[0], skipped = 0.0, skipped + 1
                trail, was = WalkTrail(), state.dhw_charge_under_way
                walk = opt.model.simulate_trajectory_with_dhw(
                    state, space[i:i + 1], plan, WeatherSeries(outdoor_temps=out[i:i + 1]), step_hours=clock[i:i + 1], dt_hours=DT, dhw_draw_rates=draws[i:i + 1], trail=trail)
                level = float(np.asarray(walk[4])[-1])
                shown = level >= p.dhw_legionella_temp - 0.5
                state = replace(trail.states[-1], dhw_hours_since_legionella=0.0 if shown else state.dhw_hours_since_legionella + DT,
                                dhw_charge_under_way=bool(plan[0] > 0), dhw_start_hysteresis_k=hyst)
                starts += bool(plan[0] > 0) and not was
                tanks.append(level)
                paid += float(money[k + i] * (space[i] + plan[0]) * DT)
                hot += float(plan[0]) * DT
    hour, tanks = (np.arange(DAY) + 1) * DT % 24, np.array(tanks)
    inside = ((hour > 6) & (hour <= 8.5)) | ((hour > 17) & (hour <= 22))
    short = np.maximum(warm - tanks, 0.0)
    return dict(short=float(short[inside].sum() * DT), deepest=float(short[inside].max()), least=float(tanks[inside].min()), paid=paid, hot_kwh=hot, starts=starts, not_started=skipped,
                plans_it_stops=seen["stopped"])


def main():
    for n in map(int, sys.argv[1:] or ("0", "1")):
        job = hold_case.CASES[n]
        began = time.time()
        a, b = day(job, False), day(job, True)
        print(f"case {n} {job}: as it stands -> every charge asked ({time.time() - began:.0f} s)")
        print("   " + "; ".join(f"{k} {a[k]:.2f} -> {b[k]:.2f}" for k in a), flush=True)


if __name__ == "__main__":
    main()
