#!/usr/bin/env python3
"""A day and a half in the house itself, planned again every three hours: what the plans of one tree do to hot water, rooms and money against
another's.

  python3 house_loop.py KIND FIRST COUNT OUT.jsonl        in each tree, from its root (it needs dev/audit/harnesses/r13_hot_water_step.py)
  python3 house_loop.py --against BASE.jsonl HEAD.jsonl   the comparison

KIND mixed: one tank whose charge also warms the heating's half (a uniform combi store, 0.7 of a charge below).
KIND others: a tank of its own, a layered combi, a tank in a tank, no hot water, in turn.
KIND often: one zone; a tank of its own, a layered combi and a mixed one in turn, for LOOP_EVERY=2 LOOP_HOURS=24: a plan made anew every half hour
must not put its charges off or break them up.
LOOP_NUDGE=0.01 starts the rooms and the buffer that much warmer: one tree against itself so nudged is the null of every figure below.
The house is the plan's own model with other taps than planned (each hour's draw times a random factor of mean 1, the same in both trees), and
its pump starts a charge only on a tank under its start temperature where the house has such a pump. A disinfection cycle falls due on the way.
"""
import json
import os
import random
import sys
import time
from dataclasses import replace
from datetime import timedelta
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses"]
import numpy as np  # noqa: E402

DT, DAY, EVERY, HOURS = 0.25, 96, int(os.environ.get("LOOP_EVERY", 12)), int(os.environ.get("LOOP_HOURS", 36))


def drawn(kind, k):
    """House ``k`` of a kind."""
    import r13_hot_water_step as hs
    rng = random.Random(f"{kind}{k}")
    pick = rng.choice
    store = "uniform" if kind == "mixed" else ("own", "layered", "uniform")[k % 3] if kind == "often" else ("own", "layered", "tank_in_tank", "dry")[k % 4]
    h = hs.house("own" if store == "dry" else store, pick((False, True)), pick((200.0, 250.0, 300.0)), pick((0.1, 0.15, 0.22)), pick((3.0, 4.0, 6.0)),
                 pick((None, 55.0, 60.0)), pick((-12.0, -4.0, 4.0)), since_h=pick((140.0, 150.0, 100.0)))
    if store == "dry":
        h["dry"] = True
    if kind == "often":
        h["two"] = False
    h["hyst"] = pick((None, 5.0))
    if kind == "mixed" and pick((False, False, True)):
        h["derate"] = 0.2
    return h, 100 + k


