"""A due disinfection cycle lived with the tree's own guard, not by the planner alone.

    python3 dev/audit/harnesses/disinfection_guarded.py [--tree <path>] [--jobs N] [--seed S] [--lives "DUE_IN CYCLE HOURS ROW;..."]

DUE_IN: hours until the cycle is due at the start. CYCLE off: the same life with no disinfection. ROW: a part of a house's name after
its #, in disinfection_guarded_houses.json. Planned again every half hour, walked a quarter at a time on the tree's own thermal model.
The real ``LegionellaGuard`` reads the store each quarter, before any plan of that quarter, and opens, credits, gives up and waits for
its next try. While it says it is ``holding`` (a tree whose guard has no such word never does) the pump makes hot water at the plan's
largest hot-water power and gives the rooms nothing of its own, billed only for what the store takes (less the outlet cap
and any refusal); what the valve takes from the store stays the plan's.
Metric per life: hours until credited, tries given up, hours until the boost opened and until it was held, hours held, the store's
peak, K*h of hot water short of the need without a cycle, K*h of rooms under their minimum and over their maximum, kWh, bill, the heat
the stores, floors and rooms gained over the life (left, kWh), and even: the bill less that heat, priced by what the pump would pay to make it
again (the life's mean price, the hot-water COP at the house's mean outdoor temperature and the store's last one).
--tree runs another checkout's production code. --seed S other than 0 moves each price by up to one part in a million: the same life by any
meaning of its rows, so what differs is the noise. The table ends COMPLETE when every life is in.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import asyncio
import dataclasses
import json
import multiprocessing
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta, timezone
from pathlib import Path

from disinfection_cycle import enter, guard_for, repo_root

HOUSES = Path(__file__).with_name("disinfection_guarded_houses.json")
LIVES = ("8 on 48 cold;28 on 60 cold;28 on 60 413;8 on 48 853;8 on 48 413;8 on 48 165;8 on 48 301;8 on 48 53;"
         "8 off 48 413;8 off 48 301")


def heat_held(params, state):
    """kWh in the house's masses and stores above 0 degrees; a combi store is counted once."""
    rooms = ((params.upper_floor_thermal_mass * state.upper_floor_temperature + params.lower_floor_thermal_mass * state.lower_floor_temperature)
             if params.two_zone_enabled else params.room_thermal_mass * state.room_temperature)
    held = rooms + params.slab_thermal_mass * state.slab_temperature + params.dhw_store.capacity_kwh_per_c * state.dhw_temperature
    return held if getattr(params, "combi_tank_active", False) else held + params.buffer_tank_thermal_mass * state.buffer_tank_temperature


