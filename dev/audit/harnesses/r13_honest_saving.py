#!/usr/bin/env python3
"""#5260 controls: what a month's row says in every golden house, and that the saving's parts are all that is new in it.

Each scenario of ``tests/golden.py`` (one and two zones, valve modes, tanks, wood, solar, with and without hot water) is
solved by the tree's own production optimizer. Its plan is settled step by step into a ledger month and published by
``build_savings_row``, in three arms: ``plan`` as solved, ``flat`` at one price all day, and ``thermostat``, where the
pump draws what the plain thermostat would.

RESULT houses: scenarios that state a saving in the plan arm.
RESULT worst_gap: the furthest the parts are from the saving they make up, in any row. 0 wanted.
RESULT null_parts: rows of the thermostat arm with a part that is not 0. 0 wanted.
RESULT capped: houses and arms whose cooler or warmer rooms are not worth their whole comfort money.
RESULT moved: rows that differ between the trees once the three new keys are off. 0 wanted.

Command:
  python3 dev/audit/harnesses/r13_honest_saving.py --before <tree at the base> [--after <tree>] [--jobs 4]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
NEW = ("cheaper_hours_sek", "cooler_rooms_sek", "less_energy_sek")
T0, LATER = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 2, 2, tzinfo=timezone.utc)


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def settled(ledger, result, prices, surplus, config, thermostat):
    """The row of a month that holds this one plan, booked as the coordinator books it."""
    led, dt = ledger.MonthlyLedger(), config.dt_hours
    for i, step in enumerate(result.settlement_schedule):
        water = result.dhw_power_schedule[i] if len(result.dhw_power_schedule) else 0.0
        kw = float(step["baseline_kw"] if thermostat else result.power_schedule[i] + water)
        pieces = ((dt, float(prices[i]), None if surplus is None else float(surplus[i])),)
        pending = {**step, "power": kw, "paid_pieces": pieces, "pv_export_price": config.pv_export_price, "grid_fee": 0.0}
        if thermostat:
            pending.update(stored_kw_th=0.0, comfort_kw=0.0)
        when = T0 + timedelta(hours=i * dt)
        led.observe_spot_and_settle_savings(when, float(prices[i]), pending, kw * dt, dt)
        for line, drawn in (("dhw", min(water, kw)), ("space", kw - min(water, kw))):
            led.add(when, line, kwh=drawn * dt, sek=drawn * dt * float(prices[i]))
    return ledger.build_savings_row(led, "2026-01", LATER)


def child(shard, shards):
    """One tree's rows, run from its root: a line of JSON per house and arm."""
    sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
    import logging
    from dataclasses import replace

    import golden
    import numpy as np
    from heatpump_optimizer import ledger, optimizer

    logging.disable(logging.CRITICAL)
    owner = optimizer.HeatPumpOptimizer
    solve = owner.optimize
    for name in list(golden.SCENARIOS)[shard::shards]:
        for arm in ("plan", "flat"):
            rows = {}

            def kept(self, *, inputs, arm=arm, rows=rows):
                forecast = inputs.forecast
                if arm == "flat":
                    forecast = replace(forecast, prices=np.full(len(forecast.prices), float(np.mean(forecast.prices))))
                result = solve(self, inputs=replace(inputs, forecast=forecast))
                for booked in (arm, "thermostat") if arm == "plan" else (arm,):
                    rows[booked] = settled(ledger, result, forecast.prices, getattr(forecast, "pv_surplus", None),
                                           self.config, booked == "thermostat")
                return result

            owner.optimize = kept
            try:
                golden.capture(name, golden.SCENARIOS[name])
            except Exception as err:  # noqa: BLE001 - the capture may refuse a changed plan; its row is already kept
                if not rows:
                    print(f"note: {name} {arm} was not solved: {err!r}", file=sys.stderr)
            finally:
                owner.optimize = solve
            for booked, row in rows.items():
                print("ROW " + json.dumps([name, booked, row]), flush=True)


def rows_of(tree, shards, pool):
    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
    runs = [pool.submit(subprocess.run, [sys.executable, str(HERE), "--child", f"{i}/{shards}"], cwd=tree, env=env,
                        capture_output=True, text=True, check=True) for i in range(shards)]
    lines = [line for run in runs for line in run.result().stdout.splitlines() if line.startswith("ROW ")]
    return {(name, arm): row for name, arm, row in (json.loads(line[4:]) for line in lines)}


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--before", required="--child" not in sys.argv)
    args.add_argument("--after", default=str(repo_root(HERE)))
    args.add_argument("--jobs", type=int, default=4)
    args.add_argument("--child")
    got = args.parse_args()
    if got.child:
        return child(*map(int, got.child.split("/")))
    with ThreadPoolExecutor(got.jobs) as pool:
        before, after = (rows_of(tree, got.jobs, pool) for tree in (got.before, got.after))
    stated = {key: row for key, row in after.items() if row["savings_sek"] is not None}
    gaps = [abs(round(sum(row[k] for k in (*NEW, "stored_heat_sek")) - sum(row.get("fuel_sek", {}).values()) - row["savings_sek"], 2))
            for row in stated.values()]
    capped = sorted(f"{name}:{arm}" for (name, arm), row in stated.items() if row["cooler_rooms_sek"] != row["comfort_sek"])
    moved = [key for key in sorted(before.keys() | after.keys())
             if before.get(key) != {k: v for k, v in after.get(key, {}).items() if k not in NEW}]
    print(f"RESULT houses={sum(arm == 'plan' for _, arm in stated)} count")
    print(f"RESULT rows={len(after)} count")
    print(f"RESULT worst_gap={max(gaps)} SEK")
    print(f"RESULT null_parts={sum(any(row[k] for k in NEW) for (_, arm), row in stated.items() if arm == 'thermostat')} count")
    print(f"RESULT capped={len(capped)} {','.join(capped) or 'none'}")
    print(f"RESULT moved={len(moved)} {moved[:5] or 'none'}")


if __name__ == "__main__":
    main()
