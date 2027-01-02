#!/usr/bin/env python3
"""What the background what-ifs cost against the plan's own solve, and a slow machine's day.

Metric: ``fit`` prints, per plant, the seconds of each what-if solve over the main
    solve's and whether the descent-free reference equals the solve's baseline cost;
    ``day`` prints, for ``--hours`` simulated hours, the plans landed and the longest wait
    between two, the what-if solves started, finished and cut, the most started in one
    interval, and the refreshes per tile;
    ``matrix`` prints, per install row of ``tests/generality_matrix.py``, a hash of the plan
    and one of the published payload, and whether each tile's paced figure is the whole solve's.
Source: the real coordinator of ``--repo`` on ``tests/plants.py``'s injected series. In
    ``day`` a solve is one real result handed back after its simulated seconds.
Run: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_whatif_fit.py fit|day|matrix [--repo DIR] [--shard K/N] [--plan-min 9] [--hours 24] [--interval-min 15] [--fuse] [--dhw] [--wood]
Expect: ``fit`` every ``same=True``; ``day`` every tile
    refreshed and no wait above plan + interval at a head with the paced what-if, and at v11.1.1 no cooler tile;
    ``matrix`` equal hashes at both ends and every ``paced=same``.
Null control: ``day --plan-min 0.1``, where every what-if fits: the counts of ``--repo`` v11.1.1 and of the head are equal.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import os
import sys
import time
from collections import Counter
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

args = argparse.ArgumentParser()
args.add_argument("arm", choices=("fit", "day", "matrix"))
args.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
args.add_argument("--plan-min", type=float, default=9.0)
args.add_argument("--hours", type=float, default=24.0)
args.add_argument("--interval-min", type=int, default=15)
args.add_argument("--solve-ratio", type=float, default=11.0 / 9.0, help="one what-if solve over the plan's")
args.add_argument("--cooler-ratio", type=float, default=33.0 / 9.0, help="the degree-cooler solve over the plan's")
args.add_argument("--shard", default="1/1")
for flag in ("--fuse", "--dhw", "--wood"):
    args.add_argument(flag, action="store_true")
OPT = args.parse_args()
sys.path[:0] = [f"{OPT.repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)

from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import coordinator as cm, price_tiles, solve_gate, whatif  # noqa: E402
from plants import _R9F13_NOW as NOW, _r9f13_make as make  # noqa: E402

TILES = {"price_tiles_enabled": True, "optimization_interval": 15}
DHW = {"dhw_tank_volume": 200.0}
WOOD = {"wood_tank_volume": 750.0}
FUSE = {"main_fuse_amperes": 25}


def is_cooler(coord, optimizer) -> bool:
    return optimizer.config.target_temp < coord._ctx._opt_config.target_temp - 0.5


def fit() -> None:
    dt_util.freeze(NOW)
    cpu, own = time.process_time(), time.thread_time()
    for label, extra in {"1z": {}, "1z+dhw": DHW, "1z+wood+dhw": {**WOOD, **DHW}, "2z+dhw": {**DHW, "two_zone_mode": "on"}}.items():
        coord, log = make(f"fit_{label}", {**TILES, **extra})[2], []

        def job(fn, *a, log=log):
            began = time.perf_counter()
            out = fn(*a)
            log.append((fn.__name__, time.perf_counter() - began, a, out))
            return out

        async def solve(_hass, optimizer, inputs, job=job):
            return job(cm.optimize_in_process, optimizer, inputs)

        async def off_loop(_hass, fn, *a, job=job):
            return job(fn, *a)

        cm._await_optimize, cm._await_off_loop = solve, off_loop

        async def run(coord=coord, log=log, label=label):
            await coord.async_run_optimization()
            log.clear()
            await coord.async_run_optimization()
            main = log[0][1]
            record = solve_gate.gate_for(coord).extras[0][0].args[0]
            for name, overrides in price_tiles.specs(record.config, record.params.max_electrical_power):
                log.clear()
                steady = "power_cap_kw" in overrides
                await coord.async_simulate(dict(overrides), limited=False, base=price_tiles.tile_base(record, overrides), steady=steady)
                solves = [r for r in log if r[0] == "optimize_in_process"]
                note = ""
                if not steady and hasattr(whatif, "reference_cost"):
                    _fn, _s, a, out = solves[0]
                    began = time.perf_counter()
                    cost = whatif.reference_cost(*a)
                    note = f" reference_share={(time.perf_counter() - began) / main:.3f} same={cost == out.baseline_cost}"
                print(f"FIT {label:12s} {name:15s} main_s={main:.2f} ratios={[round(r[1] / main, 2) for r in solves]}{note}", flush=True)

        asyncio.run(run())
    print(f"RESULT thread_factor={(time.process_time() - cpu) / max(time.thread_time() - own, 1e-9):.3f}")


class SimulatedLoop(asyncio.SelectorEventLoop):
    """An event loop whose clock jumps to the next timer; ``dt_util.now`` follows it."""

    def __init__(self) -> None:
        super().__init__()
        self.at = 0.0
        real = self._selector.select

        def select(timeout=None):
            if timeout:
                self.at += timeout
                dt_util.freeze(NOW + timedelta(seconds=self.at))
            return real(0)

        self._selector.select = select

    def time(self) -> float:
        return self.at


def prices(now):
    """Published to the end of the day, and to the end of the next one from 13:00."""
    end = (now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=2 if now.hour >= 13 else 1))
    start = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    hours = int((end - start).total_seconds() // 3600)
    return [{"total": round(0.6 + 0.5 * ((start + timedelta(hours=h)).hour % 12) / 12.0, 4), "level": "NORMAL",
             "starts_at": (start + timedelta(hours=h)).isoformat()} for h in range(hours)]


def day() -> None:
    dt_util.freeze(NOW)
    extra = {**(FUSE if OPT.fuse else {}), **(DHW if OPT.dhw else {}), **(WOOD if OPT.wood else {})}
    coord = make("day", {**TILES, "optimization_interval": OPT.interval_min, **extra})[2]
    real, kept, seen, plans, gate = cm.optimize_in_process, {}, Counter(), [], solve_gate.gate_for(coord)
    plan_s = 60.0 * OPT.plan_min

    def result(kind, optimizer, inputs):
        if kind not in kept:
            kept[kind] = real(optimizer, inputs)
        return kept[kind]

    async def solve(_hass, optimizer, inputs):
        if gate.solving:
            await asyncio.sleep(plan_s)
            plans.append(asyncio.get_running_loop().time())
            return real(optimizer, inputs)  # solved for real: a tile's figure is against this plan's own reference
        cooler = is_cooler(coord, optimizer)
        return await extra_solve("cooler" if cooler else "own", OPT.cooler_ratio if cooler else OPT.solve_ratio, optimizer, inputs)

    async def extra_solve(kind, ratio, optimizer, inputs):
        seen["started"] += 1
        await asyncio.sleep(plan_s * ratio)
        seen["finished"] += 1
        return result(kind, optimizer, inputs)

    async def off_loop(_hass, fn, *a):
        if fn is real:
            return await extra_solve("held", OPT.solve_ratio, *a)
        if fn.__name__ == "reference_cost":
            await asyncio.sleep(plan_s * 0.05)
        return fn(*a)

    async def fetch():
        coord._price_feed.rows = prices(dt_util.now())

    record = price_tiles.record

    def note(tiles, name, overrides, answer, now):
        if price_tiles.monthly_figure(overrides, answer) is not None:
            seen[name] += 1
        record(tiles, name, overrides, answer, now)

    cm._await_optimize, cm._await_off_loop, coord._fetch_tibber_prices, price_tiles.record = solve, off_loop, fetch, note
    loop = SimulatedLoop()
    solve_gate.time = SimpleNamespace(monotonic=loop.time)

    per_interval = []

    async def cycles():
        while loop.time() < OPT.hours * 3600.0:
            before = seen["started"]
            coord.data = await coord._async_update_data()
            per_interval.append(seen["started"] - before)
            await asyncio.sleep(coord.update_interval.total_seconds())

    loop.run_until_complete(cycles())
    waits = [b - a for a, b in zip(plans, plans[1:])]
    fuse = "candidate_kw" in coord._fuse_advisor
    print(f"DAY plan_min={OPT.plan_min} fuse={OPT.fuse} dhw={OPT.dhw} wood={OPT.wood} plans={len(plans)} longest_wait_min={max(waits) / 60:.1f} "
          f"what_if_solves={seen['started']} finished={seen['finished']} "
          f"cut={seen['started'] - seen['finished']} most_solves_per_interval={max(per_interval)} "
          + " ".join(f"{n}={seen[n]}" for n in price_tiles.TILE_NAMES) + f" fuse_advice={fuse}", flush=True)
    for name, tile in (coord.data["insight"]["price_tiles"] or {}).items():
        print("TILE", name, {k: tile.get(k) for k in ("status", "computed_at", *(() if name == "power_cap_75" else ("monthly_cost_delta",)))})


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, default=str, sort_keys=True).encode()).hexdigest()[:12]


def matrix() -> None:
    import generality_matrix as gm
    from harness import FakeState

    axes, _totals, spec = gm.load_population(gm.ROOT)
    shard, of = map(int, OPT.shard.split("/"))
    for index, row in enumerate(gm.generate_covering_array(axes)):
        if index % of != shard - 1:
            continue
        dt_util.freeze(NOW)
        config = {**gm.row_to_config(row, spec), **TILES, **FUSE}
        for key in ("indoor_temp_entity", "outdoor_temp_entity", "price_source"):
            config.pop(key, None)
        try:
            hass, _entry, coord = make(f"matrix_{index}", config)
        except Exception as err:  # noqa: BLE001 - a refused install has no plan at either end
            print(f"ROW {index:03d} refused {type(err).__name__}: {str(err)[:80]}", flush=True)
            continue
        for value in config.values():
            if isinstance(value, str) and ".matrix_" in value and hass.states.get(value) is None:
                hass.states.set(value, FakeState("20.0"))
        asyncio.run(row_of(index, coord))


async def row_of(index, coord) -> None:
    async def solve(_hass, optimizer, inputs):
        return cm.optimize_in_process(optimizer, inputs)

    async def off_loop(_hass, fn, *a):
        return fn(*a)

    cm._await_optimize, cm._await_off_loop = solve, off_loop
    gate = solve_gate.gate_for(coord)
    data = await coord._async_update_data()  # the first plan's cycle adds no what-if
    plan = coord._optimization_result
    if plan is None:
        print(f"ROW {index:03d} no plan", flush=True)
        return
    body = {k: v for k, v in data.items() if k not in ("solve_time_ms",)}
    line = f"ROW {index:03d} plan={digest([plan.power_schedule, plan.dhw_power_schedule, plan.predicted_cost, plan.objective_value])} payload={digest(body)}"
    if not hasattr(solve_gate, "Turn"):
        print(line, flush=True)
        return
    await coord.async_run_optimization()
    record = gate.extras[0][0].args[0]
    whole = {}
    for name, overrides in price_tiles.specs(record.config, record.params.max_electrical_power):
        answer = await coord.async_simulate(dict(overrides), limited=False, base=price_tiles.tile_base(record, overrides), steady="power_cap_kw" in overrides)
        whole[name] = price_tiles.monthly_figure(overrides, answer)
    gate.slow, gate.limit_s = True, 900.0  # as after a what-if that took the interval
    price_tiles.book(coord).clear()
    for _ in range(len(price_tiles.TILE_NAMES) + 2):
        gate.background_taken = False
        await coord._maybe_refresh_price_tile(record)
        if gate.turn is not None and not gate.turn.owed:
            gate.turn = None
    paced = {name: tile["days"][0]["sum"] for name, tile in price_tiles.book(coord).items()}
    print(line + (" paced=same" if paced == whole else f" paced={paced} whole={whole}"), flush=True)


{"fit": fit, "day": day, "matrix": matrix}[OPT.arm]()