def loop(h, seed):
    import r13_hot_water_step as hs
    from heatpump_optimizer import dhw_planner as dp, dhw_start as ds, dhw_charges as dc
    from heatpump_optimizer.thermal_model import WeatherSeries
    from heatpump_optimizer.zone_physics import WalkTrail
    from profiles import solve_inputs

    opt, state, price, outdoor = hs.built(h, seed)
    nudge = float(os.environ.get("LOOP_NUDGE", 0.0))
    state = replace(state, dhw_start_hysteresis_k=h["hyst"], room_temperature=state.room_temperature + nudge, upper_floor_temperature=state.upper_floor_temperature + nudge,
                    lower_floor_temperature=state.lower_floor_temperature + nudge, buffer_tank_temperature=state.buffer_tank_temperature + nudge)
    p, rng = opt.model.params, np.random.default_rng(seed)
    steps = HOURS * 4
    factor = np.repeat(rng.lognormal(-0.08, 0.4, HOURS), 4)
    days = rng.uniform(0.7, 1.4, 4)
    money = np.concatenate([price * s for s in days])
    target, warm = p.dhw_legionella_temp, p.dhw_store.store_temp_for_tap(p.dhw_min_temp)
    below, real_ship = [None], dp.ship_charges

    def ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
        below[0] = start_below
        return real_ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    tank, rooms, paid, hot_kwh, kwh, ran, cycles, cpu = [], [], 0.0, 0.0, 0.0, [], [], 0.0
    with mock.patch.object(dp, "ship_charges", ship):
        for k in range(0, steps, EVERY):
            now, out = hs.START + timedelta(hours=k * DT), np.roll(outdoor, -(k % DAY))
            state = replace(state, outdoor_temperature=float(out[0]))
            began, below[0] = time.process_time(), None
            res = opt.optimize(inputs=solve_inputs(initial_state=state, prices=money[k:k + DAY], outdoor_temps=out, start_time=now))
            cpu += time.process_time() - began
            space = np.asarray(res.power_schedule, dtype=float)[:EVERY]
            dhw = np.asarray(res.dhw_power_schedule, dtype=float)[:EVERY] if len(res.dhw_power_schedule) else np.zeros(EVERY)
            clock = (k + np.arange(EVERY)) * DT % 24
            draws = opt.model.dhw_draw_rates(clock) * factor[k:k + EVERY]
            for i in range(EVERY):  # the pump starts a charge only on a tank under its start temperature
                plan = dhw[i:i + 1].copy()
                if below[0] is not None and plan[0] > 0 and not state.dhw_charge_under_way and not state.dhw_temperature < below[0][i]:
                    plan[0] = 0.0
                trail = WalkTrail()
                walk = opt.model.simulate_trajectory_with_dhw(
                    state, space[i:i + 1], plan, WeatherSeries(outdoor_temps=out[i:i + 1]), step_hours=clock[i:i + 1], dt_hours=DT,
                    dhw_draw_rates=draws[i:i + 1], trail=trail)
                level = float(np.asarray(walk[4])[-1])
                shown = bool(level >= target - dc.CREDIT_HOLD_MARGIN_K) and not h.get("dry")
                since = 0.0 if shown else state.dhw_hours_since_legionella + DT
                state = replace(trail.states[-1], dhw_hours_since_legionella=since, dhw_charge_under_way=bool(plan[0] > 0), dhw_start_hysteresis_k=h["hyst"])
                tank.append(level)
                cycles.append(shown)
                rooms.append(float(min(np.asarray(walk[2])[-1], np.asarray(walk[3])[-1]) if p.two_zone_enabled else np.asarray(walk[0])[-1]))
                ran.append(float(plan[0]))
                paid += float(money[k + i] * (space[i] + plan[0]) * DT)
                hot_kwh += float(plan[0] * DT)
                kwh += float((space[i] + plan[0]) * DT)
    tank, rooms, ran = np.array(tank), np.array(rooms), np.array(ran)
    hour = (np.arange(steps) + 1) * DT % 24
    inside = ((hour > 6) & (hour <= 8.5)) | ((hour > 17) & (hour <= 22))
    short = np.maximum(warm - tank, 0.0)
    return dict(house=h, seed=seed, short=float(short[inside].sum() * DT), deepest=float(short[inside].max()), short_all=float(short.sum() * DT),
                hottest=float(tank.max()), mean=float(tank.mean()), end=float(tank[-1]), cycle_h=float(np.argmax(cycles) * DT) if any(cycles) else None,
                cycle_steps=int(np.sum(cycles)), cold=float(np.maximum(20.5 - rooms, 0.0).sum() * DT), coldest=float(rooms.min()), paid=paid, hot_kwh=hot_kwh, kwh=kwh,
                starts=int(np.sum((ran[1:] > 0) & ~(ran[:-1] > 0)) + (ran[0] > 0)), buffer_end=float(state.buffer_tank_temperature),
                room_end=float(rooms[-1]), cap=float(p.dhw_store.capacity_kwh_per_c), top=float(p.dhw_hard_max_temp), cpu=cpu)


def compare(base, head):
    old, new = ([json.loads(x) for x in open(f)] for f in (base, head))
    rows = [(a, b) for a, b in zip(old, new) if (a["house"], a["seed"]) == (b["house"], b["seed"])]
    for a, b in rows:
        h = a["house"]
        what = "no hot water" if h.get("dry") else h["store"]
        print(f"{what:13s} two={h['two']!s:5s} {h['litres']:.0f} l loss {h['loss']} pump {h['pump']} outlet {h['outlet']} out {h['out_c']} hyst {h['hyst']} derate {h.get('derate', 0)} due {h['since_h']:.0f} seed {a['seed']}")
        print("    " + "; ".join(f"{k} {a[k]:.2f} -> {b[k]:.2f}" for k in ("short", "deepest", "short_all", "hottest", "mean", "end", "cold", "coldest", "paid", "hot_kwh", "kwh", "starts", "buffer_end", "room_end", "cpu"))
              + f"; cycle at hour {a['cycle_h']} -> {b['cycle_h']}, top allowed {a['top']:.0f}")
    print(f"RESULT houses={len(rows)}")
    for k in ("short", "short_all", "cold", "paid", "hot_kwh", "kwh", "starts", "mean", "end", "cpu"):
        print(f"RESULT {k}: {np.mean([a[k] for a, _ in rows]):.3f} -> {np.mean([b[k] for _, b in rows]):.3f}; worse in {sum(b[k] > a[k] + 0.02 for a, b in rows)}, better in {sum(b[k] < a[k] - 0.02 for a, b in rows)}")
    print(f"RESULT deepest worst {max(a['deepest'] for a, _ in rows):.2f} -> {max(b['deepest'] for _, b in rows):.2f} K; cycle seen {sum(a['cycle_h'] is not None for a, _ in rows)} -> {sum(b['cycle_h'] is not None for _, b in rows)}; "
          f"hottest over what is allowed {max(a['hottest'] - a['top'] for a, _ in rows):.2f} -> {max(b['hottest'] - b['top'] for _, b in rows):.2f} K")


if __name__ == "__main__":
    if sys.argv[1] == "--against":
        compare(*sys.argv[2:4])
    else:
        kind, first, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        with open(path, "w") as out_file:
            for number in range(first, first + count):
                out_file.write(json.dumps(loop(*drawn(kind, number))) + "\n")
                out_file.flush()
