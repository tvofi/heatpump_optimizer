"""A due disinfection cycle lived with the tree's own guard, not by the planner alone.

guarded.py SIDE TREE HOUSES.json OUT.jsonl HOURS ROW...   ROW is a part of a house's name
DUE_IN: hours until the cycle is due at the start (8). CYCLE=off: the same life with no disinfection.

Planned again every half hour, walked a quarter at a time on the tree's own thermal model. The real ``LegionellaGuard`` reads the
store each quarter, opens, credits, gives up and waits for its next try. While a guard says it is ``holding`` (the head's; main's
guard has no such word) the pump makes hot water at the plan's largest hot-water power and gives the rooms nothing of its own; what the
valve takes from the store stays the plan's. READ: hours until credited, tries given up, K*h of hot water short of the need
without a cycle, K*h of rooms under their minimum and over their maximum, kWh, bill.
"""
import asyncio
import dataclasses
import json
import os
import sys
from datetime import timedelta, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
side, tree, houses, out, hours, *rows = sys.argv[1:]
DUE_IN, OFF = float(os.environ.get("DUE_IN", "8")), os.environ.get("CYCLE") == "off"
tree, houses, out = (os.path.abspath(p) for p in (tree, houses, out))
src = open(HERE + "/cycle.py").read()
src = src[:src.index("    from datetime import timedelta\n    with open(out")]
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}")
sys.argv = ["cycle.py", "run", tree, houses, "/dev/null", "0/1"]
G = {"__name__": "__main__", "__file__": HERE + "/cycle.py"}
exec(compile(src, "cycle.py", "exec"), G)
problem, plan, delivered, O, START, ENDS = (G[k] for k in ("problem", "solve", "delivered", "O", "START", "ENDS"))
from harness import FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer.disinfection import DisinfectionSwitch  # noqa: E402
from heatpump_optimizer.legionella import LegionellaGuard  # noqa: E402

RESULTS = []
_optimize = O.HeatPumpOptimizer.optimize


def optimize(self, *a, **k):
    RESULTS.append(_optimize(self, *a, **k))
    return RESULTS[-1]


O.HeatPumpOptimizer.optimize = optimize
KEYS = ("room", "slab", "upper", "lower", "dhw")


def the_walk(d):
    """The walk that gives the plan's own first half hour; a combi walk starts its hot water a little off the store's, so the start is not compared."""
    best = (9e9, None, None)
    for name, model, call, got in reversed(G["WALKS"]):
        if name == "simulate_trajectory_with_dhw" and got[4] is not None:
            miss = max(abs(float(got[i][j]) - d[k][j]) for i, k in enumerate(KEYS) if d.get(k) and got[i] is not None for j in (1, 2))
            best = min(best, (miss, model, call), key=lambda b: b[0])
            if miss < 1e-5:
                return best
    raise LookupError(f"nearest walk is {best[0]:.4g} off")


def live(name, w):
    if OFF:
        w = {**w, "config": {**w["config"], "dhw_legionella_enabled": False}}
    params, cfg, state, px, *series = problem("extra", w)
    none = {**w, "config": {**w["config"], "dhw_legionella_enabled": False}, "add": {"hours": 20.0}}
    base = plan("extra", none, 0, problem("extra", none), START)
    hot_full, action, t0 = 0.0, {"dhw_reason": "idle"}, START.replace(tzinfo=START.tzinfo or timezone.utc)
    guard = LegionellaGuard(FakeHass(), "guarded", lambda: params, {**w["config"], "dhw_temp_entity": "sensor.tank"}, action=lambda: action,
                            disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None), dhw_blocked=lambda: False)

    async def no_save():
        return None

    guard.async_save = no_save
    guard.last_cycle = began = t0 - timedelta(hours=168 - DUE_IN)
    credited = first = opened = None
    tries, last_try, held_q, bill, kwh = 0, None, 0, 0.0, 0.0
    store, short, cold, warm = [round(float(state.dhw_temperature), 2)], 0.0, 0.0, 0.0
    for q in range(int(float(hours) * 4)):
        dt_util.freeze(t0 + timedelta(minutes=15 * q))
        if q % 2 == 0:
            RESULTS.clear()
            now = {"dhw_hours_since_legionella": guard.hours_since()}
            if hasattr(state, "dhw_cycle_running"):
                now["dhw_cycle_running"] = bool(guard.holding and not guard.stalled)
            state = dataclasses.replace(state, **now)
            turn = lambda x: np.roll(x, -q)
            d = plan("extra", w, 0, (params, cfg, state, turn(px), *map(turn, series)), START + timedelta(minutes=15 * q))
            if d["status"].startswith("failed"):
                raise RuntimeError(d["status"])
            d = delivered(d, 2)
            _, model, call = the_walk(d)
            hot, reasons = np.array(call["dhw_power_schedule"], dtype=float), list(RESULTS[-1].dhw_reasons or ["idle"])
            hot_full = max(hot_full, float(params.dhw_max_electrical_power) if hasattr(params, "dhw_max_electrical_power") else max(d["hot"]))
        k = q % 2
        action["dhw_reason"] = reasons[k]
        asyncio.run(guard.async_observe(store[-1], None))
        asyncio.run(guard.follower.async_follow())
        if guard.last_cycle != began:
            credited, began = (q / 4 if credited is None else credited), guard.last_cycle
        if guard.attempt is not None and guard.attempt != last_try:
            tries, last_try = tries + 1, guard.attempt
        opened = q / 4 if opened is None and guard.boost_active else opened
        held = bool(getattr(guard, "holding", False))
        space = float(d["space"][k])
        if held:
            hot[k], space, held_q = hot_full, 0.0, held_q + 1
            first = q / 4 if first is None else first
        got = model.simulate_trajectory_with_dhw(**{**call, "dhw_power_schedule": hot})
        kwh += (space + float(hot[k])) / 4
        bill += (space + float(hot[k])) / 4 * float(px[q % len(px)])
        store.append(round(float(got[4][k + 1]), 2))
        air = [float(got[i][k + 1]) for i in (2, 3) if got[i] is not None and d.get("upper")] or [float(got[0][k + 1])]
        short += max(float(base["need"][q % len(base["need"])]) - store[-1], 0.0) / 4
        cold += max(float(np.asarray(base["floor"]).reshape(-1)[q % np.asarray(base["floor"]).size]) - min(air), 0.0) / 4
        warm += max(max(air) - float(np.max(base["max"])), 0.0) / 4
        if k:
            state = dataclasses.replace(state, **{ENDS[key]: float(got[i][2]) for i, key in enumerate(KEYS) if d.get(key) and got[i] is not None},
                                        **{ENDS[key]: d[key][2] for key in ("buffer", "wood") if d.get(key)}, outdoor_temperature=float(turn(series[0])[2]))
    return {"credited_h": credited, "tries_given_up": tries, "started_h": opened, "held_from_h": first, "held_h": held_q / 4, "top": max(store), "water_short": round(short, 2),
            "cold": round(cold, 2), "warm": round(warm, 2), "kwh": round(kwh, 1), "bill": round(bill, 2), "store": store[::4]}


HOUSES = [(n, w) for _k, n, w in json.load(open(houses)) if any(r in n for r in rows)]
with open(out, "a") as f:
    for name, w in HOUSES:
        try:
            got = live(name, w)
        except Exception as err:  # noqa: BLE001 -- a house that fails is a row
            got = {"error": f"{type(err).__name__}: {err}"[:300]}
        print(json.dumps({"side": side, "due_in": DUE_IN, "cycle": "off" if OFF else "on", "row": name, **got}), file=f, flush=True)
        print(side, name, got, flush=True)
