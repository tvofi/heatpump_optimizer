#!/usr/bin/env python3
"""R13-HOT-WATER-STEP: hot water missed and money paid, one tree against another, over kinds of house.

Each tree plans the same houses and writes its plans; the second command then reads both files in one tree.

Commands:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_hot_water_step.py --set own --out OUT.json   (in each tree)
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_hot_water_step.py --against BASE.json --out OUT.json   (in the head)

Sets: own (68 houses with a tank of their own), stores (54 layered, tank-in-tank and uniform stores, outlet limit none, 45, 55 C),
derate (24 houses on a pump that loses efficiency near full power), coil (12 two-zone houses whose refill water runs through the
wood tank), due (32 houses, a disinfection cycle due), starts (48 houses where a start costs 1), hysteresis (96 houses whose pump starts a charge only on a tank
2, 4 or 8 K under its target), dry (12 houses without hot water: the null).

RESULT thread_factor= the most CPU of a plan's process over its main thread: above 1 where the solver runs starts side by side.
RESULT misses_more=   plans whose tank ends further under what the plan owes, by over 0.02 K h, walked by the tree that compares. 0 wanted.
RESULT worst_step_k=  the most any one step ends further under its need, K.
RESULT worse_scored=  plans the solve's own objective, hot-water shortfall included, puts over 0.05 dearer on the comparing tree.
Null control: --against the same file reads 0 in every figure; the set dry reads the same bits on both trees.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime
from unittest import mock

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub"]

import numpy as np  # noqa: E402

DT, N, START = 0.25, 96, datetime(2026, 1, 15)
STORES = {
    "own": {},
    "layered": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.0, combi_read_lower_probe=True),
    "tank_in_tank": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.0, combi_read_lower_probe=False),
    "uniform": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7, combi_read_lower_probe=False),
}


def house(store="own", two=False, litres=250.0, loss=0.15, pump=3.0, outlet=None, out_c=-12.0, **more):
    return dict(store=store, two=two, litres=litres, loss=loss, pump=pump, outlet=outlet, out_c=out_c, **more)


def houses(name):
    """The houses of one set, each a dict of what :func:`built` reads."""
    zones, product = (False, True), itertools.product
    if name == "own":
        rows = [house("own", two, litres, loss, pump, outlet, out_c) for two, litres, loss, pump, outlet, out_c in product(
            zones, (150.0, 250.0), (0.12, 0.22), (2.0, 4.0), (None, 55.0), (-12.0, 4.0))]
        return rows + [house("own", two, litres, 0.15, 3.0, outlet, out_c) for two in zones for litres, outlet, out_c in (
            (200.0, None, 18.0), (300.0, 60.0, -2.0))]
    if name == "stores":
        return [house(store, two, outlet=outlet, out_c=out_c) for store, two, outlet, out_c in product(
            ("layered", "tank_in_tank", "uniform"), zones, (None, 45.0, 55.0), (-12.0, 0.0, 12.0))]
    if name == "derate":
        return [house(store, two, loss=loss, out_c=out_c, derate=0.3) for store, two, loss, out_c in product(
            ("own", "layered", "uniform"), zones, (0.1, 0.18), (-8.0, 4.0))]
    if name == "coil":
        return [house("own", True, wood_c=wood_c, out_c=out_c, outlet=outlet) for wood_c, out_c, outlet in product(
            (30.0, 45.0, 65.0), (-12.0, 4.0), (None, 55.0))]
    if name == "due":
        return [house(store, two, loss=loss, pump=pump, since_h=200.0) for store, two, loss, pump in product(STORES, zones, (0.15, 0.25), (2.5, 4.0))]
    if name == "starts":
        return [house(store, two, out_c=out_c, start_cost=1.0, limited=limited) for store, two, out_c, limited in product(
            STORES, zones, (-12.0, 0.0, 12.0), zones)]
    if name == "hysteresis":
        return [house(store, two, litres, pump=pump, out_c=out_c, hyst=hyst) for store, two, litres, pump, out_c, hyst in product(
            STORES, zones, (150.0, 250.0), (3.0,), (-2.0, 4.0), (2.0, 4.0, 8.0))]
    if name == "dry":
        return [house("own", two, out_c=out_c, loss=loss, dry=True) for two, out_c, loss in product(zones, (-12.0, 0.0, 12.0), (0.12, 0.22))]
    raise SystemExit(f"no set {name!r}")


def built(h, seed):
    """The optimizer, the state and the two series of house ``h`` under price seed ``seed``."""
    import tests.golden as golden
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel

    made = golden.make(**golden.SCENARIOS["valve_storage"])
    coil = dict(wood_tank_configured=True, wood_tank_volume=500.0, dhw_wood_coil_enabled=True) if "wood_c" in h else {}
    params = replace(made["optimizer"].model.params, **dict(
        dhw_enabled=not h.get("dry"), mixing_valve_mode="manual", two_zone_enabled=h["two"], dhw_tank_volume=h["litres"], buffer_tank_volume=250.0,
        heat_loss_coefficient=h["loss"], upper_floor_heat_loss=h["loss"] / 2, lower_floor_heat_loss=h["loss"] / 2, max_electrical_power=h["pump"],
        min_electrical_power=0.6, pump_max_outlet_c=h["outlet"], buffer_max_temp=60.0, cop_flow_carnot=True, charge_offset_dhw_k=5.0,
        dhw_cooling_rate=0.15, buffer_cooling_rate=0.1, dhw_setpoint=50.0, dhw_min_temp=42.0, cop_partload_derate=h.get("derate", 0.0),
        **coil, **STORES[h["store"]]))
    config = replace(made["optimizer"].config, **(dict(
        cycling_cost=h["start_cost"], clamp_planned_levels=h["limited"]) if "start_cost" in h else {}))
    hours, rng = np.arange(N) * DT, np.random.default_rng(seed)
    base = 1.2 + 0.7 * np.sin((hours - 9.0) * np.pi / 12.0) + 0.6 * np.exp(-((hours % 24 - 17.5) / 1.5) ** 2)
    price = np.repeat(np.maximum(base[::4] * rng.uniform(0.5, 1.6, len(base[::4])), 0.05), 4)[:N]
    outdoor = h["out_c"] + 2.5 * np.sin((hours - 9.0) * np.pi / 12.0)
    state = replace(made["state"], room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                    buffer_tank_temperature=38.0, outdoor_temperature=float(outdoor[0]), solar_radiation=0.0,
                    wood_tank_temperature=h.get("wood_c", made["state"].wood_tank_temperature), dhw_hours_since_legionella=h.get("since_h", 24.0), dhw_start_hysteresis_k=h.get("hyst"))
    return HeatPumpOptimizer(ThermalModel(params), config), state, price, outdoor


def solved(h, seed):
    """House ``h``'s plan, and how this tree scores any plan of it: the last ranking's own objective and requirement."""
    from heatpump_optimizer import optimizer as om
    from profiles import solve_inputs

    opt, state, price, outdoor = built(h, seed)
    real, calls = om._played_plan, []
    with mock.patch.object(om, "_played_plan", lambda *a, **k: calls.append(a) or real(*a, **k)):
        began = time.process_time()
        res = opt.optimize(inputs=solve_inputs(initial_state=state, prices=price, outdoor_temps=outdoor, start_time=START))
        cpu = time.process_time() - began
    if h.get("wood_c") is not None and not opt.model.params.dhw_coil_active:
        raise SystemExit("VOID: the coil houses have no coil")

    def score(space, dhw):
        if not calls:
            return 0.0
        args, plan = calls[-1][:5], calls[-1][5]
        got = real(*args, replace(plan, space=np.asarray(space), dhw=np.asarray(dhw)), np.asarray(space))
        return float(got[0].total) + float(got[1])

    return opt, state, price, outdoor, res, cpu, score


def row(job):
    h, seed = job
    spent = time.process_time(), time.thread_time()
    *_, res, cpu, _score = solved(h, seed)
    factor = (time.process_time() - spent[0]) / max(time.thread_time() - spent[1], 1e-9)
    space = np.asarray(res.power_schedule, dtype=float)
    dhw = np.asarray(res.dhw_power_schedule if len(res.dhw_power_schedule) else np.zeros(N), dtype=float)
    return dict(house=h, seed=seed, cpu=cpu, factor=factor, status=res.status, space=space.tolist(), dhw=dhw.tolist())


def judged(job):
    """Both plans of one house, walked and scored by this tree on one requirement."""
    from heatpump_optimizer.thermal_model import WeatherSeries

    old, new = job
    opt, state, price, outdoor, res, _cpu, score = solved(old["house"], old["seed"])
    params, out = opt.model.params, []
    for plan in (old, new):
        space, dhw = np.asarray(plan["space"]), np.asarray(plan["dhw"])
        walk = opt.model.simulate_trajectory_with_dhw(state, space, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=np.arange(N) * DT % 24, dt_hours=DT)
        need = np.zeros(N) if res._dhw_requirement is None else np.asarray(res._dhw_requirement, dtype=float)
        short = np.maximum(need - np.asarray(walk[4])[1:] - 0.05, 0.0)
        rooms = np.minimum(walk[2], walk[3])[1:] if params.two_zone_enabled else np.asarray(walk[0])[1:]
        out.append((short, float(np.maximum(20.5 - rooms, 0.0).sum() * DT), float(np.sum(price * (space + dhw)) * DT), score(space, dhw)))
    (s0, c0, k0, o0), (s1, c1, k1, o1) = out
    return dict(house=old["house"], seed=old["seed"], miss=float((s1 - s0).sum() * DT), base_miss=float(s0.sum() * DT), step_k=float(np.max(s1 - s0)),
                cold=c1 - c0, sek=k1 - k0, score=o1 - o0, cpu=new["cpu"] - old["cpu"], base_cpu=old["cpu"], same=old["space"] == new["space"] and old["dhw"] == new["dhw"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="stores")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--every", type=int, default=1, help="every n-th house only")
    ap.add_argument("--out", required=True)
    ap.add_argument("--against")
    a = ap.parse_args()
    with ProcessPoolExecutor(a.jobs) as pool:
        if a.against is None:
            jobs = [(h, seed) for h in houses(a.set)[:: a.every] for seed in range(a.seeds)]
            rows = list(pool.map(row, jobs))
            with open(a.out, "w") as handle:
                json.dump(rows, handle)
            print(f"RESULT plans={len(rows)}")
            print(f"RESULT thread_factor={max(r['factor'] for r in rows):.3f}")
            return
        with open(a.against) as old, open(a.out) as new:
            pairs = list(zip(json.load(old), json.load(new), strict=True))
        if any((p["house"], p["seed"]) != (q["house"], q["seed"]) for p, q in pairs):
            raise SystemExit("VOID: the two files hold different houses")
        got = list(pool.map(judged, pairs))
    more = sorted((r for r in got if r["miss"] > 0.02), key=lambda r: -r["miss"])
    dear = sorted((r for r in got if r["score"] > 0.05), key=lambda r: -r["score"])
    print(f"RESULT plans={len(got)}")
    print(f"RESULT same_bits={sum(r['same'] for r in got)}")
    print(f"RESULT misses_more={len(more)}")
    print(f"RESULT misses_less={sum(r['miss'] < -0.02 for r in got)}")
    print(f"RESULT worst_step_k={max(r['step_k'] for r in got):.3f}")
    print(f"RESULT worse_scored={len(dear)}")
    for key in ("miss", "base_miss", "cold", "sek", "score", "cpu", "base_cpu"):
        print(f"mean {key} {np.mean([r[key] for r in got]):+.3f}")
    for label, rows in (("misses more", more), ("scored worse", dear)):
        for r in rows[:5]:
            print(f"{label}: miss {r['miss']:+.3f} step {r['step_k']:+.3f} sek {r['sek']:+.2f} score {r['score']:+.2f} seed {r['seed']} {r['house']}")


if __name__ == "__main__":
    main()