def live(w, due_in, off, hours, seed=0, max_outlet=None, free=False):
    import numpy as np
    from homeassistant.util import dt as dt_util
    from disinfection_solve import ENDS, KEYS, START, delivered, problem, solve, the_walk

    extra_cfg = {}
    if off:
        extra_cfg["dhw_legionella_enabled"] = False
    if max_outlet is not None:
        extra_cfg["heat_pump_max_outlet_temp"] = float(max_outlet)
    if free:
        extra_cfg["dhw_free_disinfection_enabled"] = True
    if extra_cfg:
        w = {**w, "config": {**w["config"], **extra_cfg}}
    params, cfg, state, px, *series = problem(w)
    if seed:
        px = px * (1 + 1e-6 * np.random.default_rng(seed).uniform(-1, 1, len(px)))
    none = {**w, "config": {**w["config"], "dhw_legionella_enabled": False}, "add": {"hours": 20.0}}
    base = solve(*problem(none), START)
    held0 = heat_held(params, state)
    hot_full, action, t0 = 0.0, {"dhw_reason": "idle"}, START.replace(tzinfo=timezone.utc)
    planned_at, planned_tank = None, []
    guard = guard_for(params, w["config"], action, lambda: planned_at, lambda: planned_tank)
    guard.last_cycle = began = t0 - timedelta(hours=168 - due_in)
    credited = first = opened = None
    tries, last_try, held_q, bill, kwh = 0, None, 0, 0.0, 0.0
    store, short, cold, warm = [round(float(state.dhw_temperature), 2)], 0.0, 0.0, 0.0
    room_log = [float(state.room_temperature)]
    upper_log = [float(state.upper_floor_temperature if state.upper_floor_temperature is not None else state.room_temperature)]
    lower_log = [float(state.lower_floor_temperature if state.lower_floor_temperature is not None else state.room_temperature)]
    floor_log, target_log, ceil_log, need_log, px_log = [], [], [], [], []
    for q in range(int(hours * 4)):
        dt_util.freeze(t0 + timedelta(minutes=15 * q))
        asyncio.run(guard.async_observe(store[-1], None))  # before the plan, as the coordinator reads: a credit is in it
        if q % 2 == 0:
            now = {"dhw_hours_since_legionella": guard.hours_since()}
            state = dataclasses.replace(state, **now)
            turn = lambda x: np.roll(x, -q)
            planned_at = t0 + timedelta(minutes=15 * q)
            d = solve(params, cfg, state, turn(px), *map(turn, series), START + timedelta(minutes=15 * q))
            if d["status"].startswith("failed"):
                raise RuntimeError(d["status"])
            d = delivered(d, 2)
            planned_tank = d["dhw"]
            model, call = the_walk(d)
            hot, reasons = np.array(call["dhw_power_schedule"], dtype=float), d["reasons"]
            hot_full = max(hot_full, float(params.dhw_max_electrical_power) if hasattr(params, "dhw_max_electrical_power") else max(d["hot"]))
        k = q % 2
        action["dhw_reason"] = reasons[k]
        asyncio.run(guard.follower.async_follow())
        if guard.last_cycle != began:
            credited, began = (q / 4 if credited is None else credited), guard.last_cycle
        if guard.attempt is not None and guard.attempt != last_try:
            tries, last_try = tries + 1, guard.attempt
        opened = q / 4 if opened is None and guard.boost_active else opened
        held = bool(getattr(guard, "holding", False))
        space = float(d["space"][k])
        sp = np.array(call["space_power_schedule"], dtype=float)
        if held:
            hot[k], sp[k], space, held_q = hot_full, 0.0, 0.0, held_q + 1
            first = q / 4 if first is None else first
        from heatpump_optimizer import thermal_model as TM
        step_refused = []
        real_step = TM.store_step
        real_flux = TM._combi_flux_beside
        real_dhw = model.simulate_dhw_step
        def _spy_step(store, temp, heat_in_kw, draw_nominal_kw, ambient_temp, dt_hours):
            res = real_step(store, temp, heat_in_kw, draw_nominal_kw, ambient_temp, dt_hours)
            if step_refused:
                step_refused[-1] = float(res[1])
            return res
        def _spy_flux(*a, **kw):
            step_refused.append(0.0)
            return real_flux(*a, **kw)
        def _spy_dhw(*a, **kw):
            step_refused.append(0.0)
            return real_dhw(*a, **kw)
        TM.store_step = _spy_step
        TM._combi_flux_beside = _spy_flux
        model.simulate_dhw_step = _spy_dhw
        try:
            got = model.simulate_trajectory_with_dhw(**{**call, "space_power_schedule": sp, "dhw_power_schedule": hot})
        finally:
            TM.store_step = real_step
            TM._combi_flux_beside = real_flux
            model.simulate_dhw_step = real_dhw
        hot_used = float(hot[k])
        if held and hot_used > 0.0:
            w = call["weather"]
            dt_h = float(call.get("dt_hours", 0.25))
            temp_k = float(got[4][k])
            hum_k = TM.step_humidity(w.humidity, k)
            level_k = hot_used if w.dhw_alone else float(sp[k]) + hot_used
            offer_kw = TM.dhw_charge_kw(model, temp_k, hot_used, float(w.outdoor_temps[k]), hum_k, level_k)
            cap_kw = TM.outlet_bounded_kw(model.params, model.params.dhw_store, offer_kw, temp_k, dt_h)
            refused_kw = step_refused[k] if k < len(step_refused) else 0.0
            taken_kw = max(0.0, cap_kw - refused_kw)
            hot_used = hot_used * taken_kw / offer_kw if offer_kw > 0.0 else 0.0
        kwh += (space + hot_used) / 4
        bill += (space + hot_used) / 4 * float(px[q % len(px)])
        store.append(round(float(got[4][k + 1]), 2))
        room_log.append(float(got[0][k + 1]))
        if d.get("upper") and got[2] is not None and got[3] is not None:
            upper_log.append(float(got[2][k + 1]))
            lower_log.append(float(got[3][k + 1]))
        else:
            upper_log.append(float(got[0][k + 1]))
            lower_log.append(float(got[0][k + 1]))
        floor_log.append(float(base["floor"][q % len(base["floor"])]))
        target_log.append(float(base["target"][q % len(base["target"])]))
        ceil_log.append(float(base["ceil"][q % len(base["ceil"])]))
        need_log.append(float(base["need"][q % len(base["need"])]))
        px_log.append(float(px[q % len(px)]))
        air = [float(got[i][k + 1]) for i in (2, 3) if got[i] is not None and d.get("upper")] or [float(got[0][k + 1])]
        short += max(float(base["need"][q % len(base["need"])]) - store[-1], 0.0) / 4
        cold += max(float(base["floor"][q % len(base["floor"])]) - min(air), 0.0) / 4
        warm += max(max(air) - float(base["max"]), 0.0) / 4
        if k:
            state = dataclasses.replace(state, **{ENDS[key]: float(got[i][2]) for i, key in enumerate(KEYS) if d.get(key) and got[i] is not None},
                                        **{ENDS[key]: d[key][2] for key in ("buffer", "wood") if d.get(key)}, outdoor_temperature=float(turn(series[0])[2]))
    from heatpump_optimizer import optimizer as O
    from heatpump_optimizer.dhw_planner import hot_water_breach_cost
    from heatpump_optimizer.thermal_model import ThermalModel
    model_end = ThermalModel(params)
    left = heat_held(params, state) - held0
    px_arr = np.asarray(px_log, dtype=float)
    even = bill - left / model_end.compute_cop_dhw(float(np.mean(series[0])), store[-1]) * float(np.mean(px_arr))
    floor_arr, target_arr, ceil_arr = np.asarray(floor_log), np.asarray(target_log), np.asarray(ceil_log)
    band_arr = np.maximum(target_arr - floor_arr, 1.0)
    opt_end = O.HeatPumpOptimizer(model_end, cfg)
    penalty, pull = opt_end._comfort_terms(
        np.asarray(room_log), np.asarray(upper_log), np.asarray(lower_log),
        target_arr, floor_arr, ceil_arr, band_arr)
    dhw_breach = hot_water_breach_cost(np.asarray(need_log), np.asarray(store), px_arr) * cfg.price_weight
    score = cfg.price_weight * even + penalty + pull + dhw_breach
    return {"credited_h": credited, "tries_given_up": tries, "started_h": opened, "held_from_h": first, "held_h": held_q / 4, "top": max(store), "water_short": round(short, 2),
            "cold": round(cold, 2), "warm": round(warm, 2), "kwh": round(kwh, 1), "bill": round(bill, 2),
            "left": round(left, 2), "even": round(even, 2), "comfort_cost": round(penalty + pull, 2),
            "dhw_breach": round(dhw_breach, 2), "score": round(score, 2)}


