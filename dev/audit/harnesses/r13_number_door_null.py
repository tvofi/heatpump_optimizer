#!/usr/bin/env python3
"""R13-NUMBER-DOOR's null control: does one door for numbers move any house whose numbers are good?

Runs each house through two cycles of the coordinator, half an hour apart, then a restart that loads every
store the first run left, and one cycle more, in two trees. Everything a cycle leaves is compared: the
payload bar its clocks, the plan, the service calls and the stores on disk.

Matrix, 128 houses: one floor or two, each floor heated by a floor or by radiators in the same way; each
valve mode; no buffer tank, a 500 l one; hot water off, on; and every second house with a stored history.
The history is healthy: what each learner's own writer would have left.

RESULT moved: houses that differ between the trees. 0 wanted.
RESULT told: houses whose third cycle differs from the same house without the history: 0 would mean the
  restart loads nothing and the comparison sees nothing.
RESULT spoiled_moved (--spoil): houses that differ when one stored sample count is unreadable text. Above 0
  wanted against a tree before #5271: the comparison sees what a loader does with a bad number.

Command:
  python3 dev/audit/harnesses/r13_number_door_null.py --before <tree at the base> [--after <tree>] [--only <text>] [--spoil]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
CLOCKS = ("last_optimization", "next_optimization", "solve_time_ms")
#: The plan's length, h: short, since what is compared is how numbers are read, not how a plan ends.
HORIZON_H = 4.0
STAMP = "2026-01-14T12:00:00+00:00"
#: One healthy record per learner store, by the store's name.
HISTORY = {
    "thermal_learning": {
        "cop_scale": 1.1, "cop_samples": 40, "house_heat_loss_scale": 1.2, "house_heat_loss_samples": 60,
        "buffer_cooling_rate": 0.4, "buffer_cooling_samples": 12, "capacity_envelope": {"-1": [5.5, 9], "2": [6, 3]},
        "internal_gains_profile": [0.3] * 24, "flow_bias": {"bias_k": 1.5, "samples": 20, "charge_space": [3.0, 3.5]},
        "freq_map": {"3": [0.03, 12], "5": [0.035, 4]}, "curve_learner": {"bias": 0.5, "comfortable_days": 2, "resets": 1},
    },
    "accuracy": {
        "lead_sigma": {"6.0": 0.4, "12.0": 0.6}, "lead_counts": {"6.0": 20, "12.0": 15},
        "lead_pending": [["2026-01-15T06:00:00+00:00", 6.0, 21.0]],
        "promises": {"2026-01-14": {"start": STAMP, "step_minutes": 15, "room": [21, 21.1], "cost": [0, 0.5]}},
        "defrost": {"version": 2, "factors": [[0.95] * 3] * 5, "counts": [[4] * 3] * 5},
        "peaks": {"month": "2026-01", "peaks": [5.2, 4.1, 3.9], "window_key": "k", "window_sum": 6.0, "window_samples": 3},
        "comfort": {"configured_weight": 5.0, "learned_weight": 6.0, "evidence": 2.0, "overrides": 3},
    },
    "dhw_profile": {"hourly_profile": [0.5] * 12 + [1.5] * 12, "cooling_rate": 0.5, "cooling_samples": 9, "profile_weekday_samples": 4},
    "dhw_draws": {"reservoirs": {"06:00-08:30": [2.0, 3.0, 2.5]}, "open_kwh": 0.5},
    "energy": {"space_kwh": 120.5, "dhw_kwh": 30.0},
    "ledger": {"operation_score": 71.0, "starts": {"lifetime": 900, "months": {"2026-01": 42}}},
    "price_model": {"days": [20, 8], "weekday": [1.0] * 24},
}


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


def houses():
    for zones, low, valve, tank, dhw, lived_in in itertools.product(
            ("off", "on"), ("floor", "radiators"), ("none", "manual", "smart_read", "smart_write"), (500.0, 0.0), (True, False), (False, True)):
        name = (f"{'2 floors' if zones == 'on' else '1 floor'} {low}, valve {valve}, {tank:.0f} l, "
                f"hot water {'on' if dhw else 'off'}{', history' if lived_in else ''}")
        config = {"two_zone_mode": zones, "lower_floor_emitter": low, "upper_floor_emitter": low,
                  "mixing_valve_mode": valve, "buffer_tank_volume": tank, "dhw_enabled": dhw}
        yield name, config, lived_in


def lived(config, history, spoil):
    """What two cycles, a restart and a third cycle of one house leave, as plain data."""
    import asyncio
    from dataclasses import replace
    from datetime import datetime, timedelta, timezone

    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm

    async def here(_hass, fn, *args):
        return fn(*args)

    async def quiet(*_args, **_kwargs):
        return None

    loads = []
    cm._await_off_loop = here
    cm.HeatPumpOptimizerCoordinator._spawn = lambda self, coro, *a, **k: loads.append(coro)
    storage._reset_store_disk()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    start = datetime(2026, 1, 15, tzinfo=timezone.utc)
    hass = FakeHass()
    states = {"sensor.indoor": 21.0, "sensor.outdoor": -3.0, "number.valve": 21.0, "sensor.tank": 48.0, "sensor.power": 1.8}
    config = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
              "outdoor_temp_entity": "sensor.outdoor", "dhw_temp_entity": "sensor.tank", "power_entity": "sensor.power",
              "mixing_valve_target_entity": "number.valve", "mixing_valve_write_entity": "number.valve", **config}
    entry = FakeEntry(data=config, entry_id="null")
    seen = []

    def built():
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        coord._ctx = replace(coord._ctx, _opt_config=replace(coord._ctx._opt_config, horizon_hours=HORIZON_H))
        coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = quiet
        coord._prices = [{"total": 0.5 + (1.5 if h % 24 in (7, 8, 9, 17, 18, 19) else 0.0) + 0.02 * (h % 24), "level": "NORMAL",
                          "starts_at": (start + timedelta(hours=h)).isoformat()} for h in range(48)]
        coord._weather_forecast = [{"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed": 3.0,
                                    "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        coord._solar_radiation_forecast = [0.0] * 48
        return coord

    def cycle(coord, number):
        now = start + timedelta(minutes=30 * number)
        dt_util.freeze(now)
        for name, value in states.items():
            hass.states.set(name, FakeState(str(value), unit="kW" if name == "sensor.power" else "°C", last_updated=now))
        data = dict(asyncio.run(coord._async_update_data()))
        coord.data = data
        plan = coord._optimization_result
        seen.append({"payload": {k: v for k, v in data.items() if k not in CLOCKS},
                     "plan": None if plan is None else [list(plan.power_schedule), plan.predicted_cost]})

    async def landed():
        for coro in loads:
            await coro
        loads.clear()

    try:
        dt_util.freeze(start)
        coord = built()
        for coro in loads:
            coro.close()
        loads.clear()
        cycle(coord, 0)
        cycle(coord, 1)
        if history:
            written = {"thermal_learning": coord._learned.payload()}  # with its anchors, as the learner saves them
            for name, record in HISTORY.items():
                key = f"heatpump_optimizer_null_{name}"
                document = {**written.get(name, json.loads(storage._DISK.get(key, "{}"))), **record}
                if spoil and name == "thermal_learning":
                    document["cop_samples"] = "bad"
                storage._DISK[key] = json.dumps(document)
        coord = built()
        asyncio.run(landed())
        cycle(coord, 2)
        calls = [repr(call) for call in hass.services.calls]
        return json.loads(json.dumps({"cycles": seen, "calls": calls, "disk": storage._DISK}, default=repr, sort_keys=True))
    finally:
        dt_util.freeze(None)


def taken(tree, args, parts=2):
    """Every house's result in ``tree``, by name."""
    command = [sys.executable, str(HERE), "--only", args.only, *(["--spoil"] if args.spoil else [])]
    runs = [subprocess.Popen([*command, "--part", f"{k}/{parts}"], cwd=tree, stdout=subprocess.PIPE, text=True) for k in range(parts)]
    with ThreadPoolExecutor(parts) as pool:  # read side by side: a full pipe would hold its part still
        texts = list(pool.map(lambda run: run.communicate()[0], runs))
    if any(run.returncode for run in runs):
        raise SystemExit(f"a part ended {[run.returncode for run in runs]}")
    return dict(json.loads(line) for text in texts for line in text.splitlines() if line.startswith("["))


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--part")
    ask.add_argument("--only", default="")
    ask.add_argument("--spoil", action="store_true")
    args = ask.parse_args()
    chosen = [house for house in houses() if args.only in house[0]]
    if args.part:
        import logging
        logging.disable(logging.CRITICAL)
        sys.path[:0] = [str(Path.cwd() / part) for part in ("tests/hastub", "tests", "custom_components")]
        k, parts = map(int, args.part.split("/"))
        for name, config, history in chosen[k::parts]:
            print(json.dumps([name, lived(config, history, args.spoil)]), flush=True)
        return
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(lambda tree: taken(tree, args), (args.before, args.after))
    moved = [name for name in after if before[name] != after[name]]
    for name in moved:
        print(f"MOVED {name}")
    third = {name: row["cycles"][2] for name, row in after.items()}
    pairs = [(name, name.removesuffix(", history")) for name in third if name.endswith(", history")]
    print(f"RESULT houses={len(after)}")
    print(f"RESULT {'spoiled_moved' if args.spoil else 'moved'}={len(moved)}")
    print(f"RESULT told={sum(third[a] != third[b] for a, b in pairs if b in third)} of {len(pairs)}")


if __name__ == "__main__":
    main()