def one(life, seed=0, max_outlet=None, free=False):
    warnings.simplefilter("ignore")
    due_in, cycle, hours, row = life.split()
    head = {"row": row, "due_in": float(due_in), "cycle": cycle, **({"max_outlet": max_outlet} if max_outlet is not None else {}), **({"free": True} if free else {})}
    try:
        (w,) = [w for name, w in json.loads(HOUSES.read_text()) if f"#{row} " in name]
        return {**head, **live(w, float(due_in), cycle == "off", float(hours), seed, max_outlet, free)}
    except Exception as err:  # noqa: BLE001 -- a house that fails is a row
        return {**head, "error": f"{type(err).__name__}: {err}"[:300]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=repo_root(__file__))
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lives", default=LIVES)
    ap.add_argument("--max-outlet", type=float, default=None)
    ap.add_argument("--free", action="store_true")
    args = ap.parse_args()
    lives = [x for x in args.lives.split(";") if x.strip()]
    bad = 0
    with ProcessPoolExecutor(args.jobs, mp_context=multiprocessing.get_context("spawn"), initializer=enter,
                             initargs=(args.tree.resolve(),), max_tasks_per_child=1) as pool:
        for got in pool.map(one, lives, [args.seed] * len(lives), [args.max_outlet] * len(lives), [args.free] * len(lives)):
            bad += "error" in got
            print(json.dumps(got), flush=True)
    print(f"{len(lives)} lives, {bad} failed:", "NOT WHOLE" if bad else "COMPLETE")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
